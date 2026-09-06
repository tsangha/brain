# Additional anatomical meshes

`build_meshes.py` builds `models/atlas.glb` and `models/atlas/manifest.json` from named atlas regions. Coordinates are MNI152 millimetres, RAS: right is positive x, anterior positive y, superior positive z. The viewer alone changes the display axes. Downloaded volumes and source catalogues stay in the ignored `models/atlas/src/` cache.

## Source catalogue

| Source | Redistribution terms checked | Planned use / current finding |
| --- | --- | --- |
| [Allen Human Reference Atlas – 3D, 2020, v1](https://download.alleninstitute.org/informatics-archive/allen_human_reference_atlas_3d_2020/version_1/) | CC BY 4.0, explicitly stated in its README (effective September 2022) | 141 regions drawn on ICBM152 nonlinear symmetric 2009b; inspect actual label coverage before choosing deep structures. Ontology: Ding et al., 2016, DOI:10.1002/cne.24080. |
| [SUIT / Diedrichsen](https://diedrichsenlab.org/imaging/suit_download.htm) | The SUIT download page grants CC BY-NC 3.0. The separate `cerebellar_atlases` repository defaults to **CC BY-ND**, which forbids distributing changed meshes. | Use only a download covered by the explicit SUIT permission; do not assume the repository's maps are permissively licensed. Diedrichsen et al., 2009 (lobules), 2011 (deep nuclei). |
| [Harvard Ascending Arousal Network v2](https://doi.org/10.5061/dryad.zw3r228d2) | CC0 1.0, confirmed by the Dryad dataset API | Public 1 mm MNI152 masks for locus coeruleus, raphe, periaqueductal grey, parabrachial complex, pedunculotegmental nucleus, reticular formation and VTA. Edlow and Kinney, 2023; anatomical basis: Edlow et al., 2012, PMID:22592840. |
| [Neudorfer hypothalamic region v4](https://zenodo.org/records/3942115) | CC BY 4.0, confirmed by the Zenodo record API | Public 0.25 mm labels explicitly aligned to MNI152 2009b. Thirteen hypothalamic and twelve adjacent structures. Neudorfer et al., 2020, DOI:10.1038/s41597-020-00644-6. |
| [Yeh HCP1065](https://github.com/frankyeh/data-atlas/releases/tag/hcp1065) | CC BY-SA 4.0 for tractography atlases; acknowledge WU-Minn HCP | Public NIfTI tract masks (3.4 MB archive), already in ICBM152 nonlinear asymmetric 2009a. Compare against the site's 54 tract meshes and add missing bundles. Yeh, 2022, DOI:10.1038/s41467-022-32595-4. |
| CIT168 subcortex and amygdala | Verification in progress | Prefer MNI-registered releases, not the unregistered CIT168 template. |
| Julich-Brain | Verification in progress; candidate CC BY-NC-SA | Hippocampal subfields and basal-forebrain groups if public downloads can be verified. |
| Brainstem Navigator; AAL3 | Verification in progress | Do not use login-restricted files or terms that prohibit redistributing derived meshes. |

## Accuracy and scope

These are atlas regions, not measurements from the person looking at the site. Different MNI152 template versions share millimetre axes but are not voxel-identical; a common coordinate frame does not eliminate registration differences. Probability thresholds, atlas label resolution and simplified surfaces limit anatomical detail, especially for tiny nuclei. Existing fsaverage cortex and legacy registered meshes have their own alignment error. None of these meshes is suitable for surgical planning.

A cervical spinal cord continuation may be schematic; its name and manifest must say so. No invented nucleus or tract geometry will be passed off as atlas-derived anatomy. Peripheral sense organs and muscles are out of scope.

## Build status

Source acquisition and licence checks are underway. This document will be updated with the exact sources taken, validation results and unfilled targets as each source is added.
