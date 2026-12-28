# Brief for Codex: detail components

Goal (from the user): "Examine the photos under the photos folder, then model the castle to create the best visual effects. Collaborate with Codex on this project."

The subject is Paa Joe's painted wood sculpture *Elmina Castle* (see the wall label in `PXL_20261227_164525345.jpg`, in the project root). It is a memorial to enslaved people. Model it faithfully and add nothing playful.

Tool: Blender 5.3, run headless:
`& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b --factory-startup --python-exit-code 1 -P <script.py>`

## Split

| File | Owner |
|---|---|
| `model/materials.py`, `model/layout.py`, `model/build.py`, `model/render.py` | Claude |
| `model/components.py`, `model/test_components.py` | **Codex** |

Do not edit the other agent's files. Ask in COORDINATION.md. Never modify anything in `photos/`.

## Conventions

- Z up. The front (inscription, photo `..._163454132`) faces -Y; +X is to the right when you look at the front. The Gate of No Return is on the +Y side.
- The whole castle is about 10 units long in X. A typical shutter window is about 0.28 wide and 0.25 high, a door 0.27 x 0.5.
- Every component is built in local space: it stands on the wall plane y=0, sticks out toward -Y, origin at bottom centre of the opening. I place it with `obj.matrix_world`.
- Each function returns ONE joined mesh object, linked to the scene collection, with transforms applied, clean outward normals, and small bevels (about 0.006) on wood edges so that they catch highlights.
- Colours only through `from materials import mat`. Names are in `materials.py`.
- Keep meshes light: under about 1,500 triangles for a window, 15,000 for the portal.
- Slight handmade irregularity, driven by a `seed` argument.

## Functions wanted in `components.py`

1. `shutter_window(w, h, seed=0)`: navy frame, two leaves with about 5 chunky louvres each, centre post (photos 163628487, 163721563).
2. `panel_window(w, h, seed=0)`: plain framed recessed panel, on the octagonal tower (163642922).
3. `arch_shutter(w, h, seed=0)`: louvred window with an arched top (163622155, 163548188).
4. `panel_door(w, h, seed=0)`: navy six/four panel double door (163628487, 163731642). `arch_door(w, h, seed=0)`: arched, two leaves (163659394 bottom row).
5. `arch_trim(w, h, t=0.045, depth=0.05, seed=0)`: navy raised band around an arched opening with an inner reveal 0.15 deep to +Y and a DARK back (163537050).
6. `gate_portal()`: the free-standing outer gate: arch, two round holes that go right through, scrolled shoulders, segmental pediment (163642922, 164640614). About 2.0 wide, 1.35 high, 0.3 deep.
7. `gate_relief()`: the ornament above the inner gate: shelf, two pilasters, crown, side scrolls, three balls (same photos). About 1.15 wide, 1.0 high.
8. `timber_stair()`: the two-flight wooden stair with tall pointed posts by the front right tower (163628487, 163731642).
9. `balcony_stair()`: courtyard balcony on two posts with mirrored stairs left and right and a small arch below (163622155, 164517085). About 1.0 wide, 0.9 high, 0.6 deep.
10. `beehive_steps(r=0.24, h=0.33)`: stepped quarter/half cone (163622155).
11. `arched_bridge(w=0.75, h=0.42, t=0.08)`: small sloped parapet with loopholes and arch (163537050).
12. `paving(polygon, z, seed=0, size=0.23)`: polygon is a list of (x, y) in world space. Returns a mesh: GROUT ground plus irregular, non overlapping flat stones 0.004 thick in yellow, pink and maroon (about 45/30/25), each with 2 to 3 lengthwise tapered brush streaks. Stones are elongated wobbly blobs 0.12 to 0.3 long, random rotation, grout gaps about 0.03 to 0.06, clipped to the polygon (163628487, 163601473). This one matters most to the look; match its density and shapes closely.
13. `lettering(kind)`: kind in `title`, `dates`, `gate`, `signature`, `skull`. Flat meshes 0.002 thick that look like the hand brushed originals: title "ELMINA CASTLE-ELMINA" in red, dates "1482 PORTUGAL  1637 NETHERLANDS  1872 BRITAIN" in black, "THE GATE OF / NO RETURN" in red, "BY / PAA JOE" in black, skull and crossbones in black with white fill. Best route: rectify the full size photo (164640614, 163711907, 163355556 for the signature, 163601473 for the skull), threshold it, trace the contours to polygons and save them as JSON in `model/lettering/`, so the build does not depend on the photos. Clean the noise. Widths: title 1.75, dates 1.8, gate 0.62, signature 0.42, skull 0.36. Origin at the centre.

`test_components.py` should build everything on one contact sheet and render it to `model/previews/components.png` (Cycles, 1600 px). Look at that render next to the photos and fix what looks wrong before you hand over.

When you finish, append a handoff entry to COORDINATION.md: what changed, checks run, open questions.
