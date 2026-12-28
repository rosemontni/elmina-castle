# Elmina Castle–Elmina · Spaces and thresholds

The sculpture is the subject. The [Zamani Project survey of Elmina Castle](https://www.zamaniproject.org/site-ghana-elmina-elmina-castle.html) documents the actual site in 2006. Its top view, Section B2 and GIS layout supply separate context. They show a longer compound, a service yard and ditch crossings. They cannot establish the route behind every carved opening. No survey image is included.

## What the evidence supports

**Seen** means the photograph shows a line of sight across a connection. **Implied** identifies endpoints suggested by stairs, doors or contiguous paving. **Unknown** records an unresolved relationship, including openings with no visible exit. These are observations about a sculpture, not public access or circulation directions. Coordinates are approximate reference regions on the 1200 × 904 survey grid. Heights use the model datum at the bastion paint line. A blank height means the interior floor is not visible. Camera coordinates in [spaces.json](spaces.json) use Y up.

The [rear tower comparison](final/both.jpg) shows light through the return and the dark stair on the opposite face. An eight-step reconstruction links the upper terrace to the high opening above the court. The count is estimated. No stair was added down to the lower courtyard. The two flights beside the stage end together below the higher hall balcony. The route between these levels remains unknown.

## Mesh checks

[Eleven runs plus the tower flight](floor_samples.csv) sample the evaluated surfaces at 81 points per run. The front timber flights have open risers, so readings between boards drop to the terrace. The fan stair reaches one edge of its raised door, away from the centreline. The other fan meets the corner landing. The upper hall sill is within 0.001 model units of the balcony. The rear hall threshold meets the walk within 0.01 units.

[Door probes](sills.csv) sample a point outside each frame. A large difference can indicate a high opening, a sloping or partial landing, or an exterior drop. The tower side arch on the east, upper warehouse arches, painted rear gate and warehouse doors have no confirmed platform outside. Several tower doors retain small lips above the paving. [Passage rays](passages.csv) test clearances in both directions through the rear stair, along the three walks, between the gallery and stair, and up to dark backs at the gate and under the balcony. These lines do not establish clearances across the whole opening. [Run checks in Blender](spatial_checks.py).


## Levels

| Space | Floor Z |
|---|---:|
| Front approach |  |
| Entrance threshold | -0.255 |
| Inner gate | -0.24 |
| Lower courtyard | -0.33 |
| Raised stage | 0.335 |
| Great hall |  |
| Hall balcony | 1.287 |
| Corner landing | 0.849 |
| Small roof court | 1.3 |
| Keep |  |
| Arcaded walk | 1.8 |
| Front left bastion | 1.28 |
| West front ledge | 1.28 |
| East front ledge | 1.28 |
| Front right bastion | 1.28 |
| East perimeter strip | 1.28 |
| Rear right bastion | 1.28 |
| Rear terrace | 1.28 |
| Round tower |  |
| Octagonal tower |  |
| Front right tower |  |
| Rear right tower |  |
| Rear left tower |  |
| Front wing |  |
| West wing |  |
| North wing |  |
| Lean-to block |  |
| West gallery | 1.733 |
| Warehouse |  |
| Gate of No Return |  |
| Curved tower enclosure | 0.9 |
| Beneath the walk |  |
| Front stair turn | 1.49 |
| Front fan landing | 0.705 |
| Hall stair landing | 0.71 |

## Connections

| From | Toward | Feature | Evidence | Photo · x,y | Observation |
|---|---|---|---|---|---|
| Front approach | Entrance threshold | Outer portal | seen | 164640614 · 527,747 | The arch frames the threshold. |
| Entrance threshold | Inner gate | Entrance crossing | seen | 164640614 · 527,710 | A short passage is visible up to the inner arch. |
| Inner gate | Beneath the walk | Inner arch | unknown | 164640614 · 525,711 | Dark beyond the threshold. No view into the court. |
| Lower courtyard | Beneath the walk | Memorial arch | unknown | 163601473 · 620,453 | Small opening below the skull. |
| Lower courtyard | Beneath the walk | Front court arch | unknown | 163601473 · 718,419 | Recess beside the memorial. |
| Lower courtyard | Beneath the walk | Rear court arch | unknown | 163636244 · 477,421 | A dark recess beside the closed door. |
| Lower courtyard | Beneath the walk | Rear court door | implied | 163636244 · 558,436 | Closed leaf. |
| Beneath the walk | Gate of No Return | Gate of No Return | unknown | 163425388 · 669,640 | Painted on the outside. No through connection established. |
| Lower courtyard | Keep | Keep door | implied | 163601473 · 499,633 | Closed leaf between the vertical strips. |
| Lower courtyard | Raised stage | Front flight | implied | 163622155 · 440,578 | Five exposed treads and a final rise. |
| Lower courtyard | Raised stage | Rear flight | implied | 163622155 · 762,575 | Five exposed treads and a final rise. |
| Raised stage | Great hall | Front stage door | implied | 163622155 · 498,477 | Closed leaf. |
| Raised stage | Great hall | Rear stage door | implied | 163622155 · 731,472 | Closed leaf partly behind the fan. |
| Raised stage | Front fan landing | Four fan steps | implied | 163622155 · 398,498 | Climb to the high front door. |
| Front fan landing | Great hall | Raised doorway | implied | 163622155 · 407,438 | Closed leaf. |
| Raised stage | Corner landing | Six fan steps | implied | 163636244 · 321,447 | Top meets a short raised landing. |
| Corner landing | Beneath the walk | Landing arch | unknown | 163636244 · 360,407 | Shadow below landing. No visible exit. |
| Raised stage | Great hall | Low arch under stair | unknown | 163622155 · 611,518 | Shallow opening. Back of the recess unseen. |
| Raised stage | Hall stair landing | Left balcony stair | implied | 163622155 · 554,500 | Ends at the intermediate landing below the balcony. |
| Raised stage | Hall stair landing | Right balcony stair | implied | 163622155 · 661,500 | Same intermediate landing. No exterior steps to upper deck. |
| Hall balcony | Great hall | High balcony arch | unknown | 163622155 · 616,347 | Threshold visible. Interior not established. |
| Small roof court | Great hall | Hall side arch | unknown | 163514130 · 690,540 | Partly obscured. |
| Arcaded walk | Great hall | Rear hall arch | unknown | 163425388 · 764,410 | Dark recess beside the end tower. |
| Small roof court | North wing | Left arch | unknown | 163514130 · 483,563 | One of three dark recesses. |
| Small roof court | North wing | Center arch | unknown | 163514130 · 567,550 | No view to the far side. |
| Small roof court | North wing | Right arch | unknown | 163514130 · 646,533 | No view to the far side. |
| Small roof court | Great hall | Incised panels beside west wing | unknown | 163526673 · 835,616 | Surface detail beside the west wing. No confirmed door. |
| Front left bastion | Lean-to block | Wide arch | unknown | 163338295 · 440,412 | Painted stones continue inside. No visible exit. |
| Front left bastion | Lean-to block | Narrow arch | unknown | 163338295 · 388,419 | Beside gallery stair. Far end unknown. |
| Front left bastion | West gallery | Six west steps | implied | 163338295 · 370,477 | Pale stair leading to covered gallery. |
| West gallery | Curved tower enclosure | Gallery return | unknown | 163320833 · 983,510 | A crossed rail separates the return from the low curved court. |
| Curved tower enclosure | Round tower | Tower arch | unknown | 163320833 · 795,468 | High recess above the curved wall. No visible steps. |
| Curved tower enclosure | Round tower | West tower arch | unknown | 163320833 · 875,486 | High opening. No visible steps. |
| Warehouse | Front approach | North warehouse door | implied | 163437662 · 440,797 | Closed against the skirt. No exterior platform visible. |
| Warehouse | Front approach | South warehouse door | implied | 163437662 · 576,799 | Closed against the skirt. No exterior platform visible. |
| Front left bastion | West front ledge | Terrace turn | implied | 163338295 · 551,468 | Narrow ledge behind front crenels. |
| West front ledge | West wing | West wing door | implied | 163338295 · 603,447 | Closed between two shutters. |
| West front ledge | Octagonal tower | West tower arch | unknown | 163338295 · 679,424 | No sightline across the tower. |
| East front ledge | Octagonal tower | East tower arch | unknown | 163454132 · 556,403 | Offset from opposite opening. |
| East front ledge | Front right bastion | Ledge beside stair | unknown | 163454132 · 871,409 | Partially occluded by the front parapet. |
| Front right bastion | Front stair turn | Lower timber flight | implied | 163408316 · 221,513 | Five boards to the turning platform. |
| Front stair turn | Arcaded walk | Upper timber flight | implied | 163355556 · 695,493 | Five boards to the arcade threshold. |
| East front ledge | Beneath the walk | Door beneath upper stair | unknown | 164640614 · 1040,400 | Shadowed recess below the top landing. |
| Arcaded walk | Front wing | Front wing door | implied | 163622155 · 254,407 | At the end of the walk. |
| Front right bastion | Front right tower | Outer tower door | implied | 163408316 · 342,542 | Closed on the terrace side. |
| Arcaded walk | Front right tower | Inner tower door | implied | 163408316 · 382,446 | Closed on the walk side. |
| Front right bastion | East perimeter strip | Front perimeter gap | implied | 163355556 · 937,456 | Narrow paved strip outside the walk. |
| East perimeter strip | Rear right bastion | Rear perimeter gap | implied | 163355556 · 1030,348 | Beyond the long side wall. |
| Arcaded walk | Rear right tower | Rear tower door | implied | 163622155 · 986,257 | Faces the elevated walk. |
| Rear right bastion | Rear terrace | Rear corner turn | unknown | 163425388 · 314,510 | The continuity behind the tower is unclear. |
| Arcaded walk | Rear left tower | Rear left tower door | implied | 163622155 · 907,278 | Faces the elevated walk. |
| Rear terrace | Rear left tower | Lower tower door | implied | 163320833 · 607,500 | Faces the rear terrace. |
| Rear terrace | North wing | Arch behind bridge | unknown | 163320833 · 688,449 | A raised paved sill is visible behind the nine-hole parapet. No tread count is established. |
| Rear terrace | Curved tower enclosure | Scrolled arch | unknown | 163320833 · 650,472 | A curved rail separates levels. No confirmed step. |
| Lower courtyard | Rear right bastion | Rear tower stair | seen | 163611393 · 645,478 | Opposite face in 163636244 at (878,357). The number of hidden treads is estimated. |
| Hall stair landing | Great hall | Under-balcony opening | unknown | 163622155 · 611,478 | Shadow at the rear of the shared landing. |
| Hall stair landing | Hall balcony | Change of level | unknown | 163622155 · 610,433 | No visible flight between the two levels. |
| Lower courtyard | Beneath the walk | Four steps and niche behind keep | implied | 163553859 · 112,549 | A short flight rises to a doorway. The interior beyond it is concealed. |

## Building comparison

| Feature | Survey observation |
|---|---|
| Outer portal | Two ditch crossings lead to the entrance. The sculpture compresses the approach. [Source](https://www.zamaniproject.org/assets/images/elmina-castle-2019-5-1655x951.jpg) |
| Entrance crossing | Two ditch crossings lead to the entrance. The sculpture compresses the approach. [Source](https://www.zamaniproject.org/assets/images/elmina-castle-2019-5-1655x951.jpg) |
| Inner arch | Section B2 shows the entrance approach crossing the ditch to a vaulted opening. The cut does not establish a path to each recess. [Source](https://www.zamaniproject.org/assets/images/section-b2-640x437.jpg) |
| Memorial arch | Vaults occur along the entrance side of the court. Individual openings cannot be matched to a specific room here. [Source](https://www.zamaniproject.org/assets/images/section-b2-640x437.jpg) |
| Front court arch | Vaults occur along the entrance side of the court. Individual openings cannot be matched to a specific room here. [Source](https://www.zamaniproject.org/assets/images/section-b2-640x437.jpg) |
| Rear court arch | The opposite wall contains an arched space below the upper walk. The section alone cannot connect this particular doorway to it. [Source](https://www.zamaniproject.org/assets/images/section-b2-640x437.jpg) |
| Gate of No Return | The opposite wall contains an arched space below the upper walk. The section alone cannot connect this particular doorway to it. [Source](https://www.zamaniproject.org/assets/images/section-b2-640x437.jpg) |
| Keep door | A separate rectangular building occupies the longer Great Court. Its door is not resolved here. [Source](https://www.zamaniproject.org/assets/images/elmina-castle-2019-5-1655x951.jpg) |
| Front flight | Paired stairs, a porch and curved corner stairs flank the raised platform. [Source](https://www.zamaniproject.org/assets/images/elmina-castle-2019-8-1840x963.jpg) |
| Rear flight | Paired stairs, a porch and curved corner stairs flank the raised platform. [Source](https://www.zamaniproject.org/assets/images/elmina-castle-2019-8-1840x963.jpg) |
| Four fan steps | Paired stairs, a porch and curved corner stairs flank the raised platform. [Source](https://www.zamaniproject.org/assets/images/elmina-castle-2019-8-1840x963.jpg) |
| Six fan steps | Paired stairs, a porch and curved corner stairs flank the raised platform. [Source](https://www.zamaniproject.org/assets/images/elmina-castle-2019-8-1840x963.jpg) |
| Landing arch | The court elevation has several distinct levels. The view does not resolve the stair behind this opening. [Source](https://www.zamaniproject.org/assets/images/section-b2-640x437.jpg) |
| Low arch under stair | The court elevation has several distinct levels. The view does not resolve the stair behind this opening. [Source](https://www.zamaniproject.org/assets/images/section-b2-640x437.jpg) |
| Left balcony stair | Paired stairs, a porch and curved corner stairs flank the raised platform. [Source](https://www.zamaniproject.org/assets/images/elmina-castle-2019-8-1840x963.jpg) |
| Right balcony stair | Paired stairs, a porch and curved corner stairs flank the raised platform. [Source](https://www.zamaniproject.org/assets/images/elmina-castle-2019-8-1840x963.jpg) |
| High balcony arch | Paired stairs, a porch and curved corner stairs flank the raised platform. [Source](https://www.zamaniproject.org/assets/images/elmina-castle-2019-8-1840x963.jpg) |
| Hall side arch | The Inner Court is distinct from the Great Court. The site diagram does not identify individual doors or incisions. [Source](https://www.zamaniproject.org/assets/images/elminagis-layout-1-ns-medium-1086x768.png) |
| Rear hall arch | The top view places a round projection beside the rear court buildings. The floor beneath this junction is concealed. [Source](https://www.zamaniproject.org/assets/images/topview-640x437.jpg) |
| Left arch | The Inner Court is distinct from the Great Court. The site diagram does not identify individual doors or incisions. [Source](https://www.zamaniproject.org/assets/images/elminagis-layout-1-ns-medium-1086x768.png) |
| Center arch | The Inner Court is distinct from the Great Court. The site diagram does not identify individual doors or incisions. [Source](https://www.zamaniproject.org/assets/images/elminagis-layout-1-ns-medium-1086x768.png) |
| Right arch | The Inner Court is distinct from the Great Court. The site diagram does not identify individual doors or incisions. [Source](https://www.zamaniproject.org/assets/images/elminagis-layout-1-ns-medium-1086x768.png) |
| Incised panels beside west wing | The Inner Court is distinct from the Great Court. The site diagram does not identify individual doors or incisions. [Source](https://www.zamaniproject.org/assets/images/elminagis-layout-1-ns-medium-1086x768.png) |
| Wide arch | The real complex extends into a separate yard beyond this block. The small openings cannot be matched individually. [Source](https://www.zamaniproject.org/assets/images/topview-640x437.jpg) |
| Narrow arch | The real complex extends into a separate yard beyond this block. The small openings cannot be matched individually. [Source](https://www.zamaniproject.org/assets/images/topview-640x437.jpg) |
| Six west steps | A stair at the west bastion rises to the gallery level. [Source](https://www.zamaniproject.org/assets/images/elmina-castle-2019-7-1848x994.jpg) |
| Gallery return | The real complex extends into a separate yard beyond this block. The small openings cannot be matched individually. [Source](https://www.zamaniproject.org/assets/images/topview-640x437.jpg) |
| Tower arch | The real complex extends into a separate yard beyond this block. The small openings cannot be matched individually. [Source](https://www.zamaniproject.org/assets/images/topview-640x437.jpg) |
| West tower arch | The real complex extends into a separate yard beyond this block. The small openings cannot be matched individually. [Source](https://www.zamaniproject.org/assets/images/topview-640x437.jpg) |
| West wing door | An open arcade occupies this part of the building. The sculpture shows shutters and a door. [Source](https://www.zamaniproject.org/assets/images/elmina-castle-2019-4-1849x962.jpg) |
| West tower arch | The bridge approaches the long wall off centre. The roof outlines do not show whether the side arches communicate. [Source](https://www.zamaniproject.org/assets/images/topview-640x437.jpg) |
| East tower arch | The bridge approaches the long wall off centre. The roof outlines do not show whether the side arches communicate. [Source](https://www.zamaniproject.org/assets/images/topview-640x437.jpg) |
| Ledge beside stair | The bridge approaches the long wall off centre. The roof outlines do not show whether the side arches communicate. [Source](https://www.zamaniproject.org/assets/images/topview-640x437.jpg) |
| Lower timber flight | A stair links the projecting bastion with the raised perimeter walk. [Source](https://www.zamaniproject.org/assets/images/elmina-castle-2019-6-1742x991.jpg) |
| Upper timber flight | A stair links the projecting bastion with the raised perimeter walk. [Source](https://www.zamaniproject.org/assets/images/elmina-castle-2019-6-1742x991.jpg) |
| Door beneath upper stair | Vaults occur along the entrance side of the court. Individual openings cannot be matched to a specific room here. [Source](https://www.zamaniproject.org/assets/images/section-b2-640x437.jpg) |
| Rear corner turn | The far corner projects beyond the court perimeter. The stair inside the wall is not resolved in plan. [Source](https://www.zamaniproject.org/assets/images/topview-640x437.jpg) |
| Arch behind bridge | An arched stair leads to a raised entrance. The photographs do not resolve separate treads behind the sculpture’s parapet. [Source](https://www.zamaniproject.org/assets/images/elmina-castle-2019-3-1853x959.jpg) |
| Scrolled arch | The top view places a round projection beside the rear court buildings. The floor beneath this junction is concealed. [Source](https://www.zamaniproject.org/assets/images/topview-640x437.jpg) |
| Rear tower stair | The far corner projects beyond the court perimeter. The stair inside the wall is not resolved in plan. [Source](https://www.zamaniproject.org/assets/images/topview-640x437.jpg) |
| Under-balcony opening | The court elevation has several distinct levels. The view does not resolve the stair behind this opening. [Source](https://www.zamaniproject.org/assets/images/section-b2-640x437.jpg) |
| Change of level | The court elevation has several distinct levels. The view does not resolve the stair behind this opening. [Source](https://www.zamaniproject.org/assets/images/section-b2-640x437.jpg) |
