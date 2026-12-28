# Facade Openings of Elmina Castle

This register records the exterior and court doors, windows, and arches of the present Elmina Castle and compares them with `elmina/plan.py` and `elmina/build.py` (state of 15:06 UTC).

All coordinates use the metre frame of `elmina/plan.py`:
- Origin `(0, 0, 0)` at the Great Hall's court face (`X = 0`) on the inner line of the entrance range (`Y = 0`), at the floor of the Great Court (`Z = 0`).
- `+X` runs from the Hall towards the sea (`X = 52.2` inner face of the sea range, `X = 58.8` sea face).
- `+Y` runs across the Great Court from the entrance range (`Y = 0`) to the rear range (`Y = 22.1`, outer face `Y = 28.7`).
- `+Z` runs upward (`YARD = -3.0`, `GROUND = -0.6`, `COURT = 0.0`, `BATTERY = 0.9`, `STAGE = 1.7`, `LEDGE = 4.4`, `REAR = 4.6`, `FIRST = 4.7`, `BASTION = 5.3`, `WEST = 7.6`, `WALK = 8.9`, `SECOND = 9.3`).

Each entry carries one evidence tag:
- `measured`: position or span taken from a scaled plan or section.
- `read`: count, form, and approximate position read by eye from a survey view or photograph without a direct scale bar on the wall plane.
- `imagined`: inferred where neither a scaled drawing nor a clear view settles the opening.

No survey image, archival scan, or photograph is copied into this repository. Follow the linked URLs directly.

## Source key

- **T** — J. F. Trenks, 1774 ground plan, Nationaal Archief VEL0779A: https://www.atlasofmutualheritage.nl/en/id/1227 (with detail sheets [1228](https://www.atlasofmutualheritage.nl/en/id/1228)–[1233](https://www.atlasofmutualheritage.nl/en/id/1233)).
- **U** — Perucchio, Tezcan, and Sun, laser-scanned floor plan (2017–2018 survey, Universities of Rochester and Ghana): https://pdfs.semanticscholar.org/bc02/48870ce91ef2fae5e106276628a6d28a2b46.pdf
- **Z-page** — Zamani Project survey page for Elmina Castle: https://www.zamaniproject.org/site-ghana-elmina-elmina-castle.html
- **Z-1 .. Z-8** — Zamani 2019 laser-scan views on Z-page:
  - Z-1 (south-east aerial): https://www.zamaniproject.org/assets/images/elmina-castle-2019-1-1405x813.jpg
  - Z-2 (east / sea aerial): https://www.zamaniproject.org/assets/images/elmina-castle-2019-2-1620x987.jpg
  - Z-3 (north-west / rear aerial): https://www.zamaniproject.org/assets/images/elmina-castle-2019-3-1853x959.jpg
  - Z-4 (west / yard and entrance aerial): https://www.zamaniproject.org/assets/images/elmina-castle-2019-4-1849x962.jpg
  - Z-5 (orthographic top view): https://www.zamaniproject.org/assets/images/elmina-castle-2019-5-1655x951.jpg
  - Z-6 (south-east low oblique): https://www.zamaniproject.org/assets/images/elmina-castle-2019-6-1742x991.jpg
  - Z-7 (west bastion and warehouse close oblique): https://www.zamaniproject.org/assets/images/elmina-castle-2019-7-1848x994.jpg
  - Z-8 (Great Court looking toward Hall): https://www.zamaniproject.org/assets/images/elmina-castle-2019-8-1840x963.jpg
- **Z-sec** — Zamani Section B2: https://www.zamaniproject.org/assets/images/section-b2-640x437.jpg
- **Z-photos** — Site photographs hosted on Z-page:
  - Z-p1 (court entrance range and Hall porch): https://www.zamaniproject.org/assets/images/elminacastle-600x399.jpg
  - Z-p2 (sea terrace, front-right tower, sea range, rear-right tower): https://www.zamaniproject.org/assets/images/elminacastle2-600x399.jpg
  - Z-p3 (free-standing court block, rear range, sea range): https://www.zamaniproject.org/assets/images/elminacastle3-600x399.jpg
  - Z-p4 (round tower and north river wall): https://www.zamaniproject.org/assets/images/elminacastle4-397x600.jpg
  - Z-p5 (west arcade and octagonal tower): https://www.zamaniproject.org/assets/images/elminacastle5-450x600.jpg
  - Z-p8 (entrance front from shore): https://www.zamaniproject.org/assets/images/elminacastle8-600x316566.jpg
  - Z-p9 (south rooms and entrance ditch): https://www.zamaniproject.org/assets/images/elminacastle9-600x450.jpg
  - Z-court (Great Court entrance range and court block): https://www.zamaniproject.org/assets/images/elminacastlemaincourt2-600x437.jpg
  - Z-ledge (entrance ledge looking toward octagonal tower): https://www.zamaniproject.org/assets/images/elminacastletrench-405x600.jpg
- **P** — Wikimedia Commons photographs listed in `elmina/SOURCES.md` (`Category:Elmina_Castle`).

---

## 1. Sea Side of the Sea Range (`EAST`, `+X` face at `X = 58.8`, `Y = 1.2..21.9`)

Span between `Tower front right` (`Y = 1.2`) and `Tower rear right` (`Y = 21.9`), rising from the sea bastion terrace (`Z = 5.3`) to the walk (`Z = 8.9`), topped by an arched parapet (`Z = 8.9..9.9`).

| Row / opening | Coordinates `(X, Y, Z_sill)` | Count & size `(W × H)` | Tag | Source | Comparison with `build.py` |
|---|---|---|---|---|---|
| South bay window | `X = 58.8, Y ≈ 2.2, Z ≈ 6.1` | `1` shuttered window, `0.95 × 1.35 m` | `read` | Z-p2, Z-2 | `build.py` has `4` windows (`Y = 2.5, 9.0, 15.5, 20.0`) and `1` door (`Y = 5.6`). The photograph Z-p2 shows **9 windows and 1 doorway** along this wall, with the doorway near mid-span (`Y ≈ 12.6`). |
| South-middle group | `X = 58.8, Y ≈ 4.8, 6.2, 7.6, Z ≈ 6.1` | `3` closely spaced louvered windows, `0.95 × 1.35 m` | `read` | Z-p2, Z-2 | Missing `2` of the `3` windows; `build.py` places its door at `Y = 5.6` where this 3-window group stands. |
| Centre-south window | `X = 58.8, Y ≈ 10.0, Z ≈ 6.1` | `1` louvered window, `0.95 × 1.35 m` | `read` | Z-p2, Z-2 | Near `Y = 9.0` in `build.py`. |
| Bastion terrace doorway | `X = 58.8, Y ≈ 12.6, Z = 5.3` | `1` rectangular doorway, `1.1 × 2.1 m`, low step threshold | `read` | Z-p2, Z-2 | Move door from `Y = 5.6` to `Y ≈ 12.6` (and matching `UPPER_DOORS` entry `(58.35, 5.6, ...)` if shifted). |
| North-half window row | `X = 58.8, Y ≈ 14.8, 16.6, 18.4, 20.2, Z ≈ 6.1` | `4` louvered windows, `0.95 × 1.35 m` | `read` | Z-p2, Z-2 | `build.py` has `2` windows (`Y = 15.5, 20.0`) across this half. |

---

## 2. The Three Square Corner Towers (`TOWERS`)

Tower footprints are `measured` on **U** and heights `measured` on **Z** (`plan.py` line 112).

### 2.1 `Tower front right` (`X = 52.6..59.1, Y = -5.9..1.2, Z = 5.3..14.2`)

| Face | Row / opening | Coordinates `(X, Y, Z_sill)` | Count & size `(W × H)` | Tag | Source | Comparison with `build.py` |
|---|---|---|---|---|---|---|
| Sea face (`+X`, `X = 59.1`) | Upper windows | `X = 59.1, Y ≈ -3.8, -1.0, Z ≈ 9.9` | `2` tall shuttered windows, `1.05 × 1.6 m` | `read` | Z-p2, Z-2 | Matches `build.py` (`Y = -3.75, -0.95, Z = 9.9`). |
| Sea face (`+X`, `X = 59.1`) | Bastion window & door | Window at `Y ≈ -2.6, Z ≈ 6.2` (`1.0 × 1.4 m`); doorway at `Y ≈ -0.7, Z = 5.3` (`1.1 × 2.15 m`, 2 steps) | `1` window + `1` doorway | `read` | Z-p2, Z-2 | `build.py` places `2` windows and `0` doors here; the `+Y` bay is a full-height bastion doorway. |
| South face (`-Y`, `Y = -5.9`) | Upper wall (`Z = 8.9..14.2`) | — | `0` openings (unbroken white wall below crown) | `read` | Z-p2, Z-6 | `build.py` line 313 places `2` upper windows at `Z = 9.9`; Z-p2 shows this upper face is blank. |
| South face (`-Y`, `Y = -5.9`) | Bastion door & windows | Doorway at `X ≈ 53.3, Z = 5.3` (`1.0 × 2.1 m`, beside timber stair); windows at `X ≈ 55.2, 57.2, Z ≈ 6.2` (`1.0 × 1.4 m`) | `1` doorway + `2` louvered windows | `read` | Z-p2, Z-6 | `build.py` currently has `0` lower openings on `Y = -5.9`. |
| West face (`-X`, `X = 52.6`) | Entrance-walk level | Doorway at `Y ≈ -4.2, Z = 8.9` (`1.1 × 2.2 m`, opposite top of timber stair); window at `Y ≈ -1.6, Z ≈ 9.9` (`1.0 × 1.5 m`) | `1` doorway + `1` window | `read` | Z-court, Z-2 | `build.py` has `0` openings on `X = 52.6` (only the `+Y` walk door at `X = 54.6, Y = 1.2`). |
| North face (`+Y`, `Y = 1.2`) | Sea-walk doorway | `X ≈ 54.6, Y = 1.2, Z = 8.9` | `1` doorway, `1.2 × 2.3 m` | `read` | Z-1, Z-2 | Matches `build.py` line 315. |

### 2.2 `Tower rear right` (`X = 52.6..59.1, Y = 21.9..28.9, Z = 5.3..13.8`)

| Face | Row / opening | Coordinates `(X, Y, Z_sill)` | Count & size `(W × H)` | Tag | Source | Comparison with `build.py` |
|---|---|---|---|---|---|---|
| Sea face (`+X`, `X = 59.1`) | Upper windows | `X = 59.1, Y ≈ 24.0, 26.8, Z ≈ 9.9` | `2` shuttered windows, `1.1 × 1.6 m` | `read` | Z-2, Z-p2 | Matches `build.py`. |
| Sea face (`+X`, `X = 59.1`) | Bastion level (`Z = 5.3..8.9`) | `X = 59.1, Y ≈ 24.0, 26.8, Z ≈ 6.1` | `2` grey-shuttered rectangular windows, `1.0 × 1.4 m` | `read` | Z-p2 | Matches the `2` lower windows in `build.py` line 312 (visible at the right edge of Z-p2; smoothed over in untextured Z-2). |
| North face (`+Y`, `Y = 28.9`) | Upper windows | `X ≈ 54.5, 57.0, Y = 28.9, Z ≈ 9.9` | `2` windows (`X ≈ 57.0` wider, `~1.35 × 1.6 m`; `X ≈ 54.5` `~0.95 × 1.5 m`) | `read` | Z-2, Z-3 | Matches count (`2`) in `build.py`. |
| North face (`+Y`, `Y = 28.9`) | Bastion corner doorway | `X ≈ 53.6, Y = 28.9, Z = 5.3` | `1` arched/rectangular doorway onto north bastion terrace, `1.1 × 2.1 m` | `read` | Z-2, Z-3 | Not present in `build.py`. |
| Walk faces (`Y = 21.9` & `X = 52.6`) | Walk doors | `X = 54.6, Y = 21.9, Z = 8.9` (`-Y` face) and `X = 52.6, Y ≈ 25.4, Z = 8.9` (`-X` face) | `1` sea-walk door + `1` rear-walk opening | `read` | Z-1, Z-2 | `-Y` door matches `build.py`; `-X` opening onto rear walk not cut. |

### 2.3 `Tower rear left` (`X = -6.2..0.0, Y = 22.1..28.7, Z = 8.9..14.0`)

| Face | Row / opening | Coordinates `(X, Y, Z_sill)` | Count & size `(W × H)` | Tag | Source | Comparison with `build.py` |
|---|---|---|---|---|---|---|
| East face (`+X`, `X = 0.0`) | Rear-walk doorway | `X = 0.0, Y = 25.4, Z = 8.9` | `1` doorway, `1.2 × 2.3 m` | `read` | Z-2 | Matches `build.py` line 317. |
| West face (`-X`, `X = -6.2`) | Upper window | `X = -6.2, Y = 25.4, Z = 9.9` | `1` window, `1.1 × 1.6 m` | `read` | Z-3 | Matches `build.py` line 318. |
| North face (`+Y`, `Y = 28.7`) | Low vents / windows | `X ≈ -4.6, -1.6, Y = 28.7, Z ≈ 9.4` | `2` small low openings (`~0.8 × 0.9 m`); upper wall blank | `read` | Z-3 | `build.py` places `2` tall upper windows at `Z = 9.9` (`1.1 × 1.6 m`). |

---

## 3. Great Court Fronts (`Y = 0`, `Y = 22.1`, `X = 52.2`, and `X = 0`)

### 3.1 Entrance-Side Range & Entrance Wing (`+Y` court face at `Y = 0`, `X = 0..52.2`)

Note on stairs: `build.py` includes two masonry court stairs on `Y = 0` (`X = 20.7` and `X = 31.8`) `measured` from the 1774 plan (**T**, keys 9 and 11) so the upper rooms can be walked. In the present building (**Z-5, Z-8, Z-p1, Z-court**), no exterior stairs stand against `Y = 0`; only the sloping masonry buttress stands against the wall near the junction of the 3-storey Entrance Wing and the 2-storey range.

| Zone & level | Coordinates `(X, Y, Z_sill)` | Count & size `(W × H)` | Tag | Source | Comparison with `build.py` |
|---|---|---|---|---|---|
| Entrance Wing, 2nd floor (`X = 0..20.6`) | `X ≈ 5.8, 9.2, 14.2, 17.4, Y = 0, Z ≈ 12.9` | `4` shuttered windows, `1.15 × 1.75 m` | `read` | Z-8, Z-p1, Z-court | `build.py` places `5` windows (`X = 3.0..17.4`); near `X = 3` the roof/porch corner has no full top window. |
| Entrance Wing, 1st-walk floor (`X = 0..20.6`) | `X ≈ 5.8, 9.2, 14.2, 17.4, Y = 0, Z ≈ 9.3` | `4` shuttered windows, `1.15 × 1.75 m` | `read` | Z-8, Z-p1, Z-court | `build.py` places `5` windows at `Z = 9.8`. |
| Entrance Wing, lower-upper row (`X = 0..20.6`) | `X ≈ 2.2, 5.8, 9.2, 14.2, 17.4, Y = 0, Z ≈ 5.6` | `5` shuttered windows, `1.05 × 1.55 m` (continuing the range's `Z = 5.6` sill line across the 3-storey wing) | `read` | Z-8, Z-p1, Z-court | Omitted on `X = 0..11.6` in `build.py` (`Entrance wing` only generates `Z = 9.8` and `12.9`, while `ranges()` starts at `X = 11.6`). |
| Entrance Wing, east gable (`X = 20.6, Y = -5.7..0`) | Door at `Y = -3.7, Z = 8.9` (`1.2 × 2.3 m`); windows at `Y = -4.6, -1.5, Z = 12.9` (`1.15 × 1.75 m`) | `1` walk door + `2` upper windows | `read` | Z-1, Z-8 | Matches `build.py` lines 200–202. |
| Low Range, upper floor (`X = 20.6..50.0`) | `12` regular bays from `X ≈ 21.8` to `X ≈ 48.4` (pitch `~2.42 m`), `Y = 0, Z ≈ 5.6` | `12` shuttered windows, `1.0 × 1.55 m` (wider double shutter above arched door at `X ≈ 31.6`) | `read` | Z-court, Z-p1 | Across the whole `X = 0..50` front at `Z = 5.6`, the building has `5 + 12 = 17` windows (`build.py` places `12` after stair skips). |
| Ground floor, west of buttress (`X = 0..14`) | Door at `X ≈ 1.6, Z = 0` (`1.1 × 2.2 m`); small windows at `X ≈ 4.5, 7.5, Z ≈ 2.0` (`0.75 × 0.85 m`); arched portals at `X ≈ 6.2` (`1.6 × 2.5 m`), `X ≈ 8.2` (`1.0 × 1.8 m`), and inner-gate exit `X = 9.4` (`measured` **T**, `2.0 × 2.9 m` in `plan.py`, narrower hooded arch today) | `4` doors/arches + `2` high windows | `measured` (9.4), `read` (rest) | T, Z-p1, Z-court, Z-8 | `build.py` models the 1774 inner-gate portal at `X = 9.4`; the extra present-day ground arches at `X ≈ 1.6, 6.2, 8.2` belong to later alterations. |
| Ground floor, east of buttress (`X = 18..52.2`) | Arched store doors at `X = 20.7` (`measured` **T**, bricked/altered today), `X = 31.8` (`measured` **T** & `read` Z-court, `1.6 × 2.6 m`), `X = 51.0` (`measured` **T**); low barred windows at `X ≈ 23.5, 27.5, 35.2, 41.5, Z ≈ 1.1` (`0.85 × 0.85 m`, `X ≈ 35.2` taller `0.8 × 1.3 m`) | `3` store doors (1774) + `4–5` low windows | `measured` (doors T), `read` (windows Z-court) | T, Z-court, Z-p1 | Closely matches `DOORS` (`20.7, 31.8, 51.0`) and the low `Z = 1.5` window series in `build.py` line 105. |

### 3.2 Rear Range (`REAR_R`, `-Y` court face at `Y = 22.1`, `X = 0..52.2`)

| Level / feature | Coordinates `(X, Y, Z_sill)` | Count & size `(W × H)` | Tag | Source | Comparison with `build.py` |
|---|---|---|---|---|---|
| Upper floor windows (`X = 0..50`) | Regular row from `X ≈ 2.5` to `X ≈ 48.0` (pitch `~2.85 m`, `15–16` bays where uninterrupted), `Y = 22.1, Z ≈ 5.6`, with small round ventilation holes (`r ≈ 0.18 m`) at `Z ≈ 5.1` between bays | `15–16` rectangular shuttered windows, `1.0 × 1.55 m` | `read` | Z-p3, Z-2, Z-5, P (`Central_Courtyard`) | `build.py` places `14` bays (`12` after 1774 stair skips at `X = 20.2, 32.6`) at `Z = 5.6`; bay rhythm matches closely, round vents omitted. |
| Ground floor doors (`X = 0..52.2`) | Vault / confinement doorways at `X = 3.0, 20.2, 32.6, 47.2, Y = 22.1, Z = 0` | `4` arched/rectangular doors, `1.1–1.3 × 2.1–2.2 m` (`X ≈ 27–33` arched in Z-p3) | `measured` (places T), `read` (arch head Z-p3) | T, Z-p3 | Matches `DOORS` in `plan.py` line 80. |
| Ground floor low vents | Low horizontal barred openings between vault doors (`X ≈ 8.5, 13.0, 18.0, 25.0, 38.5, 43.5`), `Y = 22.1, Z ≈ 1.2` | `6` barred windows, `0.85 × 0.65 m` | `read` | Z-p3, P | Matches the `6` low openings in `build.py` line 105 (`0.8 × 0.9 m` at `Z = 1.5`; slightly lower and wider in Z-p3). |
| Court stairs on `Y = 22.1` | 1774 stairs at `X = 20.2` and `X = 32.6` (**T**, keys 30, 32); present scan **Z-5** shows an exterior flight/ramp near the sea end (`X ≈ 42..49, Y = 20.6..22.1`) | `2` stairs (1774) / `1` east stair today | `measured` (T), `read` (Z-5) | T, Z-5 | `build.py` follows 1774 (**T**) for upper-floor access, as documented in `SOURCES.md`. |

### 3.3 Sea-End Range (`EAST`, `-X` court face at `X = 52.2`, `Y = 0..22.1`)

| Level / feature | Coordinates `(X, Y, Z_sill)` | Count & size `(W × H)` | Tag | Source | Comparison with `build.py` |
|---|---|---|---|---|---|
| Upper floor windows | `X = 52.2, Y ≈ 3.0, 5.0, Z ≈ 5.6` (entrance corner); remaining north bays partly obscured behind `KEEP` (`Y ≈ 17.6` in `build.py`) | `2` shuttered windows at entrance corner (`1.0 × 1.55 m`, visible in Z-court and right edge of Z-p3 above `Y = 2.6` door) + north bay window | `read` | Z-court, Z-p3 | Z-p3 looks past the `Y = 6.2` entrance side of `KEEP`, showing the two upper windows at `Y ≈ 3.0, 5.0` near the entrance corner. |
| Ground & low openings | Ground arched vault doors at `Y = 2.6` and `Y = 17.5` (`measured` **T**; `Y = 2.6` wide arch visible in Z-p3); small low square window at `Y ≈ 4.8, Z ≈ 1.4` (`0.85 × 0.9 m`) | `2` ground doors + `1` low square window near `Y ≈ 4.8` | `measured` (doors T), `read` (Z-p3) | T, Z-p3 | Doors match `plan.py` line 78; low square window at `Y ≈ 4.8` is visible between `KEEP` and the `Y = 2.6` arch in Z-p3. |

### 3.4 Great Hall Court Front (`+X` face at `X = 0`, `Y = 0..22.1`)

| Level / feature | Coordinates `(X, Y, Z_sill)` | Count & size `(W × H)` | Tag | Source | Comparison with `build.py` |
|---|---|---|---|---|---|
| Second floor windows & hoods | Flanking pairs at `Y = 3.4, 6.4` and `Y = 14.4, 17.4, Z = 9.8` (`1.35 × 1.6 m`) with pointed plaster hoods and `2` roundels (`Y = 4.9, 15.9`); central porch-balcony door/window at `Y = 10.4, Z = 9.6` (`1.35 × 2.2 m`) | `5` openings + `4` hoods + `2` roundels | `read` | Z-8, P (`Elmina_Castle_06.jpg`) | Already modelled in `build.py` lines 188–194. |
| First floor windows & Hall door | Central doorway behind arched porch at `X = -0.4, Y = 10.4, Z = 4.7` (`measured` **T**, `1.5 × 2.6 m`); flanking windows at `Y = 3.4, 6.4, 14.4, 17.4, Z = 5.8` (`1.45 × 1.05 m`) | `1` central door + `4` windows | `measured` (door T), `read` (windows Z-8, P) | T, Z-8, P | Matches `build.py` lines 141, 191; note in Z-8 the outer right bay (`Y ≈ 17.4`) at first-floor level shows a small niche/plaque rather than an open window. |
| Stage & stair-landing doors | Arched doorway through central stair landing at `X = 2.9, Y = 10.4, Z = 1.7` (`1.4 × 2.0 m`); arched corner doorway above south fan steps at `X = 0, Y ≈ 1.5, Z ≈ 2.2` (`1.1 × 2.2 m`) | `2` doors | `measured` (centre T), `read` (Z-8) | T, Z-8 | Central landing arch is in `build.py` line 244; the arched door at the top of the `Y ≈ 1.5` fan steps (`Z-8`) is not cut. |

---

## 4. Free-Standing Court Block (`KEEP`, former Portuguese Church, `X = 32.7..52.3, Y = 6.2..13.7`)

Footprint `X = 32.7..52.3, Y = 6.2..13.7` is `measured` on **T** and **O**; heights (`eave = 7.9, ridge = 9.6`) are `read` from **Z-8, Z-p3, Z-court**.

| Face | Row / opening | Coordinates `(X, Y, Z_sill)` | Count & size `(W × H)` | Tag | Source | Comparison with `build.py` |
|---|---|---|---|---|---|---|
| West gable front (`-X`, `X = 32.7`) | Upper windows between 4 red brick pilasters | `Y = 7.6` (`0.9 × 1.4 m`), `Y = 10.0` (paired window `1.35 × 1.4 m`), `Y = 12.4` (`0.9 × 1.4 m`), `Z ≈ 5.0` | `3` openings (centre paired) | `read` | Z-court, Z-p3 | Matches `build.py` lines 278–284. |
| West gable front (`-X`, `X = 32.7`) | Ground door & windows | Central rectangular doorway at `Y = 10.0, Z = 0` (`1.4 × 2.4 m`); flanking tall shuttered windows at `Y = 7.6, 12.4, Z ≈ 0.9` (`1.05 × 1.6 m`) | `1` door + `2` windows | `measured` (door T), `read` (Z-court, Z-p3) | T, Z-court, Z-p3 | Matches `build.py` count; ground windows start lower (`Z ≈ 0.9`) than `Z = 1.6`. |
| South-west long face (`-Y`, `Y = 6.2`) | Upper clerestory row | `9` openings along `X ≈ 34.8..51.2, Y = 6.2, Z ≈ 4.8`: `3` wider western arches, `2` medium arches, `1` arch, `1` tall narrow slot reaching lower, `1` small arch, and `1` small narrow opening near the east corner | `9` arched/slit openings (one small at east end) | `read` | Z-p3 | `build.py` (15:06 UTC) placed `5` arched windows (`X = 35.5..49.9`). Note also Z-p3 shows a straight flat parapet along the eaves rather than crenellated merlons. |
| South-west long face (`-Y`, `Y = 6.2`) | Ground row | Blank wall across western half (`X = 32.7..42.0`); `3` rectangular shuttered windows across eastern half (`X ≈ 43.2, 46.6, 50.0, Z ≈ 1.4`, `1.1 × 1.3 m`) | `3` ground windows (east half only) | `read` | Z-p3 | `build.py` places `5` ground windows evenly across the entire wall (`X = 35.5..49.9`). |
| North-east long face (`+Y`, `Y = 13.7`) | Exterior stair, upper door & windows | Masonry stair (`X ≈ 36.1..41.9`) rising to landing and upper doorway at `X ≈ 42.7, Y = 13.7, Z = 4.2` (`1.2 × 2.2 m`); flanking upper arched windows and lower store windows | `1` upper door + `~5–7` upper arches, `3–4` lower openings | `read` (stair & landing Z-1, Z-2, Z-5), `imagined` (exact obscured lower bays) | Z-1, Z-2, Z-5 | Stair, landing, upper door, and `4` upper arches + `5` lower windows are in `build.py` lines 272, 280–290. |
| East end (`+X`, `X = 52.3`) | Narrow gap facing `EAST` range | — | `0` openings (`0.1 m` from `EAST[0] = 52.2`) | `measured` | T, U | Matches `build.py`. |

---

## 5. Entrance Approach, Octagonal Tower, Entrance Wing Exterior, and Arcaded West Wing (`-Y` front)

| Building part | Row / opening | Coordinates `(X, Y, Z_sill)` | Count & size `(W × H)` | Tag | Source | Comparison with `build.py` |
|---|---|---|---|---|---|---|
| Dividing wall (`Y = -20.6`) | Outer gate portal | `X = 4.6, Y = -20.6, Z = -0.35` | `1` arched pedimented gate behind outer drawbridge, `~2.2 × 3.2 m` | `measured` (place T-F, U), `read` (pediment Z-4, Z-6, P) | T-F, U, Z-4, Z-6 | Modelled with sculptural portal in `build.py` lines 393–409 (`SOURCES.md` line 53). |
| Entrance curtain (`Y = -7.6`) & Gate panel | Inner gate portal & upper openings | Arched gate at `X = 6.9, Y = -7.6, Z = 0` (`measured` **T, U**, `2.0 × 2.9 m`); `1` small rectangular window above gate (`X ≈ 6.9, Z ≈ 5.6`, `0.9 × 1.3 m`) | `1` arched gate + `1` upper window | `measured` (gate T, U), `read` (Z-4, Z-6) | T, U, Z-4, Z-6 | Matches `Gate panel` in `build.py` lines 388–391. |
| Entrance range outer face (`Y = -5.7, X = 20.6..52.6`) | Entrance-ledge openings (`Z = 4.4`) | Wide round-headed archway at `X ≈ 42.0, Z = 4.4` (`1.8 × 2.8 m`), low square drain/vent at `X ≈ 45.5, Z = 4.5` (`0.5 × 0.6 m`), window at `X ≈ 48.0, Z ≈ 5.4`; `2–3` rectangular doors and `2` windows across `X ≈ 23..38` | `1` wide arch + `2–3` doors + `3` windows + `1` low vent | `read` | Z-ledge, Z-6, Z-1 | `build.py` line 112 simplifies this ledge front to `4` equal `panel_door` openings at `X = 24, 30, 36, 42`. |
| Entrance Wing outer face (`Y = -5.7, X = 4.9..20.6`) | Three exterior rows | Upper row (`Z ≈ 12.9`): `5` windows at `X = 6.6, 9.8, 13.0, 16.2, 19.0` (`1.15 × 1.75 m`); middle row (`Z ≈ 9.8`): `5` aligned windows; lower row above ledge (`Z ≈ 6.0`): `3` smaller windows (`X ≈ 12, 15, 18`) | `5 + 5 + 3` windows | `read` | Z-6, Z-p8, Z-1 | Matches `build.py` lines 195–197 and 203–204. |
| Octagonal tower (`OCTAGON`, `X = -4.2..4.9, Y = -10.6..-5.4`) | Facet windows | `3` outer facets (`-X`, `-X/-Y`, `0/-Y`, `+X/-Y`): `2` stacked rectangular windows on each of the `3` front facets at `Z ≈ 10.1` and `Z ≈ 13.4` (`1.15 × 1.6 m`), plus `1` lower arched opening at the west base (`X ≈ -4.2, Y ≈ -7.2, Z ≈ 7.6` visible in Z-p5) | `6` upper windows (`3 × 2`) + `1` base arch | `measured` (facets U), `read` (windows Z-4, Z-6, Z-p5, Z-p8) | U, Z-4, Z-6, Z-p5, Z-p8 | `6` facet windows match `build.py` lines 325–330; small base arch in Z-p5 is minor. |
| Arcaded west wing (`X = -25.4..-4.0, Y = -7.6..-5.7`) | Open loggia & inner doors | `7` round arches along `Y = -7.6` (`X = -23.8 + 3.0·i`, `Z = 9.3..12.9`, `2.3 × 3.6 m`), `1` end arch on `X = -25.4` (seen in Z-4, Z-7), wooden railings in bays, `6` inner arched doors/windows on `Y = -5.7` | `7` front arches + `1` west-end arch + `6` inner openings | `measured` (place & floor U), `read` (arches Z-4, Z-7, Z-p5) | U, Z-4, Z-7, Z-p5 | `7` front arches and `6` inner openings match `build.py` lines 224–230; west-end arch (`X = -25.4, Y ≈ -6.6`) visible in Z-7 is currently solid in `build.py` line 225. |

---

## 6. Small Inner Court (`ROOMS['55']`, `X = -19.6..-9.2, Y = 0.6..11.7`)

Plan outline is `measured` on **U** and **T** (`plan.py` line 61); elevations are `read` from Wikimedia Commons photographs (**P**, `SOURCES.md` line 47) and **Z-5**.

| Court side | Openings in `build.py` and photographs | Tag | Source | Status in `build.py` |
|---|---|---|---|---|
| Hall side (`-X` face at `X = -9.2`) | Ground doors (`Y = 1.6, 6.2, 10.8`), `5` blind relief arches (`Z = 3.75`), `2` first-floor windows (`Y = 3.9, 6.2, Z = 5.8`), `2` second-floor windows (`Y = 3.9, 6.2, Z = 9.9`) + `1` large window/door (`Y = 10.0, Z = 9.4`) | `measured` (ground doors T/U), `read` (upper & blind arches P) | T, U, P (`P1100191.jpg`) | Matches `build.py` lines 92, 205–208. |
| North / far side (`-Y` face at `Y = 11.7`) | Ground triple openings (`X = -11.3, -14.0, -16.3`); first-floor `3` arched windows (`X = -16.0, -13.7, -11.2, Z = 5.8`); second-floor `2` paired arched windows under pointed hoods (`X = -15.1 ± 0.5` and `-11.6 ± 0.5, Z = 9.8`) + `2` roundels | `measured` (plan U), `read` (windows, hoods, roundels P) | U, P (`Governor's_windows`, `P1100200.jpg`) | Matches `build.py` lines 209–216. |
| South side (`+Y` face at `Y = 0.6`) | Balcony on `3` tall arches (`X = -16.05, -13.0, -9.95, Z = 0..9.3`); `1` first-floor window (`X = -11.2, Z = 5.8`) and `2` second-floor windows (`X = -14.6, -11.6, Z = 9.8`) | `measured` (arch plan U), `read` (heights & windows P) | U, P (`Elmina_Castle_11.jpg`) | Matches `build.py` lines 155–159, 217–218. |
| West gallery (`+X` face at `X = -17.1`) | Three-storey triple-arch gallery (`3` bays × `3` levels at `Z = 0, 4.7, 9.3`), ground arcade `HALL_ARCADE` (`X = -19.9`) behind | `measured` (pillars T key 57, U), `read` (arches P) | T, U, P (`3587095787`) | Matches `build.py` lines 145–154. |

---

## 7. North Exterior, Round Tower, Rear Curtain, and Gate of No Return

| Building part | Row / opening | Coordinates `(X, Y, Z_sill)` | Count & size `(W × H)` | Tag | Source | Comparison with `build.py` |
|---|---|---|---|---|---|---|
| North Wing exterior (`+Y` face at `Y = 20.4, X = -25.4..-9.2`) | Central exterior double stair & door, flanking windows | Curved double-flight masonry stair rising from rear terrace (`Z = 4.6`) to a central arched doorway at `X ≈ -17.0, Y = 20.4, Z ≈ 7.2` (`1.2 × 2.3 m`), flanked by `1` window on the east (`X ≈ -13.2, Z ≈ 7.8`) and `1` window on the west (`X ≈ -21.0, Z ≈ 7.8`), plus low arches under the stair landing | `1` central arched door + `2` flanking windows (single main upper storey under hipped eave `Z = 13.4`) | `read` | Z-3 | `build.py` lines 219–221 places `3 × 2` plain grid windows at `Z = 5.6` and `10.0` and puts a straight stair at `X = -9.0`; Z-3 shows a symmetrical double stair to a central doorway at `X ≈ -17.0`. |
| Round tower (`ROUND`, centre `(-27.4, 17.4)`, `r = 2.6, Z = 7.4..18.1`) | Three stacked rings of openings | Upper ring below parapet (`Z ≈ 15.2`): `3–4` small square/arched watch windows (`0.75 × 0.95 m`); middle ring (`Z ≈ 12.2`): `3` rectangular windows (`0.9 × 1.3 m`); lower ring above battered base (`Z ≈ 8.8`): `2–3` round-headed openings (`1.0 × 1.7 m`, south-west one at `a ≈ 215°` opens toward west gallery roof) | `3` levels (`~3` openings per visible sector `90°..230°`) | `measured` (centre & radius U, top Z), `read` (3 window tiers Z-3, Z-4, Z-7, Z-p4) | U, Z-3, Z-4, Z-7, Z-p4 | `build.py` lines 336–338 cuts `2` tiers (`Z = 10.0` and `13.4`, `3` openings each); Z-3 and Z-p4 clearly show **3 stacked tiers** above the `Z = 7.4` cordon. |
| Rear outer wall (`Y = 31.8, X = -26.6..50.4`) | Gate of No Return & buttresses | Inner confinement exit door at `X = 38.0, Y = 27.7, Z = 0` (`measured` **T**); outer passage opening at `X = 38.0, Y = 31.8, Z = 0` (`imagined` line through outer curtain, `1.5 × 2.9 m` with sculptural trim); `2` massive sloping masonry buttresses on `Y = 31.8` (`X ≈ 10..15` and `X ≈ 23..36`, wider eastern buttress apron in Z-2 and Z-3) + small timber-ladder postern door in river wall at `X ≈ -35, Y = 31.9, Z ≈ 1.0` (`Z-3, Z-p4`) | `1` sea-gate passage + `2` buttresses + `1` river-wall postern | `measured` (inner door T), `read` (buttresses & river postern Z-2, Z-3, Z-p4), `imagined` (outer gate line) | T, Z-2, Z-3, Z-p4 | Gate and `2` buttresses are in `build.py` lines 359–375 (` eastern buttress in Z-3 is a wide battered revetment `~10 m` long); river-wall postern in Z-p4 is minor. |

---

## 8. West Covered Gallery, Warehouse, Service Yard, and South Bastion Rooms

| Building part | Face & level | Coordinates `(X, Y, Z_sill)` | Count & size `(W × H)` | Tag | Source | Comparison with `build.py` |
|---|---|---|---|---|---|---|
| West covered gallery (`X = -32.4..-25.4, Y = 0.4..13.4`) | West colonnade (`Z = 9.9..12.4`) & back wall (`X = -28.3`) | `6–7` timber/masonry posts supporting lean-to roof above `West stair` (`X = -30.4, Y = -5.6..0.4`); `3` doors in back wall (`Y = 3.0, 7.0, 11.0, Z = 9.9`) | `6` posts + `3` doors | `read` | Z-4, Z-7 | Matches `build.py` lines 570–583. |
| Warehouse (`X = -40.4..-32.4, Y = 1.4..18.4`) | West Yard face (`-X`, `X = -40.4`, `Y = 1.4..18.4`) | **3 levels** in Z-3, Z-4, Z-7: upper row under eave (`Z ≈ 2.2`): `3` arched windows (`Y ≈ 4.5, 9.9, 15.3`, `1.0 × 1.4 m`); middle row (`Z ≈ -0.4`): `3` openings — `1` window (`Y ≈ 4.5`), `1` wide central arched loading window/door (`Y ≈ 9.9`, `1.8 × 2.0 m`), `1` window (`Y ≈ 15.3`); ground row (`Z = -3.0`): central doorway (`Y ≈ 12.5`, `1.3 × 2.2 m`) + `2` flanking arched openings (`Y ≈ 5.5, 9.5`, bricked/recessed) | `3` upper + `3` middle (centre wide arch) + `1–3` ground | `measured` (footprint T-C, U), `read` (elevations Z-3, Z-4, Z-7) | T-C, U, Z-3, Z-4, Z-7 | `build.py` lines 552, 562–564 places `4` columns × `2` rows of uniform arched shutters + `2` ground doors (`Y = 5.4, 13.8`); the scan views Z-4 and Z-7 show a **3-column × 3-tier** facade with a wide central middle arch. |
| Warehouse (`X = -40.4..-32.4`) | South (`-Y`, `Y = 1.4`) & North (`+Y`, `Y = 18.4`) gables | South gable (`Y = 1.4`): `1` upper arched window (`X ≈ -36.4, Z ≈ 2.2`, `Z-7`); North gable (`Y = 18.4`): `1` upper arched window (`X ≈ -36.4, Z ≈ 2.2`) + exterior flight of steps along north wall (`Z-3`) | `1` window per gable + north exterior steps | `read` | Z-3, Z-7 | Gables in `build.py` are currently unpierced. |
| Yard house (`YARD_HOUSE`, `X ≈ -60.4..-44.3, Y ≈ 15.2..27.6`) | Yard-facing walls (`Z = -3.0`) | Wide arched opening on south-west canted end (`X ≈ -57, Y ≈ 16`, `~2.0 × 2.1 m`) + `2` rectangular doorways and `1` small arched window along south-east wall (`Z-4, Z-7`) | `1` arch + `2` doors + `1` window | `measured` (plan T-C), `read` (openings Z-4, Z-7) | T-C, Z-4, Z-7 | `build.py` line 536 places `3` panel doors along the south-east face (`a = 2.0, 6.2, 10.4`), very close in rhythm. |
| Yard range (`SHED`, river & west sides) | East & north yard faces (`Z = -3.0`) | `7` store doors (`YARD_DOORS` from **T-C**) + `6` shuttered windows (`X = -62.3, Z = -1.9`); note **Z-3** and **Z-4** show the present-day range as open roofed bays / buttressed casemates, with `2` exterior windows visible on the south-west outer wall (`Y ≈ -19, X ≈ -60, -55` in Z-4) | `7` doors + `6` yard windows (`measured` / `read` 1774) | `measured` (1774 doors T-C), `read` (present outer windows Z-4) | T-C, Z-3, Z-4 | Matches 1774 reconstruction in `build.py` lines 514–523 (`SOURCES.md` line 29). |
| South Bastion rooms (`X = 47.6..53.6, Y = -30.4..-15.2`) | East yard face (`+X`, `X = 53.6`) & North ditch face (`+Y`, `Y = -15.2`) | East face (`X = 53.6`): `3` doorways (`Y = -27.6, -22.8, -18.0, Z = 0.22`); North face (`Y = -15.2`, facing inner ditch in **Z-p9**): `1` doorway (`X ≈ 51.0, Z = 0.22`, `1.1 × 2.1 m`) + `1` square window above-left (`X ≈ 50.6, Z ≈ 2.2`, `0.9 × 0.9 m`) | `3` east doors + `1` north door + `1` north window | `read` | Z-1, Z-6, Z-p9 | East doors are in `build.py` line 416; north door and square window seen in Z-p9 are not cut. |

---

## Summary of Highest-Value Coordinate Updates for `elmina/build.py`

1. **Sea side of the sea range (`X = 58.8, Y = 1.2..21.9`, Z-p2 & Z-2):** Replace the `4` windows and `Y = 5.6` door with `9` windows (`Y ≈ 2.2, 4.8, 6.2, 7.6, 10.0, 14.8, 16.6, 18.4, 20.2` at `Z = 6.1`, `0.95 × 1.35 m`) and `1` bastion doorway at `Y ≈ 12.6, Z = 5.3` (`1.1 × 2.1 m`).
2. **`Tower front right` (`X = 52.6..59.1, Y = -5.9..1.2`, Z-p2, Z-6, Z-court):**
   - Remove the `2` upper windows on the south face (`Y = -5.9, Z = 9.9`); add `1` bastion doorway (`X = 53.3, Z = 5.3`) and `2` bastion windows (`X = 55.2, 57.2, Z = 6.2`) on `Y = -5.9`.
   - On the sea face (`X = 59.1`), replace the `+Y` lower window (`Y = -0.95, Z = 6.3`) with a bastion doorway (`Y = -0.7, Z = 5.3, 1.1 × 2.15 m`) and keep `1` lower window at `Y = -2.6, Z = 6.2`.
   - On the west walk face (`X = 52.6`), add `1` walk doorway (`Y = -4.2, Z = 8.9`) and `1` window (`Y = -1.6, Z = 9.9`).
3. **`Tower rear right` (`X = 52.6..59.1, Y = 21.9..28.9`, Z-p2, Z-2 & Z-3):** Keep the `2` lower bastion windows on the sea face (`X = 59.1, Z = 6.1`, confirmed in Z-p2); add `1` bastion doorway on the north face (`X = 53.6, Y = 28.9, Z = 5.3`).
4. **Court front of Entrance Wing & `FRONT` range (`Y = 0, X = 0..50`, Z-court & Z-p1):** Add the third (`Z = 5.6`) window row across the Entrance Wing (`X ≈ 2.2, 5.8, 9.2, 14.2, 17.4`), trim the top two Entrance Wing rows (`Z = 9.8, 12.9`) from `5` bays to `4` (`X ≈ 5.8, 9.2, 14.2, 17.4`), and tighten the `Z = 5.6` range bay spacing on `X = 20.6..50` to `12` bays (`~2.42 m` pitch, skipping where 1774 court stairs stand).
5. **Sea-range court front (`X = 52.2, Y = 0..22.1`, Z-court & Z-p3):** Place the two entrance-corner upper windows at `Y ≈ 3.0, 5.0, Z = 5.6` above the `Y = 2.6` door (with `1` small low window at `Y ≈ 4.8, Z ≈ 1.4`).
6. **Free-standing Court Block (`KEEP`, `Y = 6.2`, Z-p3):** Increase south-west upper clerestory openings from `5` to `9` (including the tall narrow slot and small easternmost opening) and restrict south-west ground windows to the eastern half (`3` windows at `X ≈ 43.2, 46.6, 50.0`).
7. **Round tower & Warehouse (`Z-3, Z-4, Z-7, Z-p4`):** Add the third (topmost, `Z ≈ 15.2`) watch-window ring on `ROUND`, and update the Warehouse yard face (`X = -40.4`) from `4 × 2` to `3` columns × `3` tiers with a wide central middle arch (`Y = 9.9, Z = -0.4`).
