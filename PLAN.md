# Brain atlas — plan

## Where we are

- MNI152-mm frame for everything. fsaverage cortex (2 × 163,842 vertices) with five parcellations
  (Desikan–Killiany 34, Destrieux 74, Glasser 180, Brodmann 43, Yeo 7/17), inflate, per-vertex glass.
- Legacy Z-Anatomy meshes (subcortex, brainstem, cerebellum, tracts, vessels, nerves) affine-registered
  into the frame (5 mm mean error) as placeholders.
- 550 selectable structures, 606 hierarchy nodes, 71 pathways drawn as tubes along tract geometry.
- Every node and pathway has a verified write-up (1,082 unique PubMed-checked references), a Kandel
  chapter/page concordance, Wikipedia summary, and live Europe PMC research.

## Remaining work, in order

### 1. User experience (now)
- [x] Three-pane layout, tree + search + pathway list, structured knowledge pane
- [x] Emphasis model: focus bright/solid, context tinted, rest dimmed; automatic glass cortex; click-through
- [x] 3D click selects in place; tree/panel/pathway selections fly; ⌖ focus, ⟲ reset
- [x] Deep links (`#s=Putamen&side=left`, `#p=Papez circuit&i=3`), tree hover previews in 3D
- [ ] Pathway playback: auto-step with timing; branch stations (fan-out to several cortical targets)
- [ ] Slice view: axial/coronal/sagittal cutting plane through the model (keys x/y/z + scroll)
- [ ] Full-text search over content (not just names); search results as a list with snippets
- [ ] Compare mode: pin two structures side by side (function / lesion / connections)
- [ ] Touch/trackpad polish, mobile layout (collapsible panes)
- [ ] Onboarding: first-visit hint overlay instead of the key list in the home pane

### 2. More and finer structures (toward ~1,000)
All sources are MNI-space volumes → marching cubes → smooth → decimate → named meshes with hierarchy.
`build_meshes.py` (to write) mirrors `build_cortex.py`; every new mesh replaces its legacy placeholder.
- [ ] Allen Human Reference Atlas 3D 2020 — 141 structures + Allen ontology (thalamic and hypothalamic
      nuclei, amygdala nuclei, brainstem parts). Direct download: annotation_full.nii.gz.
- [ ] SUIT / Diedrichsen cerebellum — 28 lobules + 4 deep nuclei (replaces legacy cerebellum lobules)
- [ ] CIT168 (Pauli 2018) — 16 basal ganglia / midbrain structures incl. VTA, SN pars compacta/reticulata,
      red nucleus, STN, BNST; CIT168 amygdala — 9 nuclei
- [ ] Neudorfer 2020 hypothalamus — 13 subunits
- [ ] Hippocampal subfields (CA1–4, dentate, subiculum) from an MNI-space atlas
- [ ] Brainstem nuclei (Brainstem Navigator; locus coeruleus, raphe, PAG, solitary nucleus…) — requires
      NITRC registration; this is what unlocks the "missing" stations named in the pathway texts
- [ ] White matter: Yeh population-average tractography bundles (80+) as real fibre geometry instead of tubes
- [ ] Spinal cord stub (cervical) so descending/ascending pathways have a real termination
- [ ] Level of detail: show deepest structures only when zoomed in; merged shells at distance
- [ ] Content for every new structure (same schema, same verification), pathways updated to use them

### 3. Pathways
- [ ] Curated MNI waypoints for routes without a tract mesh (internal capsule, medial forebrain bundle,
      MLF, mammillothalamic tract)
- [ ] Branching routes (one origin, several terminations) and bilateral routes drawn as two tubes
- [ ] Per-station notes (what happens at this synapse / decussation) shown as you step
- [ ] Clinical mode: pick a lesion site, see which pathways and functions are cut

### 4. Knowledge pane
- [ ] Latin / TA2 names and ontology IDs (UBERON, NeuroNames) per structure
- [ ] Figure index for the Kandel concordance ("figures showing X") in addition to pages
- [ ] Gene-expression and Neurosynth panels as opt-in tabs (data is low resolution; keep out of the default view)
- [ ] Periodic re-verification of references; flag retracted papers

### 5. Delivery
- [ ] Compress assets (Draco/meshopt for cortex, gzip/brotli) — current cold load ≈ 25 MB
- [ ] Static hosting (any CDN; no server code); cache headers; preload manifest
- [ ] Move `paint()` vertex loops to a worker or GPU (texture lookup) if hover latency becomes noticeable
- [ ] Automated visual regression (Playwright screenshots per view) in `build.py`
