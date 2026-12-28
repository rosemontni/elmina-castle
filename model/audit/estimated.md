# Elmina Castle-Elmina • count and uncertainty register

## Final assembly · 28 December 2026, 13:15 UTC

[Compare 11 cameras and open the 18 additional photographs](index.html). The tables below preserve the pre-correction inspection. The final model incorporates the outer and balcony stair flights, asymmetric fan steps, nine parapet openings, hall and north roof rib adjustments, hall shutters and arch, warehouse sills and revised shutter heights. The opposite courtyard arch now has a shallower dark back to clear the outer wall. All 49 [sampled rays](final/reveals.csv) through that frame hit dark material. The front bastions are white down to a sloping line, with a black band below it (F, FR, FL, F2). An earlier version of this file said they were black.

The [final mesh measurements](final/mesh.csv) cover 282 meshes and 236,688 evaluated triangles. Every edge has two consistently oriented incident faces. There are 54 zero-area triangles on the inner arcade, outer front arcade, outer walls and round tower. Individual meshes can intersect at joints. This study is intended for viewing. The [visibility table](final/visibility.csv) describes the current geometry. [Build timestamp](final/source.txt).

[Paving evidence](paving.md) supersedes the procedural paving notes below. The four [incised rectangles](final/panels.jpg) are now carved into the hall surface. Their depth and function are uncertain. The [corrected roof profile](final/roofpair.jpg) restores the rib ends in the courtyard view. [Space and opening checks](spaces.md) describe the through stair and estimated treads. Dark backs remain where the photographs show no exit, including the inner gate and under the balcony. Small carving and lettering details, paint wear, reflections and the positions of the barrier cords differ. The original pieces are hand-shaped. The reconstructed courses and roof ribs are more uniform. Photographs outside the 11 solved cameras provide visual evidence only.

## Earlier inspection and correction list

Baseline is the 07:07:50 UTC assembly on 28 December 2026. This is a read-only inspection of the castle, independent of the earlier 06:49 snapshot. The 29 source photographs are identified below by their nine-digit endings, as in PXL_20261227_163526673.jpg. All positions are approximate pixel centres in the **1200 × 904** survey image, origin upper left. Scale x by original width / 1200 and y by height / 904. A coordinate on a group identifies the area to inspect. Where counts vary along a slope, the group coordinate does not identify a particular excess rib.

The first count is photographic, the second is modeled. A plus sign between counts separates rows or flights. ≥ denotes a lower bound. A question mark marks a partial view or a tentative classification. A hidden detail has no defensible pixel coordinate. A repeated silhouette establishes neither depth nor exact paint thickness. Only 11 photographs have calibrated camera poses. The remaining 18 were checked visually without inferring metric depth from one image.

## Corrections with direct evidence

| Reference and pixels | Photograph and assembly | Evidence |
|---|---|---|
| 163601473 (621,402), also 163553859 near (277,502) | Skull and crossed bones visible in photo, completely covered by Walk front in the build. Six upper shutters at x 365,457,551,641,734,823 around y 343 and lower shutter (539,429) expose white wall through their slats. The correct number exists. | [Court views](counts/court.jpg) |
| 163636244 (886,352), (490,408) | Dark doorway under corner landing absent in render. White crescent inside the large arch. The corner doorway is behind Walk gate side. | [Court views](counts/court.jpg) |
| 163320833 (800,474), 163537050 (661,372) | The round tower's lower opening has a dark interior. North wing intersects the recess, blocking 32/49 normal probes. Check upper panel under the shed separately because the photo also shows overlap there. | [West side](counts/wings.jpg) |
| 163526673 (540,580), (660,584), (752,588), also 163514130 (720,438), (763,525) | Small court HALL-x shows 3+3 shutters, model 3+0. Four pale incised panels at (835,616) in 163526673 appear to be a door or surface carving. An arch is partly visible at (690,540) in 163514130. Neither detail is in the wall schedule. | [Hall](hall.jpg) |
| 163548188 (593,590), (607,571), (621,560), (635,540), (659,536), (678,535), (699,548), (712,558), (729,568) | Bridge shows 3 ascending, 3 level and 3 descending pointed openings. Model has 6 rectangular holes. Main arch 1 / 1. Last opening partly masked by the adjacent scroll. 163537050 (493,449) confirms the left run and top. | [Bridge](piercing-counts.jpg) |
| 163636244 (820,392), (828,529), 163601473 (300,385), (275,536) | Keep has three gaps on each long parapet vs four on each in model. Short exposed edge appears to have two gaps vs four at (670,457) in 163636244. Far edge is continuous in both. | [Keep](counts/keep.jpg) |
| 163622155 (535,500), (665,500), 164517085 (630,527), (763,541) | Balcony has 5+5 separate treads below the landing vs 6+6. Two supports, one arch and one central opening agree. Lower opening is too shallow in the rendered view. | [Second angle](extra-counts.jpg) |
| 163622155 (395,491), (768,482) | Left fan shows four distinct curved tread surfaces including the top vs six. Right fan shows six vs six. Lowest painted edge is uneven. Avoid imposing bilateral symmetry. | [Fan steps](post-counts.jpg) |
| 163628487 (510,532), 163731642 (303,585), 163355556 (754,564) | Lower timber stair has five separated boards on two rails, model has two broad slabs and no lower pair of rails. Upper flight has at least three visible boards, five modeled. Posts read as 3 at top, 4 at bend, 2 at foot, matching the model. | [Timber stair](stair-counts.jpg) |
| 163622155 (587,210) and 164517085 near (714,295) | About 21 individually distinguishable rounded ends on the courtyard-facing roof vs 23 modeled. Count excludes diagonal ridge and tiny tip pieces. End overlap limits certainty. | [Eave](stair-counts.jpg) |
| 163743640 (475,105), 163514130 (565,175) | Nine distinct rib ends on the court side of the north wing vs ten. One edge partly covered by tower. | [North wing](hall.jpg) |
| 163437662 (403,721), (480,724), (577,727), 163659394 (719,610) | Three upper warehouse arches have a dark lower sill in the photos. The modeled trim ends at two vertical feet. | [Warehouse](counts/keep.jpg) |
| 164640614 (239,700), (798,700), 163454132 (464,595), (735,597) | Black patches rise above the moat at both sides of the portal in the test render. The photograph shows white wall down to the recessed floor. | [Entrance](counts/arcades.jpg) |

## Perimeter, walls and openings

Count a crenel as the gap between two raised blocks. Small rectangular ports are counted separately from an arched cut in a return. Front is the inscription side. Right and left refer to the viewer facing that inscription. Counts below distinguish narrow blind panels from actual passages wherever the photographs permit.

| Wall | Photographs and location | Count and limitations |
|---|---|---|
| Front left bastion | 163454132 (195,460), 163338295 | 2 / 2 crenels, 3 / 3 ports. One arch on angled return. |
| Front curtain | 164640614 (797,389), 163454132 | 2 left + 5 right / 2+5 gaps. Gate wall has one rectangular slot and one arched slot. Two discs pierced through outer gate, one central outer arch and one inner arch. Two pilasters, two scrolls and three balls. |
| Front right bastion | 163454132 (1062,461), 163355556 | 2 / 2 gaps and 3 / 3 ports. |
| Right front, middle, rear | 163408316 (230,644), (610,589), (1003,668), 163731642, 163721563 | Gaps 2,4,2 / 2,4,2. Ports 3,5,3 / 3,5,3. One arched opening on each diagonal connection. |
| Rear right bastion | 163425388 (174,550), 163611393 | 2 / 2 gaps and 3 / 3 ports. Return has one arch. |
| Rear central curtain | 163425388 (632,557), 163711907 | 7 / 7 gaps, 7 / 7 ports and one dark gate. Painted seam across door visible in 163711907 near (891,814), faint or absent in model. |
| Rear left end and west | 163320833, 163537050, 163659394, 163437662 (993,653) | One arched return at scroll, one crossed rail. Front left outer flank has 2 gaps, 3 ports in both. Short west link, junction under the gallery and wall behind the roof are only partly seen. |
| Outer arcade | 164640614 (866,334), 163601473, 163408316 (597,517), 163425388 (529,482) | Front 7 pointed + 1 larger entrance + 2 pointed / same. Right 12 / 12. Rear 16 / 16. Holes are hand-cut and unequal in photographs. |
| Inner arcade | 163601473 (490,206), 163408316 (610,458), 163425388 (542,442), 163636244 | Front 8 / 8, right 10 / 10, rear 14 / 14. Angled connectors each have 2 modeled. Individual corner holes are partly hidden by the outer row. |
| Front right tower | 163628487, 163731642, 163355556, 163408316 | Front 2 shutters, east 2 shutters + door, west 1 shutter, walk side 1 door in schedule. Counts consistent where seen. Two crenels per face. Rear door depth uncertain. |
| Rear right tower | 163611393, 163721563 (590,335), 163408316 | Three walls with a shutter each, walk side one door, one lower passage beside tower. Two gaps per face. Hidden jambs and inner parapet thickness estimated. |
| Rear left tower | 163548188, 163320833, 163425388 | Rear 1 shutter, bridge side 1 shutter and door, walk side 1 door. Two gaps per face modeled. Opposite roof-facing side only partly visible. |
| Front wing | 164640614 (536,263), 163601473 (837,157), 163622155 | 3×2 shutters on each long face. Short end 2 high panels and 1 door. Degree of recess and louvre profile uncertain. |
| Octagonal and west wing | 164640614 (327,248), 163642922, 163649378 | 3 visible facets × 2 panels. One side arch on each side, depth unmeasured. West front has 2 shutters flanking 1 door. Projecting balcony has a recessed top. |
| Warehouse and lean-to | 163437662, 163659394, 163505294, 163649378 | Warehouse 3 upper arches and lower alternating 3 shutters + 2 doors. Two dark arches at west stair, one partially blocked. Five gallery posts along shed, one return post and one X on tower side. |
| Round tower | 163537050, 163548188, 163320833, 163659394 | Model has 2 tall upper arches, 2 larger lower arches and 2 square panels. These are seen across views. Hidden circumference lacks independent evidence. |
| Small roof court | 163514130, 163526673, 163553859, 163800749 | North-facing inner view shows 2 shutters above 3 arched bays on G-y. Opposite wall has 1 shutter. HALL-x discrepancies above. Gallery-side lower wall and backs of arches cannot be measured. |
| North wing outside | 163548188, 163537050, 163320833 | One arched passage with 2 small arched shutters. Left shutter sometimes occluded by square tower. |
| Main hall toward court | 163622155, 164517085 | 4+4 shutters, 3 small arched doors, 1 upper balcony doorway. A dark central area below the balcony is visible, but its internal depth is uncertain. One side arch beside right fan and one small arch in the stair base. |
| Court front side | 163601473 (618,341), 163553859 | 6 upper + 1 lower shutter, 2 openings, skull. The count exists in geometry, but the paint and shutters are obstructed as above. |
| Court rear side | 163636244 (591,340), 164517085 | 7 upper shutters, 1 lower shutter, 1 open arch, 1 closed arched door and 1 high corner opening. Last is obstructed. |
| Court right wall | 163601473, 163636244, 163526673 | 2 upper shutters partly seen beside keep. 2 lower modeled shutters behind keep have no sampled visibility. |
| Keep | 163601473, 163636244, 164517085, 163526673 | One long face 3 upper arched + 2 lower rectangular, opposite 3+1. Hall-facing end modeled with 4 shutters, 1 central door and 2 small steps. Strips and openings on this end are mostly obscured. Far end abuts wall. |
| Steps and posts | 163622155, 164517085, 163743640 (104,505), 163505294, 163800749 | Broad court flights 5 treads per side below platform. West stair has five clearly visible white risers plus lowest borderline edge vs six modeled step blocks. Gallery post count above. Twelve stanchions around clipped perimeter, checked separately in check_barrier.py. |

## Roof inventory

[Roof comparison](roof-counts.jpg) · [Measured mesh islands](roof-islands.json). Counts come from disconnected rounded batten solids in the evaluated mesh, excluding flat board, ridge and diagonal caps. Overlapping ribs are separate solids even when visually merged. Visible counts are deliberately lower bounds where an adjoining roof masks the eave.

| Surface | Image evidence | Model |
|---|---|---|
| Upper and lower warehouse shed | 163800749 (452,536) about 24 and (379,719) 20. Confirmed in 163437662, 163659394 | 18+6 on adjoining upper planes, 20 lower. Seam spacing very close at upper join. |
| Lean-to | 163800749 (551,340), 163514130 (380,342). At least 16 visible, end against round tower concealed | 19 |
| Great hall | 163622155 (587,210) about 21. Other slope partly exposed in 163526673 and 163800749. Hip tip hidden by ridge in some views | 23 court, 22 reverse, 7 hip |
| Front wing | 163553859 (390,211), 163743640 (839,289). About 16 visible on long side, opposite interrupted by octagon. Hip junction uncertain | 16+16 and 6 hip |
| West wing | 163743640 (383,295), 163553859 (766,213), 163338295. About 11 per long plane. Tip ribs and ridge overlap | 11+11 and 6 hip |
| North wing | 163743640 (475,105), 163514130 (565,175), 163548188. Nine distinguishable on court side, reverse partly hidden | 10+10 |

## What remains estimated

- **Ground and hidden construction.** No bottom photograph establishes the underside, joints, six foot blocks, internal skirt, wall core, enclosed plinth, back of low gate wall, terrain beneath paving or the bottoms of the fan steps. The museum floor only constrains contact height. Real-world scale is approximate.
- **Inaccessible spaces.** Interior room dimensions, exit paths of arched doors, what lies behind shutters, inside the round tower, behind the warehouse, below the upper roofs and inside the central keep cannot be recovered from these exterior views. The model uses dark backs and filled volumes. No corridor beyond an opening should be treated as documented.
- **Single-angle details.** The keep's narrow ends, under-balcony opening, bottom of the gate passage, high corner doorway, rear of the small roof court, under-gallery rail, lean-to supports, concealed eave ends and wall under the landing have limited parallax. Most crest details and the artist's signature rely on a single close-up for contour shape. Letter thickness is inferred.
- **Finish.** Individual stone position, outline, colour and brush marks, seams, dents, scuffs, tool marks, variation in rib roundness, paint gloss, plumb of posts, rope diameter, hanging folds and back faces of signs are approximations. The gallery is intentionally simplified. Adjacent artworks and visitors are outside the model scope.
- **Apparent conflicts.** The bridge looks like five openings from 163537050 because the scroll masks the right side. Use 163548188. The lower timber stair compresses to a short diagonal in the front view. Use 163628487 and 163731642. The two curved stair flights are not symmetric. Count the grey bands independently of white risers. Roof overlaps hide individual ribs when viewed from below.

## Reproducible supporting evidence

[Object visibility](visibility.csv) lists every evaluated castle mesh, including those with no or only one calibrated view. Each nonempty entry contains unblocked sampled triangle centres followed by their mean projected x,y. [Visibility script](visibility.py) uses world-space geometry and the survey distortion coefficient. Zero samples is a flag for manual inspection, not proof of absence. A surface can also be visible in two views without its depth being measurable. [Normal probes](reveals.csv) use a 7×7 local grid and record the first material hit. [Mesh report](counts/mesh.csv) corresponds to the build in [source.txt](counts/source.txt). Inspection images are low-sample renders with test lighting. They are intended for counting, not final colour judgement.

