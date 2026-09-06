# Additional anatomical meshes

`models/atlas.glb` contains **254 meshes for 136 named structures** (118 left/right pairs and 18 unpaired structures), in plain MNI millimetres, RAS. Its size is **13.81 MB**. Each node has an integer `extras.id` matching the flat list in `models/atlas/manifest.json`; node names are `name|side`. There are no node transforms. The viewer alone changes the display axes.

## Rebuild and validate

```sh
# Dependency versions are pinned in the build_meshes.py docstring.
.venv/bin/python build_meshes.py --self-test
.venv/bin/python build_meshes.py
.venv/bin/python build_meshes.py --validate-only
npx --yes @gltf-transform/cli inspect models/atlas.glb
```

`--sources suit` builds just the first source; other source keys are `aan neudorfer allen cit168 julich hcp1065 jhu schematic`. A full build publishes a validated cumulative checkpoint after each source. Downloads are cached under the gitignored `models/atlas/src/` and checked against fixed SHA-256 hashes. Public mirrors are pinned to a commit. A missing or changed download fails rather than silently substituting data; the last completed checkpoint remains usable.

Extraction uses each downloaded label volume's native grid and its NIfTI affine. Marching cubes is followed by Taubin smoothing and topology-preserving decimation. Small normal offsets restore the original isosurface volume without stretching long tracts; the solid's centre of mass is restored to the source label centroid. Face budgets are upper targets, not invented detail: tiny 2 mm atlas regions may have only a few dozen triangles. The largest mesh has 10,248 triangles.

For atlas regions, `volume_mm3` is the labelled voxel count times voxel volume; the schematic cord uses its mesh volume. `mesh_volume_mm3` is the enclosed isosurface volume; these differ, particularly for coarse or one-voxel-wide regions. `centroid_mni` and `source_centroid_mni` record the original label's volume centroid, not a vertex average. Labels spanning both hemispheres are split at x=0 (midline voxels go to the right); genuinely unpaired structures remain `median`.

## Sources used

Full citations, licences, template versions and source labels accompany every mesh in the manifest. **Non-commercial restrictions apply to SUIT, Julich and JHU meshes.** This GLB is a collection of separately licensed meshes, not a blanket permission for commercial reuse.

| Source | Meshes | Licence | What was taken |
| --- | ---: | --- | --- |
| [SUIT / Diedrichsen 2009, 2011](https://diedrichsenlab.org/imaging/propatlas.htm) | 34 | CC BY-NC 3.0 | All 28 lobule/vermis labels and bilateral dentate, interposed and fastigial nuclei. Original SUIT 2.6 AFNI **MNIsegment** distribution, native 2 mm. |
| [Harvard Ascending Arousal Network v2](https://doi.org/10.5061/dryad.zw3r228d2) | 17 | CC0 1.0 | Locus coeruleus, dorsal/median raphe, PAG, parabrachial complex, pedunculopontine and laterodorsal tegmental nuclei, VTA and mesencephalic/oral pontine reticular formation. Original 1 mm consolidated label map. |
| [Neudorfer hypothalamic region v4](https://zenodo.org/records/3942115) | 40 | CC BY 4.0 | Thirteen hypothalamic regions per side, mammillary bodies, zona incerta, BNST, nucleus basalis of Meynert, diagonal band, mammillothalamic tract and inferior thalamic peduncle. Released bilateral 0.5 mm MNI152b labels. |
| [Allen Human Reference Atlas – 3D, 2020 v1](https://download.alleninstitute.org/informatics-archive/allen_human_reference_atlas_3d_2020/version_1/) | 80 | CC BY 4.0 | Fifteen thalamic regions and nine amygdala regions per side; olfactory bulb/tract/anterior nucleus, claustrum, septal nuclei, pretectum, inferior olive, major brainstem parts and gross commissures. Native 0.5 mm MNI152 2009b symmetric labels; Allen ontology graph **16**, as specified in its example code. |
| [CIT168 v1.1.0](https://osf.io/jkzwp/) | 24 | CC BY 4.0 | Striatum and pallidum, SN pars compacta/reticulata, red nucleus, parabrachial pigmented nucleus, ventral pallidum, habenula and STN. Published deterministic MNI152 2009c map, 1 mm; not unregistered CIT168 coordinates. |
| [Julich-Brain v3.0.3](https://search.kg.ebrains.eu/instances/d69b70e2-3002-4eaf-9c61-9c56f019bbc8) | 18 | CC BY-NC-SA 4.0 | Hippocampal CA1–3, dentate gyrus, subiculum, transsubiculum, combined Ch1–3, olfactory tubercle and islands of Calleja. Original 157-area maximum-probability map in MNI152 2009c, 1 mm. No cortical gap maps. |
| [Yeh HCP1065](https://github.com/frankyeh/data-atlas/releases/tag/hcp1065) | 21 | CC BY-SA 4.0 | Five cingulum branches, extreme capsule, parietal aslant tract, vertical occipital fasciculus, fornix and cerebellar intralobar/vermis fibres. Native 0.5 mm binary tract masks in ICBM152 2009a. |
| [JHU ICBM-DTI-81](https://neurovault.org/images/1401/) | 19 | FSL non-commercial licence | Callosal genu/body/splenium, internal-capsule anterior/posterior/retrolenticular parts, corona radiata, external capsule and tapetum. Native 1 mm labels. |
| Teaching schematic | 1 | CC0 1.0 | A closed, tapered cervical cord continuation, 60 mm long, from z=-58 to -118 mm. Its name and metadata explicitly say **schematic**. |

JHU redistribution is permitted without financial return only if its conditions and source accompany the result. Retain [FSL-LICENCE.txt](../models/atlas/FSL-LICENCE.txt), the unchanged [JHU source map](../models/atlas/jhu-labels.nii.gz), and `build_meshes.py` with these meshes. HCP attribution includes the WU-Minn Human Connectome Project. The other sources' required credits and licence links are in each manifest entry.

## Source choices and exclusions

- The separate `cerebellar_atlases` repository defaults to **No Derivatives**. It was not used. The original SUIT download used here is expressly covered by the author's [CC BY-NC 3.0 permission](https://diedrichsenlab.org/imaging/suit_download.htm).
- AAN's Dryad download endpoints returned HTTP 401/403. [CANlab's public mirror](https://github.com/canlab/Neuroimaging_Pattern_Masks) supplies the original CC0 files. It also mirrors the original Julich MNI152 map and its CC BY-NC-SA 4.0 licence; downloading these directly avoids installing a large atlas-service client. AAN's individual masks overlap in places, so its consolidated labels decide ownership.
- Neudorfer's isolated-nuclei archive contains left-only, interpolated masks. The bilateral **MNI152b label volume** was used instead. The published 0.5 mm version avoids expanding the 0.25 mm file to 4.4 GB. Its cropped fornix/anterior commissure were not mistaken for whole tracts.
- AAN supplies the newer, histologically updated VTA; CIT168 supplies nigral subdivisions and the VTA's parabrachial pigmented subregion. Neudorfer supplies the more specific hypothalamus/BNST/basal-forebrain labels. Allen supplies separate amygdala nuclei rather than adding overlapping CIT168 amygdala or coarser Julich amygdala maps. SUIT deep nuclei were retained rather than adding a second overlapping cerebellar-nucleus atlas.
- The HCP archive has 87 masks: 54 tract masks already represented in the site, ten cranial-root masks overlapping legacy nerve anatomy, two gross commissures, and the 21 additions above. Allen supplies the anatomical anterior commissure and corpus callosum instead of the much larger HCP fibre fans; JHU supplies callosal parts. Tract meshes show voxel occupancy envelopes, not individual axons.
- [Brainstem Navigator's licence](https://www.nitrc.org/frs/downloadlink.php/17381) forbids distributing files **or information derived from them** outside one's organisation. No data from it was used. AAL3v2's April 2024 guide does grant GNU GPL permission, but its supplied single-subject MNI template was not verified against MNI152 here. Without a validated mapping, its finer thalamic subdivisions were not merged.

## Still not separately modelled

Cochlear nuclei; superior olivary complex; nucleus of the solitary tract; hypoglossal nucleus; nucleus ambiguus; trigeminal sensory and motor nuclei; pontine nuclei; cuneate and gracile nuclei; medullary and caudal pontine reticular formation; a separate mesencephalic locomotor-region boundary; lateral lemniscus; medial longitudinal fasciculus; rostral ventromedial medulla; thalamic reticular nucleus and pulvinar subdivisions; hippocampal CA4; individual Ch1/Ch2/Ch3; medial forebrain bundle; spinothalamic tract. Basilar pons, medullary tegmentum and combined Ch1–3 are not substitutes for these finer distinctions. Peripheral sense organs, receptors and muscles are out of scope.

## Validation and accuracy limits

Every encoded mesh passes finite-coordinate and unit-normal checks, closed-surface checks, unique-ID/name and bilateral-pair checks, source-centroid agreement within 1 mm, and the requested head bounds (|x|<95, -110<y<80, -80<z<95; the explicitly schematic cord extends below). The GLB loads with `gltf-transform inspect` and an independent trimesh reader, stays below 25 MB, and a cached rebuild reproduces both delivered files byte-for-byte.

Allen's basal-amygdala label contains tiny, distant components near x=±92.5, z=90.5 mm. Only its main anatomical component is rendered; the original label centroid and voxel volume remain in the manifest, alongside the removed component volume. Centroid agreement remains within 1 mm.

MNI152 variants share axes but are not voxel-identical. Different source registrations, probabilistic boundaries, the coarse SUIT grid and the site's fsaverage cortex limit alignment. AAN does not specify its original MNI152 template version precisely. Centroid preservation proves faithful extraction, not anatomical precision in an individual. These are teaching meshes, **not surgical-planning data**.
