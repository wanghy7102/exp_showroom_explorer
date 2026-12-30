# Asset Credits & Licenses

All textures and 3D hero models in this project are **original assets** created specifically for `exp_showroom_explorer`. Editable source files and generators live in `assets_src/` (excluded from Godot import via `assets_src/.gdignore`). No third-party paid or unverified downloads were used.

## 3D Models (`assets/models/` — Editable Blender 5.3.1 Sources in `assets_src/blender/`)

- **Creator:** Original Blender 5.3.1 procedural/modeling script (`assets_src/build_blender_assets.py`)
- **Editable Sources:** `assets_src/blender/<name>.blend` (20 standalone `.blend` files with applied transforms, smooth shading, beveled/SubSurf geometry, UVs, and Principled BSDF materials)
- **License:** CC0 1.0 Universal (Public Domain Dedication — unrestricted reuse & repository redistribution)
- **Export:** glTF 2.0 binary (`.glb`), Y-up, materials embedded

| File | Blender Source | Description | Approx. Dimensions (W × D × H) |
| :--- | :--- | :--- | :--- |
| `kitchen_sink.glb` | `kitchen_sink.blend` | Hollow brushed-stainless undermount workstation sink, bottom wire grid, basket strainer drain, high-arc matte-black pull-down gooseneck faucet & soap dispenser | 0.83 m × 0.56 m × 0.61 m |
| `bath_sink.glb` | `bath_sink.blend` | Hollow curved white porcelain undermount basin, chrome pop-up drain & overflow ring, matte-black single-lever mixer faucet | 0.50 m × 0.42 m × 0.31 m |
| `alcove_tub.glb` | `alcove_tub.blend` | Hollow porcelain alcove tub with beveled apron, sloped backrest, chrome drain/overflow, matte-black valve, spout & rain shower arm/head | 0.80 m × 1.68 m × 2.03 m |
| `soaking_tub.glb` | `soaking_tub.blend` | SubSurf double-walled oval freestanding tub + matte-black floor-mount filler & hand-shower wand | 1.62 m × 0.76 m × 0.89 m |
| `toilet.glb` | `toilet.blend` | Skirted one-piece modern porcelain toilet with dual-flush chrome button | 0.42 m × 0.68 m × 0.80 m |
| `washer_dryer.glb` | `washer_dryer.blend` | Front-load washer/dryer unit with circular smoked-glass door, chrome ring, rotary dial, LED display & detergent drawer | 0.68 m × 0.68 m × 0.88 m |
| `kitchen_range.glb` | `kitchen_range.blend` | Slide-in stainless induction range with burner rings, 5 metallic knobs, oven viewing window & tubular handle | 0.90 m × 0.67 m × 0.92 m |
| `kitchen_fridge.glb` | `kitchen_fridge.blend` | Counter-depth stainless French-door fridge with bottom freezer drawer, tubular handles & dispenser alcove | 0.90 m × 0.70 m × 2.08 m |
| `bed_king.glb` | `bed_king.blend` | Oak platform king bed, vertical channel-tufted linen headboard, SubSurf mattress, sage duvet, terracotta throw & layered pillows | 2.05 m × 2.03 m × 1.21 m |
| `bed_queen_slate.glb` | `bed_queen_slate.blend` | Oak platform queen bed with slate duvet & layered pillows (Bedroom 3) | 1.64 m × 2.03 m × 1.21 m |
| `bed_queen_sand.glb` | `bed_queen_sand.blend` | Oak platform queen bed with sand duvet & layered pillows (Bedroom 2) | 1.64 m × 2.03 m × 1.21 m |
| `sofa_3seat.glb` | `sofa_3seat.blend` | 3-seat Warm Contemporary oatmeal bouclé sofa with oak plinth & throw pillows | 2.20 m × 0.90 m × 0.80 m |
| `loveseat.glb` | `loveseat.blend` | 2-seat loft / patio lounge sofa | 1.65 m × 0.86 m × 0.80 m |
| `armchair.glb` | `armchair.blend` | Curved contemporary reading chair | 0.78 m × 0.80 m × 0.80 m |
| `dining_chair.glb` | `dining_chair.blend` | Tapered oak + curved-back upholstered dining chair | 0.48 m × 0.50 m × 0.80 m |
| `bar_stool.glb` | `bar_stool.blend` | Oak & matte-black counter stool with footrest ring | 0.42 m × 0.42 m × 0.80 m |
| `pendant_lamp.glb` | `pendant_lamp.blend` | Matte-black cord, brushed brass collar & frosted warm globe pendant | 0.24 m × 0.24 m × 0.83 m |
| `potted_plant.glb` | `potted_plant.blend` | Ceramic planter with branching indoor ficus/olive foliage | ~0.50 m × 0.50 m × 1.35 m |
| `outdoor_tree.glb` | `outdoor_tree.blend` | Multi-canopy sculptural landscaping tree | ~2.3 m × 2.3 m × 4.0 m |
| `modern_ev.glb` | `modern_ev.blend` | Contemporary electric SUV parked in Garage West bay | 1.84 m × 4.38 m × 1.54 m |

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
