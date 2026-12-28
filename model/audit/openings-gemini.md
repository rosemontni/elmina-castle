# Independent Wall-by-Wall Openings Audit (`openings-gemini.md`)

**Auditor**: Gemini (Antigravity)  
**Target Build**: `model/castle.blend` (`2026-12-28 12:56:38 UTC`), `model/layout.py`, `model/build.py`  
**Method**:
1. Automated 3D raycast probe (`5×5` normal grid + downward sill-to-floor probe + 11-camera visibility/occlusion projection at `1200×904`) across all **106** entries in `layout.OPENINGS`, **35** special architectural openings (portals, round/octagonal towers, north wing ground arches, courtyard corner doorways/arches, outer parapet corner arch holes), **73** arcade openings (`Outer arcade front/right/gate` + `Inner arcade`), **9** bridge parapet piercings, and **30** outer parapet loopholes (**253 openings total**).
2. Direct visual comparison against all **29** full-resolution photographs in `photos/`.

> **Scope**: Report only (no geometry files edited by Gemini). Actionable geometry items below are flagged for Codex's spatial connectivity & build pass.

---

## A. Priority Findings (Missing Openings, Blocked See-Through Passages, & Trim/Type Mismatches)

### A1. Missing Openings & Stair Landing on `COURT-y` East End (`x ≈ 2.0..2.9`, `y ≈ 1.64`)
- **Photographic evidence**:
  - `PXL_20261227_163553859.jpg` (far left of frame, along `COURT-y` between `S(1.643, -0.005)` and the `COURT+x` corner, directly behind the Keep).
  - `PXL_20261227_164517085.jpg` (bottom-left corner, below the rightmost upper window `S(2.753, 0.775)`).
- **What the photos show**:
  1. A **4-step grey (`CAP`) masonry stair and raised landing** ascending toward `+X` along `COURT-y` (`x ≈ 1.95..2.85`, rising from `COURT = -0.33` to `z ≈ +0.10`).
  2. A **rectangular recessed wall opening / niche with an internal step** cut into `COURT-y` above the middle of that stair/landing (`x ≈ 2.22, z ≈ 0.12..0.48`, directly below `S(2.143, 0.775)`).
  3. A **dark ground-level doorway** at the east end of that landing (`x ≈ 2.75, z ≈ 0.05..0.60`, directly below `S(2.753, 0.775)`), mirroring the back-right `Corner doorway` on `COURT+y`.
- **Current model**: `COURT-y` has no openings east of `S(1.643, -0.005)` at courtyard/landing height and no stair/landing block there.

### A2. Missing Mullioned Arched Openings on `Lean-to block` `+X` Face (Small Inner Roof Court, `x ≈ -3.17`)
- **Photographic evidence**:
  - `PXL_20261227_163553859.jpg` (center of frame, looking down into the small roof court on the white wall facing `+X`, opposite `HALL-x` and perpendicular to `VW+y`).
- **What the photo shows**: **Two white arched / mullioned openings** (`y ≈ 2.4..3.4, z ≈ 1.7..2.2`) on the `+X` wall of `Lean-to block` facing into the small roof court.
- **Current model**: `box('Lean-to block', -3.75, -3.17, 2.02, 4.6, TERRACE - .1, 2.79)` is a solid unpierced white wall on `+X`.

### A3. Blocked See-Through Passages That Photos Show as Open Routes

| # | Opening | World Bottom `(x, y, z)` | Photo Evidence | Photo Reality vs. Model Probe |
|---|---|---|---|---|
| 1 | **`I-y[0]` right arch beside West Steps** (`AT`, `.41 × .71`) | `[-3.485, 2.033, 1.295]` | `163505294`, `163649378`, `163338295` (`FL` `[607, 456]`), `163514130` (bottom-left) | **See-through passage in photos**: yellow/pink/maroon flagstones of `Inner court paving` and the inner wall base are clearly visible right through `I-y[0]`. In `castle.blend`, `c.arch_trim` caps it with a solid `DARK` back at `0.15` depth (`DARK: 25/25`) and `Lean-to block` is solid behind it. |
| 2 | **`I-y[1]` left arch beside West Steps** (`AT`, `.31 × .69`) | `[-3.960, 2.033, 1.295]` | `163505294`, `163649378`, `163338295` (`FL` `[574, 464]`) | **Partial white obstruction in model (`WALL: 9/25, DARK: 16/25`)**: `West link` (`x = -4.53..-4.11`) / `Lean-to block end` Boolean leaves white `WALL` intruding into 9 of 25 probe rays; in `163505294` it opens obliquely past an interior white partition toward the inner court passage. |
| 3 | **`G+y[0]` large arch behind 9-hole Bridge** (`AT`, `.37 × .90`) | `[-2.281, 5.090, 1.289]` | `163548188`, `163537050`, `163320833` (`BL` `[722, 521]`), `163514130` | **See-through vaulted passage in photos + partial white obstruction in model (`WALL: 11/25, DARK: 14/25`)**: `163548188` and `163537050` clearly show painted paving stones running continuously through `G+y[0]` under `North wing` to the 3 ground arches on `G-y` (`163514130`). Model caps `G+y[0]` with `arch_trim` (`DARK`) and 11/25 rays hit white `WALL`. |
| 4 | **`Walk gate side` rear doorway by `TBR` ↔ `Corner doorway`** | `[3.20..3.41, 5.06..5.83, 0.72..1.72]` | `163611393` (center), `163721563`, `163636244` (`C3` `[878, 362]`) | **See-through stepped passage in photos**: `163611393` looks straight through the rectangular doorway beside `Tower TBR` down internal steps into the courtyard (showing courtyard shutters/parapet through the opening). *(Note: Codex logged at `13:04 UTC` that it is actively cutting this stepped passage now.)* |
| 5 | **`Gate wall` upper right arch hole** (`.21 × .20`) | `[0.032, 0.298, 1.425]` | `163642922` (center-top), `164640614`, `163454132` (`F` `[630, 456]`) | **See-through in photos (`163642922` shows painted `Terrace paving 1` through the hole), blocked in model (`WALL: 25/25, thru: 0/25`)**: `shifts['gate wall']` moved `Gate wall` by `(-0.018, -0.082, -0.016)` relative to `Outer walls`'s unshifted cutter at `(0.05, 0.50, 1.44)`, leaving white masonry blocking the through-view. |
| 6 | **`Outer parapet` corner arch `BL_A-BL_i`** (`.21 × .235`) | `[-2.680, 6.060, 1.335]` | `163537050`, `163548188`, `163320833` (`BL` `[667, 581]`) | **See-through in photos, blocked in model (`WALL: 25/25, thru: 0/25`)**: the other 4 `ARCH_HOLES` pass `25/25` rays cleanly, whereas `Scrolled wall` (`x = -2.70..-2.52, y = 5.13..6.06`) extends behind `BL_A-BL_i` and blocks rays through the corner parapet arch. |

### A4. Opening Frame / Component Type Mismatches (3 Locations)
1. **`Octagonal tower` side passages (`-x` at `[-1.651, 0.780, 1.365]` and `+x` at `[-0.691, 0.680, 1.405]`)**:
   - In `163649378.jpg`, `163505294.jpg`, `163743640.jpg`, and `163642922.jpg`, both side arches flanking the octagonal tower are **plain white-edged masonry recesses/passages without navy trim**. `build.py` currently places `NAVY` `c.arch_trim` on both.
2. **`HALL+y` upper walk portal (`[-0.858, 5.016, 1.818]`)**:
   - In `163548188.jpg` (left of `Tower TBL`), `163711907.jpg` (far right), and `163721563.jpg` (top right), the tunnel mouth at the north-west end of `WALK` is a **full-walk-width (`≈ 0.38`), plain white-jambed dark arched opening without a navy `arch_trim` frame**. `layout.py` currently models it as `(AT, -0.86, 1.80, 0.24, 0.58)` with a `NAVY` border.
3. **`Round tower` rectangular windows `#4 (74°)` and `#5 (165°)`**:
   - In `163537050.jpg`, `163548188.jpg`, and `163800749.jpg`, the rectangular window `#4` at `74°` (and `#5` at `165°` tucked under `Upper shed roof`, where `2/25` rays clip `ROOF`) is a **deeply cut dark rectangular opening into the cylinder wall** with navy reveal/trim, rather than a solid flush `c.panel_window` plaque.

### A5. Minor Obstruction & Door Sill-Gap Flags from 3D Raycast Probe
- **`G+y[2]` right `arch_shutter` (`[-1.631, 5.090, 1.842]`)**: `Tower TBL` (`y = 5.29..6.12, x = -1.72..-0.91`) stands `0.19` units in front of `G+y[2]` after `shifts['north wing']` (`dx = -0.106`), so `G+y[2]` is only visible obliquely from `BL` (`163537050.jpg` confirms the real sculpture also tucks this window tightly behind `TBL`).
- **Floating door sills (> 0.05 units above adjacent floor)** caused by per-group `shifts.json` vertical offsets:
  - `TBL+x` `panel_door`: bottom `z = 1.887` vs. `Walk gate side` `z = 1.798` (**`+0.089` gap**).
  - `TBL-x` lower `panel_door`: bottom `z = 1.357` vs. `Terrace paving 6` `z = 1.285` (**`+0.072` gap**).
  - `TBR-y` `panel_door`: bottom `z = 1.852` vs. `Walk paving` `z = 1.801` (**`+0.051` gap**).
- **`HALL+x[10]` right stage `arch_door` (`[-0.658, 4.506, 0.308]`)**: lower right corner slightly intersects `Quarter steps.001` (`4/25` `WALL`, `1/25` `CAP` hits on outer grid margin).
- **`Balcony base arch` (`[-0.377, 3.496, 0.168]`)**: after the `-0.112` vertical balcony shift, the small arch cutout under the balcony stairs sits `0.11` lower (still open at the top above `Stage paving` `z = 0.28`, with white `Stage` / `Balcony` behind).

---

## B. Complete Wall-by-Wall Verification Table (All 253 Model Openings)

Status legend: **MATCH** = count, type, position, and visibility match photographs; **ISSUE** = see Section A above.

| Wall / Group | Model Count & Breakdown | Primary Photo References (`1200×904` Survey Camera Pixels where applicable) | Audit Result |
|---|---|---|---|
| **Entrance: Outer portal** | `1` main through-arch + `2` round through-holes | `164640614` (`F2` main `[526, 695]`, L hole `[441, 710]`, R hole `[613, 708]`), `163642922`, `163454132` (`F` `[613, 596]`) | **MATCH** — main arch & both round piercings go cleanly through to `Threshold` and `Gate wall`. |
| **Entrance: Gate wall** | `1` dark inner gate arch + `1` upper rect niche + `1` upper arch hole | `164640614` (`F2` `[526, 682]`), `163642922`, `163454132` (`F` `[587, 439]`, `[630, 456]`) | **ISSUE (A3 #5)** — inner gate arch (`DARK: 25/25`, sill gap `-0.0005` on `Threshold`) & upper-left rect niche match; upper-right arch hole is see-through in `163642922` but blocked by unshifted `Outer walls` in model. |
| **Rear `+Y`: Gate of No Return** | `1` painted `NAVY` arch (`0.41 × 0.72`) with horizontal board seam | `163711907`, `163425388` (`B` `[668, 662]`), `163320833` (`BL` `[409, 563]`) | **MATCH** — flush black/navy arch + horizontal board-joint seam & red two-line inscription match closely. |
| **`TFR+x`** (Front-right tower `+X`) | `2` `shutter_window` + `1` `panel_door` | `163408316` (`R`), `163355556` (`FR`), `163628487`, `163731642` | **MATCH** — upper window, lower left window, and lower right double-panel door on terrace level match `163408316` & `163628487`. |
| **`TFR-y`** (Front-right tower `-Y`) | `2` `shutter_window` (upper & lower) | `164640614` (`F2`), `163454132` (`F`), `163628487` | **MATCH** — upper (`2.27`) and smaller lower (`1.50`) shutter windows behind front stair posts match `163628487`. |
| **`TFR-x`** (Front-right tower `-X`) | `1` `shutter_window` (upper) | `163628487`, `163731642`, `163454132` (`F`) | **MATCH** — single upper shutter window above `Outer arcade front` matches `163628487`. |
| **`TFR+y`** (Front-right tower `+Y`) | `1` `panel_door` (walk level `z = 1.82`) | `163408316` (`R`), `163601473` (`C2` `[179, 165]`) | **MATCH** — walk-level navy panel door opening onto `Walk right` matches `163601473`. |
| **`TBR+x`** (Back-right tower `+X`) | `1` `shutter_window` | `163408316` (`R`), `163721563` | **MATCH** — single upper shutter window matches `163408316` & `163721563`. |
| **`TBR+y`** (Back-right tower `+Y`) | `1` `shutter_window` | `163425388` (`B`), `163721563`, `163711907` | **MATCH** — single upper shutter window matches `163721563`. |
| **`TBR-x`** (Back-right tower `-X`) | `1` `shutter_window` | `163711907`, `163636244` (`C3`), `163454132` (`F`) | **MATCH** — single upper shutter window above `Outer arcade gate` matches `163711907`. |
| **`TBR-y`** (Back-right tower `-Y`) | `1` `panel_door` (walk level) | `163636244` (`C3`), `163721563`, `163355556` (`FR`) | **MATCH (minor `+0.051` sill gap, A5)** — walk-level navy door onto `Walk right` matches `163636244`. |
| **`TBL+y`** (Back-left tower `+Y`) | `1` `shutter_window` | `163548188`, `163537050`, `163425388` (`B`) | **MATCH** — single upper wide shutter window matches `163548188`. |
| **`TBL+x`** (Back-left tower `+X`) | `1` `panel_door` (walk level) | `163622155` (`C1`), `163721563`, `163425388` (`B`) | **MATCH (minor `+0.089` sill gap, A5)** — walk-level navy door at west end of `Outer arcade gate` matches `163622155`. |
| **`TBL-x`** (Back-left tower `-X`) | `1` `shutter_window` (upper) + `1` `panel_door` (terrace) | `163537050`, `163320833` (`BL`) | **MATCH (minor `+0.072` sill gap, A5)** — upper shutter and lower terrace door match `163537050`. |
| **`Octagonal tower`** | `6` `panel_window` (`3` front facets × `2` rows) + `2` side arch passages | `164640614` (`F2`), `163642922`, `163743640`, `163649378` | **ISSUE (A4 #1)** — all `6` recessed navy panel plaques on the 3 front facets match `164640614`; the `2` side passages should be untrimmed white arches rather than `NAVY` `arch_trim`. |
| **`W-y`** (Front wing `-Y`) | `6` `shutter_window` (`3×2` grid) | `164640614` (`F2`), `163642922`, `163743640` | **MATCH** — exact `3×2` navy louvred shutter grid matches `164640614`. |
| **`W+y`** (Front wing `+Y`) | `6` `shutter_window` (`3×2` grid) | `163601473` (`C2`), `163721563`, `163425388` (`B`) | **MATCH** — exact `3×2` shutter grid facing courtyard/walk matches `163601473`. |
| **`W+x`** (Front wing `+X` gable end) | `2` `panel_window` (`shutter` in `163622155`? Note below) + `1` `panel_door` | `163622155` (`C1`), `164517085`, `163408316` (`R`) | **NOTE** — `164517085` (top-left) clearly shows **louvred `shutter_window`s** (`2` upper shutters above `1` `panel_door`) on `W+x`, whereas `layout.py` line 61 uses `P_` (`panel_window`) for those two upper windows! Flagging for Codex: change `P_` -> `S` on `W+x`! |
| **`V-y`** (West wing front `-Y`) | `2` `shutter_window` flanking `1` tall `panel_door` | `163743640`, `163505294`, `163454132` (`F`) | **MATCH** — left shutter, central 6-panel double door, and right shutter below `Box balcony` match `163743640` & `163505294`. |
| **`VW+y`** (West wing `+Y` inner court) | `1` `shutter_window` | `163553859` (center-right) | **MATCH** — single central shutter window facing into the small roof court matches `163553859`. |
| **`HALL+x`** (Great hall courtyard `+X`) | `8` `shutter_window` (`4` upper + `4` lower), `1` upper `arch_trim` (balcony door), `3` `arch_door` | `163622155` (`C1`), `164517085`, `163408316` (`R`) | **MATCH** — `2+2` upper shutters flanking dark balcony arch (`AT`, `DARK: 25/25`), `2+2` lower shutters, elevated left `arch_door` above 4-tread beehive fan, and `2` stage-level `arch_door`s match `163622155` & `164517085`. |
| **`HALL-x`** (Great hall inner court `-X`) | `6` `shutter_window` (`3×2`) + `1` small ground `arch_trim` + `4` incised panel grooves | `163526673`, `163514130` | **MATCH** — `3×2` shutters, small ground arch (`DARK: 25/25`) under the northern pair (`163514130`), and `2×2` shallow rectangular incisions (`163526673`) all present and verified. |
| **`HALL+y`** (Great hall north walk end) | `1` `arch_trim` (`[-0.86, 5.02, 1.80]`) | `163548188`, `163711907`, `163721563` | **ISSUE (A4 #2)** — opening exists at walk end, but on the sculpture it is a wider (`≈ 0.38`) untrimmed white-jambed dark tunnel rather than a `0.24` `NAVY`-trimmed `arch_trim`. |
| **`G-y`** (North wing `-Y` inner court) | `2` upper `shutter_window` + `3` ground `arch_cutout`s | `163514130` (center), `163743640` | **ISSUE (A3 #3 connection)** — counts (`2` upper shutters + `3` ground arches at `z = TERRACE`) match `163514130` exactly; ground arches should connect through to `G+y[0]` so paving continues under `North wing`. |
| **`G+y`** (North wing `+Y` bridge side) | `1` large `arch_trim` + `2` narrow `arch_shutter` | `163548188`, `163537050`, `163320833` (`BL`) | **ISSUE (A3 #3 & A5)** — count (`1` large arch + `2` narrow arched windows to its left) matches `163537050`; large arch `G+y[0]` is see-through to paved inner court in photos (currently `WALL:11, DARK:14`). |
| **`I-y`** (West steps landing `-Y`) | `2` `arch_trim` (`-3.48` wide, `-3.955` narrow) | `163505294`, `163649378`, `163338295` (`FL`) | **ISSUE (A3 #1 & #2)** — count, widths, and navy arch rims match `163505294`; right arch is see-through to `Inner court paving` in photos, and left arch has `9/25` white `WALL` hits inside reveal. |
| **`COURT-y`** (Courtyard front wall `+Y`) | `6` upper `shutter_window` + `1` lower `shutter_window` + `2` `arch_trim` (skull door + large door) | `163601473` (`C2`), `163553859` (left), `164517085` | **ISSUE (A1)** — the `9` modelled openings all pass `25/25` probes (`DARK: 25/25` on both arches, `NAVY: 25/25` on all 7 shutters), **missing** the 4-step grey stair/landing, rectangular stepped wall niche (`x ≈ 2.22`), and corner doorway (`x ≈ 2.75`) shown in `163553859` & `164517085`. |
| **`COURT+y`** (Courtyard gate wall `-Y`) | `7` upper `shutter_window` + `1` lower `shutter_window` + `1` `arch_door` + `1` `arch_trim` + `Corner doorway` + `Corner landing` arch | `163636244` (`C3`), `163622155` (`C1`), `164517085` | **MATCH (with Codex `13:04` `Corner doorway` through-cut)** — `7` upper shutters, large left dark arch (`DARK: 25/25`), central navy `arch_door`, small right lower shutter, small arch under `Corner landing`, and back-right `Corner doorway` (`C3` `[878, 362]`) all match `163636244`. |
| **`COURT+x`** (Courtyard east wall `-X`) | `4` `shutter_window` (`2` upper + `2` lower flanking Keep) | `163622155` (`C1`), `164517085` (right), `163636244` (`C3`) | **MATCH** — north pair (`y = 4.40, 4.62`) visible in `163636244` & `164517085`; south pair (`y = 2.05, 2.25`) visible in `164517085` (bottom-right). All `4` pass `NAVY: 25/25`. |
| **`KEEP+y`** (Central keep `+Y`) | `3` upper `arch_shutter` + `2` lower `shutter_window` | `163601473` (`C2`) | **MATCH** — `3` arched upper shutters (`2` left grouped, `1` right) and `2` lower rectangular shutters match `163601473` (`C2`). |
| **`KEEP-y`** (Central keep `-Y`) | `3` upper `arch_shutter` + `1` lower `shutter_window` | `163636244` (`C3`) | **MATCH** — `2` left + `1` right upper `arch_shutter` and `1` right lower `shutter_window` (left lower bay blank) match `163636244` (`C3`) exactly! |
| **`KEEP-x`** (Central keep `-X` front) | `1` central `arch_door` + `4` narrow `shutter_window` (`2×2` between red strips) | `163601473` (`C2`), `163553859` (bottom-left) | **MATCH** — central navy arched double door with `2` upper and `2` lower narrow shutters between the vertical oxblood/white pilaster strips match `163601473` & `163553859`. |
| **`WARE-x`** (West warehouse `-X`) | `3` upper `arch_trim` (with `NAVY` sills) + `3` lower `arch_shutter` + `2` `arch_door` | `163659394`, `163437662` (`L`), `163800749` | **MATCH** — upper row of `3` dark hollow navy-trimmed arches (`DARK: 25/25`), alternating bottom row of `3` `arch_shutter`s and `2` taller `arch_door`s match `163659394` & `163800749` one-for-one. |
| **`Round tower`** | `4` `arch_trim` (`2` upper narrow, `2` lower wide) + `2` rectangular windows (`74°`, `165°`) | `163537050`, `163548188`, `163659394`, `163800749` | **ISSUE (A4 #3)** — all `4` `arch_trim` openings pass `DARK: 25/25` (North wing no longer blocks `#2` at `99°`!); the `2` rectangular windows at `74°` & `165°` are hollow dark square openings in `163537050` / `163800749` rather than solid flush `panel_window`s. |
| **`Outer arcade front`** | `9` pointed arches (`7` left + `2` right of stair) + `1` round stair arch + lower `Walk front` dark doorway | `164640614` (`F2`), `163454132` (`F`), `163628487` | **MATCH** — `7` pointed arches left of stair landing, `1` wider round-headed stair portal (`thru: 15/25`), `2` pointed arches right of stair landing, and dark doorway under the upper stair flight (`DARK: 25/25`) match `164640614` & `163628487`. |
| **`Outer arcade right`** | `12` pointed arches | `163408316` (`R`), `163628487`, `163731642` | **MATCH** — exact count of `12` pointed arches along `+X` walk between `TFR` and `TBR` matches `163408316`. |
| **`Outer arcade gate`** | `16` pointed arches + `1` lower rectangular walk passage by `TBR` | `163711907`, `163425388` (`B`), `163611393` | **MATCH (count) / ISSUE (A3 #4 passage depth, in progress by Codex)** — exact count of `16` pointed arches between `TBR` and `TBL` matches `163711907` & `163425388`. |
| **`Inner arcade`** | `36` pointed arches (`8` front `-Y`, `2` front-right cant, `10` right `+X`, `2` back-right cant, `14` gate `+Y`) | `163622155` (`C1`), `163601473` (`C2`), `163636244` (`C3`), `163711907` | **MATCH** — every segment count (`8 + 2 + 10 + 2 + 14 = 36`) verified directly against `163601473`, `163636244`, and `163408316`. |
| **`Bridge parapet`** | `1` central arch + `9` pointed loopholes (`3` left slope, `3` top, `3` right slope) | `163548188`, `163537050` | **MATCH** — `9` pointed piercings + central arch match `163548188` (`[660, 554]`) cleanly. |
| **`Outer walls`: `ARCH_HOLES` & `CRENELS` loopholes** | `5` corner arch holes + `30` square loopholes + `30` crenels | `163454132` (`F`), `163408316` (`R`), `163425388` (`B`), `163437662` (`L`), `163537050` | **ISSUE (A3 #6 on `BL_A-BL_i` only)** — `4/5` corner arch holes (`thru: 25/25`) and all `30` loopholes (`7` rear `+Y`, `3+3` BR bastion, `5` `+X` curtain, `3+3` FR bastion, `0` front curtain, `3+3` FL bastion) match photos; only `BL_A-BL_i` is blocked behind by `Scrolled wall`. |

---

## C. Summary Checklist for Codex Spatial Pass
1. **`W+x` upper two windows**: switch `P_` (`panel_window`) → `S` (`shutter_window`) in `layout.OPENINGS['W+x']` (`164517085` top-left shows louvred shutters).
2. **`COURT-y` east corner (`x ≈ 2.0..2.9`)**: add 4-step grey stair/landing, stepped rectangular wall niche (`x ≈ 2.22`), and corner doorway (`x ≈ 2.75`) (`163553859`, `164517085`).
3. **`Lean-to block` `+X` inner-court wall**: add the two white mullioned/arched openings facing into the small roof court (`163553859`).
4. **See-through cuts**:
   - `I-y[0]` (and clean `9/25` white intrusion in `I-y[1]`) into the paved small roof court (`163505294`, `163649378`).
   - `G+y[0]` under `North wing` connecting to the 3 ground arches on `G-y` (`163548188`, `163537050`, `163514130`).
   - `Gate wall` upper-right arch hole `(0.05, 0.38, 1.44)`: align `Outer walls` cutter with shifted `Gate wall` (`[0.032, y, 1.425]`) so `Terrace paving 1` is visible through it (`163642922`).
   - `BL_A-BL_i` corner parapet arch: trim `Scrolled wall` northern tip (`y > 5.95`) so the arch hole is clear (`163537050`).
5. **Untrimmed / hollow opening types**:
   - Remove `NAVY` `arch_trim` frames from the two `Octagonal tower` side passages (`163649378`, `163642922`) and widen/untrim `HALL+y` walk tunnel (`163548188`).
   - Cut dark rectangular recesses for `Round tower` windows `#4 (74°)` and `#5 (165°)` instead of flush `panel_window` plaques (`163537050`, `163800749`).
