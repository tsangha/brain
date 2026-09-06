"""Open MNI152 atlases -> named, volume-preserving meshes in plain RAS millimetres.

    .venv/bin/pip install numpy==2.5.2 nibabel==5.4.2 scipy==1.18.1 trimesh==5.1.0 scikit-image==0.26.0 pymeshlab==2025.7.post1
    .venv/bin/python build_meshes.py --sources suit
    .venv/bin/python build_meshes.py --self-test
    .venv/bin/python build_meshes.py --validate-only

Downloads are checksum-checked and cached. Each completed source publishes a usable
cumulative GLB/manifest checkpoint. No viewer, cortex, scenario or legacy files change.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import struct
import tarfile
import zipfile
from urllib.request import Request, urlopen

import nibabel as nib
import numpy as np
import pymeshlab
from skimage.measure import marching_cubes
import trimesh

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'models/atlas'
CACHE = OUT / 'src'
GLB = ROOT / 'models/atlas.glb'
CANLAB = 'https://raw.githubusercontent.com/canlab/Neuroimaging_Pattern_Masks/107a4f18d80c0c2ea5ac0ae3ccf3398a80cad504/Atlases_and_parcellations/'
CATEGORIES = {'deep_grey', 'diencephalon', 'brainstem', 'cerebellum', 'white_matter',
              'tracts', 'hippocampus', 'amygdala', 'hypothalamus', 'thalamus',
              'basal_forebrain', 'spinal'}
SOURCES = {
    'jhu': {
        'atlas': 'JHU ICBM-DTI-81 white-matter labels',
        'citation': 'Mori S et al. (2008), Stereotaxic white matter atlas based on diffusion tensor imaging in an ICBM template. NeuroImage 40:570–582, doi:10.1016/j.neuroimage.2007.12.035. NeuroVault image 1401 (FSL distribution).',
        'licence': 'FSL non-commercial licence (retain terms and source)',
        'url': 'https://neurovault.org/images/1401/',
        'licence_url': 'https://fsl.fmrib.ox.ac.uk/fsl/docs/license.html',
        'licence_file': 'models/atlas/FSL-LICENCE.txt',
        'source_file': 'models/atlas/jhu-labels.nii.gz',
        'space': 'ICBM-DTI-81, aligned with ICBM152, 1 mm',
    },
    'hcp1065': {
        'atlas': 'Yeh HCP1065 population-averaged tractography atlas',
        'citation': 'Yeh FC (2022), Population-based tract-to-region connectome of the human brain and its hierarchical topology. Nature Communications 13:4933, doi:10.1038/s41467-022-32595-4. Data provided by the Human Connectome Project, WU-Minn Consortium (PIs David Van Essen and Kamil Ugurbil; 1U54MH091657).',
        'licence': 'CC BY-SA 4.0',
        'url': 'https://github.com/frankyeh/data-atlas/releases/tag/hcp1065',
        'space': 'ICBM152 nonlinear asymmetric 2009a, native 0.5 mm binary tract masks',
    },
    'schematic': {
        'atlas': 'Brain atlas teaching schematic',
        'citation': 'Cervical cord continuation constructed for this website; not an anatomical atlas segmentation.',
        'licence': 'CC0 1.0',
        'url': 'docs/atlases.md',
        'space': 'MNI152 RAS millimetres; illustrative geometry only',
    },
    'cit168': {
        'atlas': 'CIT168 reinforcement-learning atlas v1.1.0',
        'citation': 'Pauli WM, Nili AN and Tyszka JM (2018), A high-resolution probabilistic in vivo atlas of human subcortical brain nuclei. Scientific Data 5:180063, doi:10.1038/sdata.2018.63.',
        'licence': 'CC BY 4.0',
        'url': 'https://osf.io/jkzwp/',
        'space': 'Published deterministic MNI152 nonlinear asymmetric 2009c map, 1 mm',
    },
    'julich': {
        'atlas': 'Julich-Brain v3.0.3',
        'citation': 'Amunts K, Mohlberg H, Bludau S and Zilles K (2020), Julich-Brain: A 3D probabilistic atlas of the human brain’s cytoarchitecture. Science 369:988–992, doi:10.1126/science.abb4588. Dataset v3.0.3, EBRAINS d69b70e2-3002-4eaf-9c61-9c56f019bbc8.',
        'licence': 'CC BY-NC-SA 4.0',
        'url': 'https://search.kg.ebrains.eu/instances/d69b70e2-3002-4eaf-9c61-9c56f019bbc8',
        'licence_url': CANLAB + '2020_JulichBrain_v3.0.3/Licence-CC-BY-NC-SA.pdf',
        'space': 'Original 157-area maximum-probability map, MNI152 nonlinear asymmetric 2009c, 1 mm',
    },
    'allen': {
        'atlas': 'Allen Human Reference Atlas – 3D, 2020 v1.0.0',
        'citation': 'Ding SL, Royall JJ, Sunkin SM et al. (2020), Allen Human Reference Atlas – 3D, RRID:SCR_017764, v1.0.0. © 2019 Allen Institute for Brain Science. Ontology: Ding et al. (2016), doi:10.1002/cne.24080.',
        'licence': 'CC BY 4.0',
        'url': 'https://download.alleninstitute.org/informatics-archive/allen_human_reference_atlas_3d_2020/version_1/',
        'space': 'ICBM152 nonlinear symmetric 2009b, 0.5 mm',
    },
    'neudorfer': {
        'atlas': 'Neudorfer hypothalamic region v4',
        'citation': 'Neudorfer C et al. (2020), A high-resolution in vivo magnetic resonance imaging atlas of the human hypothalamic region. Scientific Data 7:305, doi:10.1038/s41597-020-00644-6.',
        'licence': 'CC BY 4.0',
        'url': 'https://zenodo.org/records/3942115',
        'space': 'MNI152 nonlinear 2009b; native 0.5 mm released label map (not the MDA template)',
    },
    'aan': {
        'atlas': 'Harvard Ascending Arousal Network v2.0',
        'citation': 'Edlow BL and Kinney HC (2023), doi:10.5061/dryad.zw3r228d2; Edlow et al. (2012), J Neuropathol Exp Neurol 71:531–546, PMID:22592840.',
        'licence': 'CC0 1.0',
        'url': 'https://doi.org/10.5061/dryad.zw3r228d2',
        'space': 'MNI152 1 mm (original template version unspecified by the authors)',
    },
    'suit': {
        'atlas': 'SUIT / Diedrichsen 2009, 2011 (MNIsegment)',
        'citation': 'Diedrichsen et al. (2009), NeuroImage 46:39–46, doi:10.1016/j.neuroimage.2009.01.045; '
                    'Diedrichsen et al. (2011), NeuroImage 54:1786–1794, doi:10.1016/j.neuroimage.2010.10.035.',
        'licence': 'CC BY-NC 3.0',
        'url': 'https://diedrichsenlab.org/imaging/propatlas.htm',
        'licence_url': 'https://diedrichsenlab.org/imaging/suit_download.htm',
        'space': 'MNI152, SPM segmentation-normalized atlas, SUIT 2.6 AFNI distribution, 2 mm',
    },
}


def download(name, url, sha256):
    """Never publish partial downloads or silently accept changed upstream data."""
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / name
    if not path.exists():
        print(f'Download {name}', flush=True)
        tmp = path.with_name(path.name + '.part')
        try:
            with urlopen(Request(url, headers={'User-Agent': 'brain-atlas-build/1.0'}), timeout=120) as r, tmp.open('wb') as f:
                shutil.copyfileobj(r, f)
            if hashlib.sha256(tmp.read_bytes()).hexdigest() != sha256:
                raise ValueError(f'{name}: unexpected download checksum')
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha256:
        raise ValueError(f'{name}: corrupt cache; remove this file and retry')
    return path


def stable_id(source, label, side):
    # Unlike Python hash(), this is identical across processes and source ordering.
    key = f'{source}:{label}:{side}'.encode()
    return 200000 + int.from_bytes(hashlib.sha256(key).digest()[:4], 'big')


def surface(mask, affine):
    """March at the native grid; preserve isosurface volume and label centroid."""
    ijk = np.argwhere(mask)
    if len(ijk) < 2:
        raise ValueError('A region needs at least two native voxels')
    centroid = nib.affines.apply_affine(affine, ijk.mean(axis=0))
    volume = float(len(ijk) * abs(np.linalg.det(affine[:3, :3])))
    lo, hi = ijk.min(axis=0), ijk.max(axis=0) + 1
    cropped = np.pad(mask[tuple(slice(a, b) for a, b in zip(lo, hi))], 1)
    # Classic cubes avoid Lewiner's four-face edges at binary-mask saddle points.
    vertices, faces, _, _ = marching_cubes(cropped.astype(np.float32), level=0.5,
                                          allow_degenerate=False, method='lorensen')
    vertices = nib.affines.apply_affine(affine, vertices + lo - 1)
    mesh = trimesh.Trimesh(vertices, faces, process=True)
    # Reflections in a NIfTI affine reverse triangle winding. Repair before measuring.
    mesh.fix_normals(multibody=True)
    if not mesh.is_watertight or mesh.volume <= 0:
        raise ValueError('Marching cubes did not produce a closed positive-volume surface')
    native_surface_volume = mesh.volume
    # A 0.5 shrink step can collapse binary-mask spikes to zero-area triangles.
    trimesh.smoothing.filter_taubin(mesh, lamb=0.3, nu=0.31, iterations=6)
    budget = 2000 if volume < 500 else 4000 if volume < 2500 else 10000
    if len(mesh.faces) > budget:
        meshes = pymeshlab.MeshSet()
        meshes.add_mesh(pymeshlab.Mesh(vertex_matrix=mesh.vertices, face_matrix=mesh.faces))
        meshes.meshing_decimation_quadric_edge_collapse(targetfacenum=budget,
            preservetopology=True, preserveboundary=True, preservenormal=True)
        simplified = meshes.current_mesh()
        mesh = trimesh.Trimesh(simplified.vertex_matrix(), simplified.face_matrix(), process=True)
    mesh.fix_normals(multibody=True)
    if not mesh.is_watertight or mesh.volume <= 0:
        raise ValueError('Smoothing/decimation damaged a closed surface')
    # Restore volume by small normal offsets, not global scaling: scaling would
    # move the ends of long, thin tracts by centimetres. Use the exact directional
    # volume derivative (surface flux of the interpolated vertex normals).
    for _ in range(8):
        normals = mesh.vertex_normals
        derivative = np.einsum('ij,ij->i', mesh.face_normals, normals[mesh.faces].mean(axis=1)) @ mesh.area_faces
        assert derivative > 0, 'Invalid outward surface normals'
        delta = (native_surface_volume - mesh.volume) / derivative
        if abs(delta) < 1e-8:
            break
        mesh.vertices += normals * delta
    assert abs(mesh.volume / native_surface_volume - 1) < 0.001, 'Volume restoration failed'
    mesh.vertices += centroid - mesh.center_mass
    return mesh, centroid, volume


def region(source, label, name, side, cat, parents, mask, affine, replaces=(), **details):
    try:
        mesh, centroid, volume = surface(mask, affine)
    except (ValueError, AssertionError) as exc:
        raise ValueError(f'{source} {label} {name}|{side}: {exc}') from exc
    entry = dict(id=stable_id(source, label, side), name=name, side=side, cat=cat,
                 parents=parents, replaces=list(replaces), source=dict(SOURCES[source]),
                 schematic=False, centroid_mni=centroid.round(6).tolist(),
                 volume_mm3=round(volume, 6), mesh_volume_mm3=round(mesh.volume, 6),
                 faces=len(mesh.faces), source_label=str(label),
                 source_centroid_mni=centroid.round(6).tolist(),
                 voxel_size_mm=np.linalg.norm(affine[:3, :3], axis=0).round(6).tolist(),
                 **details)
    validate_mesh(entry, mesh)
    return entry, mesh


def suit():
    archive = download('suit_afni.tgz',
        'https://afni.nimh.nih.gov/pub/dist/atlases/SUIT_Cerebellum/SUIT_2.6_1/AFNI_SUITCerebellum.tgz',
        '039ddcdd5ba69bd1ed96ebccff10c22998f4331827ff1ded7e0d4983d2d96dd3')
    # Extract only the known member, not arbitrary paths supplied by an archive.
    with tarfile.open(archive) as t:
        image = nib.Nifti1Image.from_bytes(gzip.decompress(t.extractfile('Cerebellum-MNIsegment.nii.gz').read()))
    data = np.asarray(image.dataobj)
    labels = ['Left_I_IV', 'Right_I_IV', 'Left_V', 'Right_V', 'Left_VI', 'Vermis_VI', 'Right_VI',
              'Left_CrusI', 'Vermis_CrusI', 'Right_CrusI', 'Left_CrusII', 'Vermis_CrusII', 'Right_CrusII',
              'Left_VIIb', 'Vermis_VIIb', 'Right_VIIb', 'Left_VIIIa', 'Vermis_VIIIa', 'Right_VIIIa',
              'Left_VIIIb', 'Vermis_VIIIb', 'Right_VIIIb', 'Left_IX', 'Vermis_IX', 'Right_IX',
              'Left_X', 'Vermis_X', 'Right_X', 'Left_Dentate', 'Right_Dentate',
              'Left_Interposed', 'Right_Interposed', 'Left_Fastigial', 'Right_Fastigial']
    replacements = {
        'I_IV': ['Lingula of cerebellum', 'Central lobule', 'Wing of central lobule', 'Culmen', 'Anterior quadrangular lobule'],
        'V': ['Culmen', 'Anterior quadrangular lobule'], 'VI': ['Posterior quadrangular lobule'],
        'CrusI': ['Superior semilunar lobule'], 'CrusII': ['Inferior semilunar lobule'],
        'VIIb': ['Gracile lobule'], 'VIIIa': ['Biventral lobule'], 'VIIIb': ['Biventral lobule'],
        'IX': ['Tonsil of cerebellum'], 'X': ['Flocculus'],
    }
    vermis_replacements = {'VI': ['Declive'], 'CrusI': ['Folium of vermis'], 'CrusII': ['Tuber of vermis'],
                           'VIIb': ['Tuber of vermis'], 'VIIIa': ['Pyramis of vermis'],
                           'VIIIb': ['Pyramis of vermis'], 'IX': ['Uvula of vermis'], 'X': ['Nodule of vermis']}
    assert set(np.unique(data)) == set(range(35)), 'SUIT label table changed'
    for label, code in enumerate(labels, 1):
        hemi, part = code.split('_', 1)
        side = {'Left': 'left', 'Right': 'right', 'Vermis': 'median'}[hemi]
        deep = part in {'Dentate', 'Interposed', 'Fastigial'}
        if deep:
            name = f'{part} nucleus'
            parents = ['Brain', 'Cerebellum', 'Deep cerebellar nuclei']
            replaces = []
        else:
            part_name = {'I_IV': 'I–IV', 'CrusI': 'Crus I', 'CrusII': 'Crus II'}.get(part, part)
            name = (f'Cerebellar vermis {part_name}' if hemi == 'Vermis' else
                    f'Cerebellar lobules {part_name}' if part == 'I_IV' else
                    f'Cerebellar {part_name}' if part.startswith('Crus') else f'Cerebellar lobule {part_name}')
            parents = ['Brain', 'Cerebellum', 'Cerebellar vermis' if hemi == 'Vermis' else 'Cerebellar lobules']
            replaces = (vermis_replacements if hemi == 'Vermis' else replacements).get(part, [])
        yield region('suit', label, name, side, 'cerebellum', parents,
                     data == label, image.affine, replaces, source_region=code)


def bilateral(source, label, name, cat, parents, mask, affine, replaces=(), **details):
    """Separate the source mask at the MNI midsagittal plane, never mirror anatomy."""
    # All selected volumes have cardinal axes; broadcasting avoids a full 3D grid.
    assert np.allclose(affine[0, 1:3], 0) and affine[0, 0] != 0
    x = np.arange(mask.shape[0])[:, None, None] * affine[0, 0] + affine[0, 3]
    for side, half in [('left', x < 0), ('right', x >= 0)]:
        yield region(source, label, name, side, cat, parents, mask & half,
                     affine, replaces, **details)


def aan():
    image = nib.load(download('aan.nii.gz', CANLAB + '2023_harvard_aan_brainstem_atlas/src/AAN_Brainstem_MNI152_1mm_v2p0.nii.gz',
                             '78d02bf78393f4e809656034dbe9d5416641fa0217d896590cc454d0c616a36d'))
    data = np.asarray(image.dataobj)
    labels = {
        7201: ('Dorsal raphe nucleus', 'Midbrain', 'DR'),
        7202: ('Median raphe nucleus', 'Pons', 'MnR'),
        7203: ('Periaqueductal grey', 'Midbrain', 'PAG'),
        7204: ('Ventral tegmental area', 'Midbrain', 'VTA'),
        7301: ('Locus coeruleus', 'Pons', 'LC'),
        7302: ('Laterodorsal tegmental nucleus', 'Pons', 'LDTg'),
        7303: ('Mesencephalic reticular formation', 'Midbrain', 'mRt'),
        7304: ('Parabrachial complex', 'Pons', 'PBC'),
        7305: ('Pontine reticular formation (oral part)', 'Pons', 'PnO'),
        7306: ('Pedunculopontine nucleus', 'Pons', 'PTg (pedunculotegmental nucleus)'),
    }
    for label, (name, parent, code) in labels.items():
        parents = ['Brain', 'Brainstem', parent]
        if label == 7204:
            yield from bilateral('aan', label, name, 'brainstem', parents, data == label,
                                 image.affine, source_region=code)
        elif label < 7300:
            yield region('aan', label, name, 'median', 'brainstem', parents, data == label,
                         image.affine, source_region=code)
        else:
            for side, value in [('left', label), ('right', label + 100)]:
                yield region('aan', value, name, side, 'brainstem', parents, data == value,
                             image.affine, source_region=code)


def neudorfer():
    image = nib.load(download('neudorfer_05.nii.gz',
        'https://zenodo.org/records/3942115/files/MNI152b_atlas_labels_0.5mm.nii.gz?download=1',
        '128ff46e2a996345c249456de7536eab03171a147c0a97d0bfe74f3d1953e5df'))
    hypo = ['Brain', 'Cerebrum', 'Diencephalon', 'Hypothalamus']
    basal = ['Brain', 'Cerebrum', 'Telencephalon', 'Basal forebrain']
    white = ['Brain', 'Cerebrum', 'Diencephalon', 'White matter of diencephalon']
    labels = {
        3: ('Diagonal band of Broca', 'basal_forebrain', basal, []),
        7: ('Mammillothalamic tract', 'white_matter', white, []),
        9: ('Mammillary body', 'hypothalamus', hypo, ['Mamillary body']),
        19: ('Medial preoptic nucleus', 'hypothalamus', hypo, ['Preoptic hypothalamus']),
        21: ('Paraventricular hypothalamic nucleus', 'hypothalamus', hypo, []),
        23: ('Dorsal periventricular hypothalamic nucleus', 'hypothalamus', hypo, []),
        25: ('Lateral hypothalamic area', 'hypothalamus', hypo, ['Lateral hypothalamus']),
        27: ('Ventromedial hypothalamic nucleus', 'hypothalamus', hypo, ['Tuberal hypothalamus']),
        29: ('Arcuate hypothalamic nucleus', 'hypothalamus', hypo, ['Tuberal hypothalamus']),
        31: ('Periventricular hypothalamic nucleus', 'hypothalamus', hypo, []),
        33: ('Bed nucleus of the stria terminalis', 'basal_forebrain', basal, []),
        35: ('Nucleus basalis of Meynert', 'basal_forebrain', basal, []),
        37: ('Dorsomedial hypothalamic nucleus', 'hypothalamus', hypo, ['Tuberal hypothalamus']),
        41: ('Zona incerta', 'diencephalon', ['Brain', 'Cerebrum', 'Diencephalon'], []),
        43: ('Inferior thalamic peduncle', 'white_matter', white, []),
        45: ('Supraoptic hypothalamic nucleus', 'hypothalamus', hypo, []),
        47: ('Suprachiasmatic nucleus', 'hypothalamus', hypo, []),
        49: ('Tuberomammillary nucleus', 'hypothalamus', hypo, ['Posterior hypothalamus']),
        51: ('Posterior hypothalamic nucleus', 'hypothalamus', hypo, ['Posterior hypothalamus']),
        53: ('Anterior hypothalamic area', 'hypothalamus', hypo, ['Anterior hypothalamus']),
    }
    data, affine = crop_labels(image, [v for label in labels for v in (label, label + 1)])
    # The atlas's fornix/anterior commissure are only segments near the hypothalamus;
    # do not replace whole tracts with those cropped segments. CIT168 supplies SN/RN/STN.
    for label, (name, cat, parents, replaces) in labels.items():
        for side, value in [('right', label), ('left', label + 1)]:
            yield region('neudorfer', value, name, side, cat, parents,
                         data == value, affine, replaces)


def crop_labels(image, labels):
    """Crop once to the union of every selected label, preserving its exact affine."""
    data = np.asarray(image.dataobj)
    ijk = np.argwhere(np.isin(data, list(labels)))
    lo, hi = ijk.min(0), ijk.max(0) + 1
    affine = image.affine.copy()
    affine[:3, 3] = nib.affines.apply_affine(affine, lo)
    return data[tuple(slice(a, b) for a, b in zip(lo, hi))].astype(np.uint32), affine


def allen():
    image = nib.load(download('allen_annotation.nii.gz', SOURCES['allen']['url'] + 'annotation_full.nii.gz',
                             '2b05581e39c44f2623d9b0a69f64e3df0823c20d054abef92973812313335dc3'))
    ontology_file = download('allen_ontology16.json', 'https://api.brain-map.org/api/v2/structure_graph_download/16.json',
                            '316efa7e73e0b7592c30ed0529ab504cbde91a2c8196e2c14e28b6372492e9ac')
    ontology = {}
    def visit(node):
        ontology[node['id']] = node
        for child in node.get('children', []): visit(child)
    for node in json.loads(ontology_file.read_text())['msg']: visit(node)
    thal = ['Brain', 'Cerebrum', 'Diencephalon', 'Thalamus']
    basal = ['Brain', 'Cerebrum', 'Telencephalon', 'Basal forebrain']
    amyg = basal + ['Amygdaloid body']
    olfactory = ['Brain', 'Cerebrum', 'Telencephalon', 'Olfactory structures']
    midbrain = ['Brain', 'Brainstem', 'Midbrain']
    pons = ['Brain', 'Brainstem', 'Pons']
    medulla = ['Brain', 'Brainstem', 'Medulla oblongata']
    labels = {
        10307: ('Olfactory bulb', 'deep_grey', olfactory, []),
        10308: ('Anterior olfactory nucleus', 'deep_grey', olfactory, []),
        12073: ('Olfactory tract', 'white_matter', olfactory, []),
        10559: ('Anterior commissure', 'white_matter', ['Brain', 'Cerebrum', 'Telencephalon', 'White matter of telencephalon', 'Commissural fibres of telencephalon'], ['Anterior commissure']),
        10561: ('Corpus callosum', 'white_matter', ['Brain', 'Cerebrum', 'Telencephalon', 'White matter of telencephalon', 'Commissural fibres of telencephalon'], ['Corpus callosum']),
        10346: ('Claustrum', 'deep_grey', basal, []),
        10350: ('Septal nuclei', 'basal_forebrain', basal, ['Septal nuclei']),
        10362: ('Anterior amygdaloid area', 'amygdala', amyg, []),
        10363: ('Central nucleus', 'amygdala', amyg, ['Central nucleus']),
        10367: ('Lateral nucleus', 'amygdala', amyg, ['Lateral nucleus', 'Basolateral complex']),
        10368: ('Basal amygdalar nucleus', 'amygdala', amyg, ['Basolateral complex']),
        10369: ('Accessory basal amygdalar nucleus', 'amygdala', amyg, ['Basolateral complex']),
        10374: ('Anterior cortical amygdalar nucleus', 'amygdala', amyg, ['Corticomedial group']),
        10375: ('Posterior cortical amygdalar nucleus', 'amygdala', amyg, ['Corticomedial group']),
        10376: ('Medial amygdalar nucleus', 'amygdala', amyg, ['Corticomedial group']),
        10377: ('Amygdalohippocampal area', 'amygdala', amyg, []),
        10392: ('Anterior nuclei of thalamus', 'thalamus', thal, ['Anterior nuclei of thalamus']),
        10396: ('Laterodorsal thalamic nucleus', 'thalamus', thal, []),
        10398: ('Mediodorsal nucleus', 'thalamus', thal, ['Mediodorsal nucleus']),
        10403: ('Reuniens thalamic nucleus', 'thalamus', thal, []),
        10408: ('Lateral posterior thalamic nucleus', 'thalamus', thal, ['Intralaminar and lateral posterior nuclei']),
        10409: ('Pulvinar', 'thalamus', thal, ['Pulvinar']),
        10417: ('Ventral anterior nucleus', 'thalamus', thal, ['Ventral anterior nucleus']),
        10420: ('Ventral lateral thalamic nucleus', 'thalamus', thal, ['Ventral laterodorsal nucleus', 'Ventral lateroventral nucleus']),
        10424: ('Ventral posterolateral thalamic nucleus', 'thalamus', thal, []),
        10425: ('Ventral posteromedial thalamic nucleus', 'thalamus', thal, []),
        10430: ('Lateral geniculate body', 'thalamus', thal, ['Lateral geniculate body']),
        10434: ('Medial geniculate body', 'thalamus', thal, ['Medial geniculate body']),
        10449: ('Centromedian thalamic nucleus', 'thalamus', thal, ['Intralaminar and lateral posterior nuclei']),
        10450: ('Parafascicular thalamic nucleus', 'thalamus', thal, ['Intralaminar and lateral posterior nuclei']),
        13045: ('Midline thalamic nuclei', 'thalamus', thal, ['Intralaminar and lateral posterior nuclei']),
        12181: ('Pretectum', 'brainstem', midbrain, []),
        12195: ('Midbrain tegmentum', 'brainstem', midbrain, ['Midbrain']),
        12292: ('Superior colliculus', 'brainstem', midbrain + ['Tectum of midbrain'], ['Superior colliculus', 'Midbrain']),
        12305: ('Inferior colliculus', 'brainstem', midbrain + ['Tectum of midbrain'], ['Inferior colliculus', 'Midbrain']),
        12330: ('Crus cerebri', 'white_matter', midbrain + ['Cerebral peduncle'], ['Midbrain']),
        12405: ('Basilar pons', 'brainstem', pons, ['Pons']),
        12416: ('Pontine tegmentum', 'brainstem', pons, ['Pons']),
        12535: ('Pyramid of medulla oblongata', 'brainstem', medulla, ['Pyramid of medulla oblongata', 'Medulla oblongata']),
        12538: ('Medullary tegmentum', 'brainstem', medulla, ['Medulla oblongata']),
        12600: ('Inferior olivary nucleus', 'brainstem', medulla, ['Olive', 'Medulla oblongata']),
    }
    data, affine = crop_labels(image, labels)
    for label, (name, cat, parents, replaces) in labels.items():
        details = dict(source_region=ontology[label]['name'], source_acronym=ontology[label]['acronym'])
        if label in {10559, 10561}:
            yield region('allen', label, name, 'median', cat, parents, data == label, affine, replaces, **details)
        else:
            for entry, mesh in bilateral('allen', label, name, cat, parents, data == label, affine, replaces, **details):
                if label == 10368:
                    # This published label has tiny stray components near |x|=92.5,
                    # z=90.5, far from the amygdala. Keep its anatomical component,
                    # but retain the original label centroid/voxel volume as evidence.
                    parts = mesh.split(only_watertight=False)
                    main = max(parts, key=lambda part: part.volume)
                    assert main.volume / mesh.volume > 0.99, 'Unexpected Allen amygdala components'
                    entry['discarded_component_volume_mm3'] = round(mesh.volume - main.volume, 6)
                    mesh = main
                    entry['mesh_volume_mm3'] = round(mesh.volume, 6)
                    entry['faces'] = len(mesh.faces)
                    entry['source_caveat'] = 'Distant tiny components in Allen label 10368 removed; original label centroid and voxel volume retained.'
                    validate_mesh(entry, mesh)
                yield entry, mesh


def cit168():
    image = nib.load(download('cit_det.nii.gz', 'https://osf.io/download/vak6p/',
                             '0072d6ea3c05d1e798743e7d1f732fbc9c50ee6969bc5e68c6bdba3472d26242'))
    striatum = ['Brain', 'Cerebrum', 'Telencephalon', 'Corpus striatum']
    midbrain = ['Brain', 'Brainstem', 'Midbrain']
    labels = {
        1: ('Putamen', 'deep_grey', striatum + ['Dorsal striatum'], ['Putamen'], 'Pu'),
        2: ('Caudate nucleus', 'deep_grey', striatum + ['Dorsal striatum'], ['Caudate nucleus'], 'Ca'),
        3: ('Nucleus accumbens', 'deep_grey', striatum, ['Nucleus accumbens'], 'NAC'),
        5: ('Globus pallidus external', 'deep_grey', striatum + ['Globus pallidus'], ['Globus pallidus external'], 'GPe'),
        6: ('Globus pallidus internal', 'deep_grey', striatum + ['Globus pallidus'], ['Globus pallidus internal'], 'GPi'),
        7: ('Substantia nigra pars compacta', 'brainstem', midbrain + ['Substantia nigra'], ['Substantia nigra'], 'SNc'),
        8: ('Red nucleus', 'brainstem', midbrain, ['Red nucleus'], 'RN'),
        9: ('Substantia nigra pars reticulata', 'brainstem', midbrain + ['Substantia nigra'], ['Substantia nigra'], 'SNr'),
        10: ('Parabrachial pigmented nucleus', 'brainstem', midbrain + ['Ventral tegmental area'], [], 'PBP'),
        12: ('Ventral pallidum', 'basal_forebrain', ['Brain', 'Cerebrum', 'Telencephalon', 'Basal forebrain'], [], 'VeP'),
        13: ('Habenula', 'diencephalon', ['Brain', 'Cerebrum', 'Diencephalon'], ['Habenula'], 'HN'),
        16: ('Subthalamic nucleus', 'diencephalon', ['Brain', 'Cerebrum', 'Diencephalon'], ['Subthalamic nucleus'], 'STH'),
    }
    data, affine = crop_labels(image, labels)
    for label, (name, cat, parents, replaces, code) in labels.items():
        yield from bilateral('cit168', label, name, cat, parents, data == label, affine,
                             replaces, source_region=code)


def julich():
    base = CANLAB + '2020_JulichBrain_v3.0.3/maximum_probability_maps_MPMs_157areas/'
    filename = 'JulichBrainAtlas_3.0_areas_MPM_b_N10_nlin2ICBM152asym2009c_public_11035603b4744231e17e87fd8ebcaf1a'
    image = nib.load(download('julich_mpm.nii.gz', base + filename + '.nii.gz',
                             '59c77edfdfcf5ab4b46c67df301cc82fcb63ea05f004cbb156f543ccd06f8b38'))
    xml = download('julich_mpm.xml', base + filename + '.xml',
                   'b6d153f3dc47f17d26fe0c3065b65ff949640821392804a2bcc375ed53f735a4')
    from xml.etree import ElementTree as ET
    terms = {int(e.attrib['leftgrayvalue']): e for e in ET.parse(xml).iter('Structure')}
    hippo = ['Brain', 'Cerebrum', 'Telencephalon', 'Limbic lobe', 'Hippocampus']
    basal = ['Brain', 'Cerebrum', 'Telencephalon', 'Basal forebrain']
    labels = {
        23: ('Hippocampal CA2', 'hippocampus', hippo),
        24: ('Hippocampal CA3', 'hippocampus', hippo),
        26: ('Dentate gyrus', 'hippocampus', hippo),
        27: ('Hippocampal CA1', 'hippocampus', hippo),
        67: ('Subiculum', 'hippocampus', hippo),
        97: ('Basal forebrain cholinergic groups Ch1–3', 'basal_forebrain', basal),
        111: ('Transsubiculum', 'hippocampus', hippo),
        112: ('Olfactory tubercle', 'basal_forebrain', basal),
        113: ('Islands of Calleja', 'basal_forebrain', basal),
    }
    data, affine = crop_labels(image, [v for label in labels for v in (label, label + 1000)])
    for label, (name, cat, parents) in labels.items():
        term = terms[label]
        for side in ('left', 'right'):
            value = int(term.attrib[side + 'grayvalue'])
            yield region('julich', value, name, side, cat, parents, data == value, affine,
                         source_region=term.text, source_ontology_id=term.attrib['id'])


def hcp1065():
    archive = download('hcp1065.zip',
        'https://github.com/data-others/atlas/releases/download/hcp1065/hcp1065_avg_tracts_nifti.zip',
        '81e0ad75add35c96a5bfd9dc6ede10e5482a8dd180eafcdf2d79249926194510')
    parents = ['Brain', 'Cerebrum', 'Telencephalon', 'White-matter tracts']
    # Compared with every legacy label: other intracerebral bundles already have
    # tract meshes. Fornix replaces a legacy placeholder; gross AC/CC use Allen.
    bundles = {
        'association/C_FPH': 'Cingulum (frontal–parahippocampal)',
        'association/C_FP': 'Cingulum (frontal–parietal)',
        'association/C_PHP': 'Cingulum (parahippocampal–parietal)',
        'association/C_PH': 'Cingulum (parahippocampal)',
        'association/C_PO': 'Cingulum (parolfactory)',
        'association/EMC': 'Extreme capsule',
        'association/PAT': 'Parietal aslant tract',
        'association/VOF': 'Vertical occipital fasciculus',
        'projection/F': 'Fornix',
        'cerebellum/CB': 'Cerebellar intralobar fibres',
    }
    with zipfile.ZipFile(archive) as z:
        for code, name in bundles.items():
            for side, suffix in [('left', '_L'), ('right', '_R')]:
                member = f'nifti/{code}{suffix}.nii.gz'
                image = nib.Nifti1Image.from_bytes(gzip.decompress(z.read(member)))
                path = (parents + ['Cingulum bundle']) if code.startswith('association/C_') else parents
                yield region('hcp1065', code + suffix, name, side, 'tracts', path,
                             np.asarray(image.dataobj) > 0, image.affine,
                             ['Fornix'] if name == 'Fornix' else [], source_region=member)
        member = 'nifti/cerebellum/V.nii.gz'
        image = nib.Nifti1Image.from_bytes(gzip.decompress(z.read(member)))
        yield region('hcp1065', 'cerebellum/V', 'Cerebellar vermis fibres', 'median', 'tracts', parents,
                     np.asarray(image.dataobj) > 0, image.affine, source_region=member)


def jhu():
    assert (OUT / 'FSL-LICENCE.txt').is_file(), 'Redistribution requires models/atlas/FSL-LICENCE.txt'
    path = download('jhu.nii.gz', 'https://neurovault.org/media/images/264/JHU-ICBM-labels-1mm.nii.gz',
                    '3c2bc4a2aab93d388afc8387a2c0af9c20c92beefb6f28030fb4e8c1ffa8989d')
    shutil.copyfile(path, OUT / 'jhu-labels.nii.gz')  # Include the unchanged source with derived JHU meshes.
    image = nib.load(path)
    white = ['Brain', 'Cerebrum', 'Telencephalon', 'White matter of telencephalon']
    labels = {
        3: ('Genu of corpus callosum', white + ['Commissural fibres of telencephalon', 'Corpus callosum']),
        4: ('Body of corpus callosum', white + ['Commissural fibres of telencephalon', 'Corpus callosum']),
        5: ('Splenium of corpus callosum', white + ['Commissural fibres of telencephalon', 'Corpus callosum']),
        17: ('Anterior limb of internal capsule', white + ['Internal capsule']),
        19: ('Posterior limb of internal capsule', white + ['Internal capsule']),
        21: ('Retrolenticular part of internal capsule', white + ['Internal capsule']),
        23: ('Anterior corona radiata', white + ['Corona radiata']),
        25: ('Superior corona radiata', white + ['Corona radiata']),
        27: ('Posterior corona radiata', white + ['Corona radiata']),
        33: ('External capsule', white),
        47: ('Tapetum', white + ['Commissural fibres of telencephalon', 'Corpus callosum']),
    }
    data, affine = crop_labels(image, [v for label in labels for v in ((label,) if label < 6 else (label, label + 1))])
    for label, (name, parents) in labels.items():
        for side, value in ([('median', label)] if label < 6 else [('right', label), ('left', label + 1)]):
            yield region('jhu', value, name, side, 'white_matter', parents, data == value, affine)


def spinal():
    # A closed elliptical tube, tapering caudally for 60 mm from the lower medulla.
    # It conveys pathway continuation, not cervical vertebral or segment landmarks.
    theta = np.arange(48) * (2 * np.pi / 48)
    vertices = []
    for t in np.linspace(0, 1, 25):
        rx, ry = 5.0 - t, 4.0 - 0.7 * t
        center = np.array([0, -42 + 6 * t, -58 - 60 * t])
        vertices.extend(center + np.c_[rx * np.cos(theta), ry * np.sin(theta), np.zeros(48)])
    vertices.extend([[0, -42, -58], [0, -36, -118]])
    faces = []
    for row in range(24):
        for col in range(48):
            a, b = row * 48 + col, row * 48 + (col + 1) % 48
            faces.extend([[a, b, a + 48], [b, b + 48, a + 48]])
    for col in range(48):
        nxt = (col + 1) % 48
        faces.extend([[1200, col, nxt], [1201, 24 * 48 + nxt, 24 * 48 + col]])
    mesh = trimesh.Trimesh(vertices, faces, process=True)
    mesh.fix_normals()
    entry = dict(id=stable_id('schematic', 'cervical-cord', 'median'),
                 name='Spinal cord (cervical, schematic)', side='median', cat='spinal',
                 parents=['Central nervous system', 'Spinal cord'], replaces=[], source=dict(SOURCES['schematic']),
                 schematic=True, centroid_mni=mesh.center_mass.round(6).tolist(),
                 volume_mm3=round(mesh.volume, 6), mesh_volume_mm3=round(mesh.volume, 6),
                 faces=len(mesh.faces), length_mm=60,
                 caveat='Illustrative tapered continuation from the medulla, not an atlas-derived cord or level-localization model.')
    validate_mesh(entry, mesh)
    yield entry, mesh


def validate_mesh(entry, mesh):
    v, f = np.asarray(mesh.vertices), np.asarray(mesh.faces)
    assert len(v) and len(f) and np.isfinite(v).all(), entry['name']
    assert f.min() >= 0 and f.max() < len(v)
    low, high = v.min(0), v.max(0)
    floor = -150 if entry['schematic'] and entry['cat'] == 'spinal' else -80
    assert np.all(low > [-95, -110, floor]) and np.all(high < [95, 80, 95]), (entry['name'], low, high)
    c = np.asarray(entry['centroid_mni'])
    assert np.linalg.norm(mesh.center_mass - c) < 1, (entry['name'], mesh.center_mass, c)
    if not entry['schematic']:
        assert np.linalg.norm(c - entry['source_centroid_mni']) < 1
    assert entry['side'] in {'left', 'right', 'median'}
    if entry['side'] == 'left': assert c[0] < 0, (entry['name'], c)
    if entry['side'] == 'right': assert c[0] > 0, (entry['name'], c)
    assert mesh.is_watertight and mesh.volume > 0
    assert abs(mesh.volume / entry['mesh_volume_mm3'] - 1) < 0.02
    assert entry['faces'] == len(f) and entry['cat'] in CATEGORIES
    assert entry['id'] >= 200000


def validate_names(entries):
    legacy = {n['label'] for n in json.loads((ROOT / 'models/manifest.json').read_text())['nodes']}
    def walk(n):
        yield n
        for child in n.get('children', []): yield from walk(child)
    existing = {n['name']: n for n in walk(json.loads((ROOT / 'models/tree.json').read_text()))}
    ids, by_name = set(), defaultdict(list)
    for e in entries:
        assert e['id'] not in ids, f"ID collision: {e['id']}"
        ids.add(e['id']); by_name[e['name']].append(e)
        assert set(e['replaces']) <= legacy, (e['name'], e['replaces'])
        if e['name'] in existing or e['name'] in legacy:
            # A rerun may see this atlas already integrated by build.py.
            current_ids = set(existing.get(e['name'], {}).get('ids', []))
            assert e['name'] in e['replaces'] or e['id'] in current_ids, f"Unintentional name collision: {e['name']}"
        assert e['name'] not in e['parents']
    for name, group in by_name.items():
        sides = [e['side'] for e in group]
        assert sorted(sides) in [['left', 'right'], ['median']], (name, sides)
        assert len({tuple(e['parents']) for e in group}) == 1, name


def glb_bytes(items):
    """Small glTF 2.0 writer: baked positions, no transforms, one node per entry."""
    doc = dict(asset={'version': '2.0', 'generator': 'build_meshes.py',
                      'extras': {'coordinate_system': 'MNI152 RAS', 'units': 'millimetres'}},
               scene=0, scenes=[{'nodes': list(range(len(items)))}], nodes=[], meshes=[],
               materials=[{'name': 'Atlas tissue', 'pbrMetallicRoughness':
                           {'baseColorFactor': [0.65, 0.72, 0.8, 1], 'metallicFactor': 0, 'roughnessFactor': 0.8}}],
               accessors=[], bufferViews=[], buffers=[])
    binary = bytearray()
    def accessor(array, kind, component):
        array = np.ascontiguousarray(array)
        binary.extend(b'\0' * (-len(binary) % 4))
        view = len(doc['bufferViews'])
        doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': array.nbytes})
        binary.extend(array.tobytes())
        a = dict(bufferView=view, componentType=component, count=len(array), type=kind)
        if kind == 'VEC3':
            a.update(min=array.min(0).tolist(), max=array.max(0).tolist())
        doc['accessors'].append(a)
        return len(doc['accessors']) - 1
    for entry, mesh in items:
        p = accessor(np.asarray(mesh.vertices, dtype='<f4'), 'VEC3', 5126)
        n = accessor(np.asarray(mesh.vertex_normals, dtype='<f4'), 'VEC3', 5126)
        small = len(mesh.vertices) < 65536
        f = accessor(np.asarray(mesh.faces, dtype='<u2' if small else '<u4').ravel(), 'SCALAR', 5123 if small else 5125)
        name = f"{entry['name']}|{entry['side']}"
        doc['nodes'].append({'name': name, 'mesh': len(doc['meshes']),
                             'extras': {k: entry[k] for k in ['id', 'name', 'side', 'cat', 'schematic']}})
        doc['meshes'].append({'name': name, 'primitives': [{'attributes': {'POSITION': p, 'NORMAL': n},
                                                        'indices': f, 'material': 0, 'mode': 4}]})
    doc['buffers'] = [{'byteLength': len(binary)}]
    text = json.dumps(doc, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()
    text += b' ' * (-len(text) % 4)
    binary.extend(b'\0' * (-len(binary) % 4))
    return (struct.pack('<4sII', b'glTF', 2, 28 + len(text) + len(binary))
            + struct.pack('<I4s', len(text), b'JSON') + text
            + struct.pack('<I4s', len(binary), b'BIN\0') + binary)


def validate_glb(raw, entries):
    assert len(raw) <= 25_000_000, f'GLB exceeds 25 MB: {len(raw)} bytes'
    magic, version, size = struct.unpack_from('<4sII', raw)
    assert (magic, version, size) == (b'glTF', 2, len(raw))
    length = struct.unpack_from('<I', raw, 12)[0]
    doc = json.loads(raw[20:20 + length]); blob = raw[28 + length:]
    def array(index):
        a = doc['accessors'][index]; view = doc['bufferViews'][a['bufferView']]
        dtype = {5126: '<f4', 5123: '<u2', 5125: '<u4'}[a['componentType']]
        cols = 3 if a['type'] == 'VEC3' else 1
        return np.frombuffer(blob, dtype=dtype, count=a['count'] * cols,
                             offset=view['byteOffset'] + a.get('byteOffset', 0)).reshape(-1, cols)
    by_id = {e['id']: e for e in entries}
    assert len(doc['nodes']) == len(entries) == len(doc['meshes'])
    assert doc['scenes'][0]['nodes'] == list(range(len(entries)))
    seen = set()
    for node in doc['nodes']:
        assert not {'matrix', 'translation', 'rotation', 'scale'} & node.keys()
        key = node['extras']['id']; assert key not in seen; seen.add(key)
        p = doc['meshes'][node['mesh']]['primitives'][0]
        v = array(p['attributes']['POSITION']); f = array(p['indices']).reshape(-1, 3)
        normals = array(p['attributes']['NORMAL'])
        assert np.isfinite(normals).all() and np.allclose(np.linalg.norm(normals, axis=1), 1, atol=1e-4), by_id[key]['name']
        validate_mesh(by_id[key], trimesh.Trimesh(v, f, process=False))
    assert seen == by_id.keys()


def checkpoint(items):
    items = sorted(items, key=lambda item: item[0]['id'])
    entries = [e for e, _ in items]
    validate_names(entries)
    raw = glb_bytes(items)
    validate_glb(raw, entries)
    OUT.mkdir(parents=True, exist_ok=True)
    GLB.with_suffix('.glb.tmp').write_bytes(raw)
    manifest = OUT / 'manifest.json'
    manifest.with_suffix('.json.tmp').write_text(json.dumps(entries, indent=2, ensure_ascii=False, allow_nan=False) + '\n')
    # Publish geometry before the catalogue that advertises its new identifiers.
    GLB.with_suffix('.glb.tmp').replace(GLB)
    manifest.with_suffix('.json.tmp').replace(manifest)
    print(f'Checkpoint: {len(entries)} meshes, {len(raw) / 1_000_000:.2f} MB, all geometric checks passed', flush=True)


def self_test():
    grid = np.indices((25, 29, 31))
    mask = sum(((grid[i] - c) / r) ** 2 for i, (c, r) in enumerate(zip([12, 14, 15], [7, 8, 9]))) <= 1
    affine = np.array([[-0.7, 0, 0, -7], [0, 0, 0.8, -42], [0, 0.9, 0, -20], [0, 0, 0, 1]])
    item = region('suit', 'test', 'Test ellipsoid', 'left', 'cerebellum', ['Brain'], mask, affine)
    validate_glb(glb_bytes([item]), [item[0]])
    assert stable_id('suit', 'test', 'left') == item[0]['id']
    bad = dict(item[0], side='right')
    try:
        validate_mesh(bad, item[1])
    except AssertionError:
        pass
    else:
        raise AssertionError('Handedness validation failed to reject a wrong-side mesh')
    print('Self-test passed: reflected/permuted affine, volume/centroid preservation, GLB round-trip, wrong-side rejection')


BUILDERS = {'suit': suit, 'aan': aan, 'neudorfer': neudorfer, 'allen': allen,
            'cit168': cit168, 'julich': julich, 'hcp1065': hcp1065, 'jhu': jhu, 'schematic': spinal}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', nargs='+', choices=BUILDERS, default=list(BUILDERS))
    parser.add_argument('--validate-only', action='store_true')
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    if args.self_test:
        self_test(); return
    if args.validate_only:
        entries = json.loads((OUT / 'manifest.json').read_text())
        validate_names(entries); validate_glb(GLB.read_bytes(), entries)
        print(f'Validated {len(entries)} atlas meshes'); return
    items = []
    for key, build in BUILDERS.items():
        if key in args.sources:
            print(f'Extract {key}', flush=True)
            items.extend(build())
            checkpoint(items)
    print('\nName\tSide\tSource\tFaces\tVolume (mm³)')
    for e, _ in sorted(items, key=lambda item: (item[0]['name'], item[0]['side'])):
        print(f"{e['name']}\t{e['side']}\t{e['source']['atlas']}\t{e['faces']}\t{e['volume_mm3']:.3f}")
    print('\nMeshes by source:', dict(Counter(e['source']['atlas'] for e, _ in items)))


if __name__ == '__main__':
    main()
