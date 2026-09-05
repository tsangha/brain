"""fsaverage cortex -> models/cortex/{lh,rh}.bin + cortex.json (+ registration of the legacy Z-Anatomy model into MNI152 mm).
Canonical frame for the whole atlas: MNI152 mm, RAS (+x right, +y anterior, +z superior).
usage: .venv/bin/python build_cortex.py"""
import json, os, struct, sys
import numpy as np, nibabel as nib
from collections import Counter, defaultdict

FS = os.path.expanduser('~/mne_data/MNE-fsaverage-data/fsaverage')
OUT = 'models/cortex'; os.makedirs(OUT, exist_ok=True)
NAMES = json.load(open(f'{OUT}/names.json')) if os.path.exists(f'{OUT}/names.json') else {}

# surface RAS (tkr) -> scanner RAS (MNI305) -> MNI152
orig = nib.load(f'{FS}/mri/orig.mgz')
tkr2scan = orig.header.get_vox2ras() @ np.linalg.inv(orig.header.get_vox2ras_tkr())
mni305to152 = np.array([[0.9975, -0.0073, 0.0176, -0.0429], [0.0146, 1.0009, -0.0024, 1.5496], [-0.0130, -0.0093, 0.9971, 1.1840], [0, 0, 0, 1]])
TO_MNI = mni305to152 @ tkr2scan

DK_LOBE = {'Frontal lobe': 'superiorfrontal rostralmiddlefrontal caudalmiddlefrontal parsopercularis parstriangularis parsorbitalis lateralorbitofrontal medialorbitofrontal precentral paracentral frontalpole',
           'Parietal lobe': 'superiorparietal inferiorparietal supramarginal postcentral precuneus',
           'Temporal lobe': 'superiortemporal middletemporal inferiortemporal bankssts fusiform transversetemporal temporalpole',
           'Occipital lobe': 'lateraloccipital lingual cuneus pericalcarine',
           'Limbic lobe': 'rostralanteriorcingulate caudalanteriorcingulate posteriorcingulate isthmuscingulate parahippocampal entorhinal',
           'Insula': 'insula'}
LOBE_OF = {c: l for l, cs in DK_LOBE.items() for c in cs.split()}
DK_NAME = {'bankssts': 'Banks of superior temporal sulcus', 'caudalanteriorcingulate': 'Caudal anterior cingulate cortex', 'caudalmiddlefrontal': 'Caudal middle frontal gyrus', 'cuneus': 'Cuneus', 'entorhinal': 'Entorhinal cortex', 'fusiform': 'Fusiform gyrus', 'inferiorparietal': 'Inferior parietal lobule', 'inferiortemporal': 'Inferior temporal gyrus', 'isthmuscingulate': 'Isthmus of cingulate gyrus', 'lateraloccipital': 'Lateral occipital cortex', 'lateralorbitofrontal': 'Lateral orbitofrontal cortex', 'lingual': 'Lingual gyrus', 'medialorbitofrontal': 'Medial orbitofrontal cortex', 'middletemporal': 'Middle temporal gyrus', 'parahippocampal': 'Parahippocampal gyrus', 'paracentral': 'Paracentral lobule', 'parsopercularis': 'Pars opercularis', 'parsorbitalis': 'Pars orbitalis', 'parstriangularis': 'Pars triangularis', 'pericalcarine': 'Pericalcarine cortex', 'postcentral': 'Postcentral gyrus', 'posteriorcingulate': 'Posterior cingulate cortex', 'precentral': 'Precentral gyrus', 'precuneus': 'Precuneus', 'rostralanteriorcingulate': 'Rostral anterior cingulate cortex', 'rostralmiddlefrontal': 'Rostral middle frontal gyrus', 'superiorfrontal': 'Superior frontal gyrus', 'superiorparietal': 'Superior parietal lobule', 'superiortemporal': 'Superior temporal gyrus', 'supramarginal': 'Supramarginal gyrus', 'frontalpole': 'Frontal pole', 'temporalpole': 'Temporal pole', 'transversetemporal': 'Transverse temporal gyrus', 'insula': 'Insula'}

SCHEMES = [  # key, annot file, name-cleaner
  ('dk', 'aparc', lambda c: DK_NAME.get(c) or NAMES.get('dk', {}).get(c, {}).get('name') or c),
  ('destrieux', 'aparc.a2009s', lambda c: NAMES.get('destrieux', {}).get(c, {}).get('name') or c),
  ('hcp', 'HCPMMP1', lambda c: (lambda k: (NAMES.get('hcp', {}).get(k, {}).get('name') or f'Area {k}'))(c[2:-4])),
  ('hcpsec', 'HCPMMP1_combined', lambda c: c),
  ('ba', 'PALS_B12_Brodmann', lambda c: c.replace('Brodmann.', 'Brodmann area ')),
  ('yeo7', 'Yeo2011_7Networks_N1000', lambda c: NAMES.get('yeo7', {}).get(c.split('_')[-1], c)),
  ('yeo17', 'Yeo2011_17Networks_N1000', lambda c: NAMES.get('yeo17', {}).get(c.split('_')[-1], c)),
]
SKIP = {'unknown', 'Unknown', '???', 'corpuscallosum', 'Medial_wall', 'FreeSurfer_Defined_Medial_Wall'}
def cid(scheme, hemi, label): return 100000 + scheme * 10000 + hemi * 5000 + label

hemis, schemes = {}, {}
for hi, h in enumerate(['lh', 'rh']):
    pial, faces = nib.freesurfer.read_geometry(f'{FS}/surf/{h}.pial')
    infl, _ = nib.freesurfer.read_geometry(f'{FS}/surf/{h}.inflated')
    pial = nib.affines.apply_affine(TO_MNI, pial)
    infl = infl + np.array([[-45 if h == 'lh' else 45, 0, 0]])   # inflated hemispheres overlap; push them apart
    sulc = nib.freesurfer.read_morph_data(f'{FS}/surf/{h}.sulc')
    labels = {}
    for si, (key, annot, clean) in enumerate(SCHEMES):
        lab, ctab, names = nib.freesurfer.read_annot(f'{FS}/label/{h}.{annot}.annot')
        names = [n.decode() for n in names]
        sc = schemes.setdefault(key, {'labels': {}})
        lab = lab.astype(np.int64); lab[lab < 0] = 0
        used = [int(x) for x in np.unique(lab)]
        for li in used:
            code = names[li]
            if code in SKIP or code.startswith('LOBE.') and key == 'ba': continue
            base = code[2:] if key == 'hcp' else code
            e = sc['labels'].setdefault(base, {'name': clean(code), 'color': [int(c) for c in ctab[li][:3]], 'sides': {}})
            e['sides']['left' if h == 'lh' else 'right'] = {'label': li, 'id': cid(si, hi, li), 'n': int((lab == li).sum())}
        labels[key] = lab.astype(np.uint16)
    hemis[h] = dict(pial=pial, infl=infl, faces=faces, sulc=sulc, labels=labels)

# ---- hierarchy by vertex overlap: lobe > DK > Destrieux > HCP area ; plus cross-cutting views
def parent_map(child_key, parent_key):
    """child label code -> parent label code with max shared vertices (summed over hemispheres)."""
    votes = defaultdict(Counter)
    for h, H in hemis.items():
        c, p = H['labels'][child_key], H['labels'][parent_key]
        for (ci, pi), n in Counter(zip(c.tolist(), p.tolist())).items():
            votes[ci][pi] += n
    idx = {}
    for key in (child_key, parent_key):
        for base, e in schemes[key]['labels'].items():
            for s in e['sides'].values(): idx[(key, s['label'])] = base
    out = {}
    for ci, cnt in votes.items():
        if (child_key, ci) not in idx: continue
        for pi, _ in cnt.most_common():
            if (parent_key, pi) in idx: out[idx[(child_key, ci)]] = idx[(parent_key, pi)]; break
    return out

def leaf(key, base):
    e = schemes[key]['labels'][base]
    return {'name': e['name'], 'scheme': key, 'code': base, 'ids': sorted(s['id'] for s in e['sides'].values()),
            'sides': {side: s['id'] for side, s in e['sides'].items()}, 'color': e['color'], 'cat': 'cortex'}

def nest(parent_key, child_key, leaves_by_parent=None):
    pm = parent_map(child_key, parent_key)
    kids = defaultdict(list)
    for c, p in pm.items(): kids[p].append(c)
    return kids

dk_of_des, des_of_hcp = nest('dk', 'destrieux'), nest('destrieux', 'hcp')
def des_node(code):
    n = leaf('destrieux', code)
    n['children'] = [leaf('hcp', c) for c in sorted(des_of_hcp.get(code, []))]
    return n
def dk_node(code):
    n = leaf('dk', code)
    n['children'] = [des_node(c) for c in sorted(dk_of_des.get(code, []))]
    return n
lobes = defaultdict(list)
for code in schemes['dk']['labels']: lobes[LOBE_OF.get(code, 'Other')].append(code)
cortex = {'name': 'Cerebral cortex', 'children': [{'name': lobe, 'children': [dk_node(c) for c in sorted(codes)]} for lobe, codes in lobes.items()]}

y17_of_y7 = nest('yeo7', 'yeo17')
hcp_sec = nest('hcpsec', 'hcp')
views = {'name': 'Cortical maps', 'children': [
  {'name': 'Brodmann areas', 'children': [leaf('ba', c) for c in sorted(schemes['ba']['labels'], key=lambda c: (len(c), c))]},
  {'name': 'Functional networks (Yeo)', 'children': [dict(leaf('yeo7', c), children=[leaf('yeo17', k) for k in sorted(y17_of_y7.get(c, []))]) for c in sorted(schemes['yeo7']['labels'])]},
  {'name': 'Glasser multimodal parcellation', 'children': [dict(leaf('hcpsec', c), refs=[schemes['hcp']['labels'][k]['name'] for k in sorted(hcp_sec.get(c, []))]) for c in sorted(schemes['hcpsec']['labels'])]},
]}

# ---- write binaries (positions int16 in 0.01 mm, faces uint32, sulc uint8, labels uint16 per scheme)
meta = {'schemes': [s[0] for s in SCHEMES], 'hemis': {}, 'ids': {}}
for h, H in hemis.items():
    parts, layout, off = [], [], 0
    def put(name, arr):
        global off
        raw = np.ascontiguousarray(arr).tobytes(); layout.append({'name': name, 'dtype': str(arr.dtype), 'count': int(arr.size), 'offset': off}); parts.append(raw); off += len(raw)
    put('pial', np.round(H['pial'] * 100).astype(np.int16)); put('infl', np.round(H['infl'] * 100).astype(np.int16))
    put('faces', H['faces'].astype(np.uint32))
    s = H['sulc']; put('sulc', np.clip((s - s.min()) / (s.max() - s.min()) * 255, 0, 255).astype(np.uint8))
    for key, _, _ in SCHEMES: put(key, H['labels'][key])
    open(f'{OUT}/{h}.bin', 'wb').write(b''.join(parts))
    meta['hemis'][h] = {'n': int(len(H['pial'])), 'layout': layout}
for si, (key, _, _) in enumerate(SCHEMES):
    for base, e in schemes[key]['labels'].items():
        for side, s in e['sides'].items(): meta['ids'][s['id']] = {'scheme': key, 'hemi': 0 if side == 'left' else 1, 'label': s['label'], 'name': e['name'], 'side': side, 'color': e['color']}
json.dump(meta, open(f'{OUT}/cortex.json', 'w'))
json.dump({'cortex': cortex, 'views': views}, open(f'{OUT}/tree.json', 'w'))

# ---- register the legacy Z-Anatomy model (brain.glb) into MNI152 mm using matched cortical centroids
OLD2DES = {'Precentral gyrus': 'G_precentral', 'Postcentral gyrus': 'G_postcentral', 'Central sulcus': 'S_central', 'Calcarine sulcus': 'S_calcarine', 'Cuneus': 'G_cuneus',
  'Lingual gyrus': 'G_oc-temp_med-Lingual', 'Superior frontal gyrus': 'G_front_sup', 'Middle frontal gyrus': 'G_front_middle', 'Superior temporal sulcus': 'S_temporal_sup', 'Precuneus': 'G_precuneus',
  'Supramarginal gyrus': 'G_pariet_inf-Supramar', 'Angular gyrus': 'G_pariet_inf-Angular', 'Superior parietal lobule': 'G_parietal_sup', 'Occipital pole': 'Pole_occipital', 'Temporal pole': 'Pole_temporal',
  'Parieto-occipital sulcus': 'S_parieto_occipital', 'Intraparietal sulcus': 'S_intrapariet_and_P_trans', 'Middle temporal gyrus': 'G_temporal_middle', 'Inferior temporal gyrus': 'G_temporal_inf',
  'Collateral sulcus': 'S_collat_transv_ant', 'Opercular part of inferior frontal gyrus': 'G_front_inf-Opercular', 'Triangular part of inferior frontal gyrus': 'G_front_inf-Triangul', 'Orbital part of inferior frontal gyrus': 'G_front_inf-Orbital',
  'Straight gyrus (Gyrus rectus)': 'G_rectus', 'Olfactory sulcus': 'S_orbital-H_Shaped', 'Superior frontal sulcus': 'S_front_sup', 'Inferior frontal sulcus': 'S_front_inf', 'Circular sulcus of insula': 'S_circular_insula_sup',
  'Lateral occipitotemporal gyrus': 'G_oc-temp_lat-fusifor', 'Medial occipitotemporal gyrus (Parahippocampal)': 'G_oc-temp_med-Parahip', 'Transverse temporal gyri': 'G_temp_sup-G_T_transv', 'Temporal plane': 'G_temp_sup-Plan_tempo',
  'Subparietal sulcus': 'S_subparietal', 'Paracentral sulcus': 'G_and_S_paracentral', 'Postcentral sulcus': 'S_postcentral', 'Inferior temporal sulcus': 'S_temporal_inf', 'Lateral occipital gyrus (Middle occipital gyrus)': 'G_occipital_middle',
  'Superior occipital gyri': 'G_occipital_sup', 'Hippocampus': None}
glb = '/tmp/brain_plain.glb'
if os.path.exists(glb):
    b = open(glb, 'rb').read(); ln = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + ln]); binb = b[28 + ln:]
    def acc(i):
        a = j['accessors'][i]; bv = j['bufferViews'][a['bufferView']]; o = bv['byteOffset'] + a.get('byteOffset', 0); st = bv.get('byteStride', 12)
        return np.array([np.frombuffer(binb, np.float32, 3, o + k * st) for k in range(a['count'])])
    des_idx = {}
    for base, e in schemes['destrieux']['labels'].items():
        for side, s in e['sides'].items(): des_idx[(base, side)] = s['label']
    src, dst = [], []
    for n in j['nodes']:
        e = n.get('extras', {}); code = OLD2DES.get(e.get('bx_label'))
        if not code or (code, e['bx_side']) not in des_idx: continue
        H = hemis['lh' if e['bx_side'] == 'left' else 'rh']
        dst.append(H['pial'][H['labels']['destrieux'] == des_idx[(code, e['bx_side'])]].mean(0))
        src.append(acc(j['meshes'][n['mesh']]['primitives'][0]['attributes']['POSITION']).mean(0))
    src, dst = np.array(src), np.array(dst)
    A = np.c_[src, np.ones(len(src))]
    keep = np.ones(len(src), bool)
    for _ in range(3):                                         # robust: drop gross outliers (mislabelled legacy meshes) and refit
        coef, *_ = np.linalg.lstsq(A[keep], dst[keep], rcond=None)   # dst = A @ coef  (4x3)
        res = np.linalg.norm(A @ coef - dst, axis=1); keep = res < 25
    M = np.eye(4); M[:3, :] = coef.T                          # column-vector form: mni = M @ [old,1]
    res = res[keep]
    json.dump({'matrix': M.tolist(), 'landmarks': len(src), 'residual_mm_mean': float(res.mean()), 'residual_mm_max': float(res.max())}, open('models/registration.json', 'w'), indent=1)
    print(f'legacy model registration: {len(src)} landmarks, residual mean {res.mean():.1f} mm, max {res.max():.1f} mm, scale {np.linalg.norm(coef[:3], axis=0).round(1)}')

def count(n): return 1 + sum(count(c) for c in n.get('children', []))
print('cortex tree', count(cortex), 'nodes; views', count(views), '; ids', len(meta['ids']))
