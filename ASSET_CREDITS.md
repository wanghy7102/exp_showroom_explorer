# Asset Credits & Licenses

All textures and 3D hero models in this project are **original, procedurally generated assets** created specifically for `exp_showroom_explorer` using deterministic pure-Python scripts in `assets_src/` (excluded from Godot import via `assets_src/.gdignore`). No third-party paid or unverified downloads were used.

> **Note on authoring tools:** Blender was not installed in this environment, so deterministic pure-Python glTF 2.0 (`.glb`) and PNG generators in `assets_src/` plus editable Godot `.tscn` architectural geometry serve as local editable substitutes. All `.glb` models use real vertex normals, UVs, PBR materials, and floor-centered origins.

## Textures (`assets/textures/`)

- **Creator:** Original procedural generator (`assets_src/generate_textures.py`)
- **License:** CC0 1.0 Universal (Public Domain Dedication — unrestricted reuse & repository redistribution)
- **Modifications:** None (generated directly at 512×512 seamless PNG)

| File | Description |
| :--- | :--- |
| `oak_planks.png` | Light white-oak flooring planks with subtle grain & seams |
| `oak_veneer.png` | Continuous straight-grain light oak veneer (no plank seams) for cabinetry, doors & furniture |
| `warm_plaster.png` | Soft warm architectural plaster micro-grain |
| `cedar_siding.png` | Vertical warm cedar tongue-and-groove cladding & soffits |
| `quartz_vein.png` | Off-white countertop quartz with subtle warm-grey veins |
| `bath_tile.png` | Large-format pale warm terrazzo/porcelain bath tile |
| `garage_concrete.png` | Troweled concrete slab for garage & driveway |
| `patio_pavers.png` | Running-bond architectural concrete pavers |
| `woven_rug.png` | Warm oatmeal woven area rug texture |
| `linen_upholstery.png` | Soft bouclé/linen fabric texture for bedding & upholstery |
| `lawn_grass.png` | Seamless natural lawn grass texture |

## 3D Models (`assets/models/`)

- **Creator:** Original procedural generator (`assets_src/generate_models.py`)
- **License:** CC0 1.0 Universal (Public Domain Dedication — unrestricted reuse & repository redistribution)
- **Modifications:** None (generated directly as glTF 2.0 binary `.glb`)

| File | Description | Approx. Dimensions (W × D × H) |
| :--- | :--- | :--- |
| `soaking_tub.glb` | Oval freestanding soaking tub + floor-mount matte-black filler | 1.62 m × 0.76 m × 0.58 m |
| `toilet.glb` | Skirted one-piece modern porcelain toilet | 0.42 m × 0.68 m × 0.78 m |
| `sink_faucet.glb` | Sculptural matte-black gooseneck faucet | 0.08 m × 0.18 m × 0.32 m |
| `sofa_3seat.glb` | 3-seat Warm Contemporary sofa with oak plinth & throw pillows | 2.20 m × 0.90 m × 0.80 m |
| `loveseat.glb` | 2-seat loft / patio lounge sofa | 1.65 m × 0.86 m × 0.80 m |
| `armchair.glb` | Curved contemporary reading chair | 0.78 m × 0.80 m × 0.80 m |
| `dining_chair.glb` | Oak + upholstered curved-back dining chair | 0.48 m × 0.50 m × 0.80 m |
| `bar_stool.glb` | Oak & matte-black counter stool with footrest | 0.42 m × 0.42 m × 0.66 m |
| `pendant_lamp.glb` | Matte-black cord & warm frosted globe pendant | 0.23 m × 0.23 m × 0.82 m |
| `potted_plant.glb` | Ceramic planter with branching indoor ficus/olive foliage | ~0.50 m × 0.50 m × 1.35 m |
| `modern_ev.glb` | Contemporary electric SUV parked in Garage West bay | 1.84 m × 4.38 m × 1.54 m |
| `outdoor_tree.glb` | Multi-canopy sculptural landscaping tree | ~2.3 m × 2.3 m × 4.0 m |
