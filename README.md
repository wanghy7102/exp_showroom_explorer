# Warm Contemporary Showroom (`exp_showroom_explorer`)

A furnished, walkable 2-storey **Warm Contemporary** model-home showroom built for **Godot 4.8** (1 unit = 1 metre), featuring interactive hinged, sliding pocket, bypass closet, 3-panel patio slider, and overhead garage doors, reachable room light switches, and an Afternoon / Evening lighting toggle.

## Quick Start

### Open & Play in Godot 4.8
1. Open `/Applications/Godot.app` and import `/Users/hwang/Projects/exp_showroom_explorer/project.godot`.
2. Press **F5** (Play Project) to launch `res://scenes/Main.tscn`.
3. Inspect or edit the architectural geometry directly in `res://scenes/ShowroomHouse.tscn` without pressing Play (grouped by exterior, shell, Floor 1, Floor 2, staircase, roofs, interactive doors, and lighting/switches).

### Command-Line Launch
```bash
/Applications/Godot.app/Contents/MacOS/Godot --path /Users/hwang/Projects/exp_showroom_explorer
```

## Controls
| Key / Input | Action |
| :--- | :--- |
| `W` `A` `S` `D` / Arrow Keys | Walk |
| `Shift` | Sprint |
| Mouse | Look around |
| `E` or Left-Click | Open/close door or toggle light switch |
| `F` | Toggle Afternoon / Evening lighting |
| `Tab` / `Esc` | Release / recapture mouse cursor |
| `R` | Reset player to front porch approach |
| `H` | Toggle help overlay |

## House Program & Totals
- **Footprint:** 14.40 m wide (E–W) × 13.00 m deep (N–S), plus covered North patio (9.40 m × 3.40 m) and covered South front entry porch (3.40 m × 2.00 m).
- **Orientation:** `+Z` = South (street/front), `-Z` = North (backyard/covered patio), `+X` = East, `-X` = West, `+Y` = Up.
- **Storeys & Heights:**
  - **Floor 1 (Ground, step-free):** FFL `0.00 m`, clear ceiling `2.70 m`
  - **Floor 2 (Upper):** FFL `3.06 m`, clear ceiling `2.60 m` (18 equal risers × `0.170 m`, `0.280 m` tread, `1.10 m` flight width)
- **Bedrooms (3 total):**
  - Floor 1: **Primary Suite** (bedroom `3.68 m × 4.30 m`, private full bath `3.68 m × 2.76 m`, walk-in closet `3.68 m × 1.82 m`)
  - Floor 2: **Bedroom 2** (`4.30 m × 4.34 m` + walk-in closet `3.28 m × 1.58 m`), **Bedroom 3** (`4.30 m × 4.00 m` + built-in wardrobe)
- **Bathrooms (2 full + 1 half):**
  - Floor 1: **Primary Full Bath** (double vanity, soaking tub, walk-in glass rain shower, toilet), **Guest Powder Room** (`2.06 m × 2.40 m`, off foyer vestibule — no bedroom crossing)
  - Floor 2: **Shared Full Bath** (`4.30 m × 2.28 m`, stacked directly over Mudroom/Laundry plumbing)
- **Shared & Utility Spaces:**
  - 2-Car Garage (`6.00 m × 6.20 m`) with parked EV, EV wallbox charger & electrical power panel
  - Mudroom & Laundry (`3.32 m × 2.12 m`) + Walk-In Pantry (`2.56 m × 2.12 m`)
  - Open Great Room (`4.20 m × 7.00 m` Living/Dining) & Island Kitchen (`6.00 m × 3.96 m`)
  - Upstairs Flex Loft & Dual Workstation + South Reading Landing

## Compact Floor Plan (North Up)

```text
                    N (Backyard / Covered Patio 9.4 x 3.4 m)
  +-------------------+------------------------+-------------------+
  |  Island Kitchen   |   Dining / Patio Slider|  Primary Bedroom  |
  |   (6.0 x 4.0 m)   |     Great Room         |   (3.7 x 4.3 m)   |
  |  [P]      [P]     |   (4.2 x 7.0 m)   [D]  |      [P]          |
  +---------+---------+------------------------+-------------------+
  | Mud/Ldy | Pantry  |   Mid-Landing (1.53m)  |  Primary Bath     |
  |(3.3x2.1)|(2.6x2.1)|   ^ F1 (East) | F2 v   |   (3.7 x 2.8 m)   |
  +---[D]---+---------+   |  Stair    |  |     |      [P]          |
  |                   |   +-----------+--+     +-------------------+
  |   2-Car Garage    |          Gallery Hall  |  Primary WIC      |
  |   (6.0 x 6.2 m)   |            (1.56 m)    +--------+----------+
  |                   |   Entry Foyer          | Coat   | Powder   |
  |  [Overhead Door]  |       [D] Sidelight    | Closet | (2.1x2.4)|
  +-------------------+------------------------+--------+----------+
                    S (Street / Driveway / Front Porch)

Floor 2 (above X = 0.00 .. 10.52 m; East wing is single-storey roof)
  +-------------------+------------------------+
  |    Bedroom 3      |      Flex Loft &       |
  |   (4.3 x 4.0 m)   |    Dual Workstation    |
  |              [D]  |                        |
  +-------------------+   Upper                |
  | Shared Full Bath  |   Hallway              |
  |   (4.3 x 2.3 m)   |   (1.62 m)  +--------+ |
  +--------------+--+-+             | Mid    | |
  | Bed 2 WIC    |LN| |             | Stair  | |
  +--------[P]---+--+ |             | Well   | |
  |    Bedroom 2      |             +--------+ |
  |   (4.3 x 4.3 m)   |     Top Landing &      |
  |              [D]  |     Reading Nook       |
  +-------------------+------------------------+
  [D] = Hinged Door   [P] = Sliding Pocket Door   LN = Hall Linen
```

## Regenerating & Verifying
Source generators and editable Blender `.blend` files live in `assets_src/` (ignored by Godot via `assets_src/.gdignore`):
```bash
python3 assets_src/generate_textures.py
/Applications/Blender.app/Contents/MacOS/Blender -b --python assets_src/build_blender_assets.py
python3 assets_src/build_house_scene.py        # runs 55-check geometric clearance audit
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --import
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script res://tests/verify_walkthrough.gd
```

See [ASSET_CREDITS.md](ASSET_CREDITS.md) for asset provenance and CC0 licenses.
