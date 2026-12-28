# Elmina Castle-Elmina • photographic and mesh review

Checked the 2026-12-28 06:49:54 UTC assembly, preserved as [checked.blend](checked.blend). [Compare the views](index.html) or open the [overview](overview.jpg). This review applies to that snapshot. The gallery and lighting are added at render time. The images use five Cycles samples with denoising for inspection. Fine lettering and gloss need a higher-sample close-up for precise colour comparisons.

## Priorities for the next pass

1. **Front paint line.** The largest local difference is the black rectangular area on each side of the gate. In the original the dark paint follows the recessed moat floor, with white masonry continuing lower. Inspect the base assignment on the sloping front and the top of the plinth before changing light levels.
2. **Surface finish.** The sculpture has uneven grey caps, brush ridges, slightly crooked battens and chipped edges. The model reads as smoother, brighter and more regular. The floor in these checks is brighter and more orange than the gallery. Compare with final lighting before changing pigment.
3. **Paving.** The new shapes and curved pigment strokes are visible. More grey shows between dabs in the courtyard and the walkway beside the right tower. The original has broader, more varied strokes. Placement is procedural, so individual stones do not correspond.
4. **Architectural detail.** Check the underside of the corner landing, thickness of the bridge carving, balcony tunnel, tower rim and rear gate seam against the close-ups below. The source does not show every concealed surface.

## Eleven matched views

Photo IDs are the last nine digits of the filenames. The left side of each comparison sheet is the photograph. Survey camera position, orientation and focal length were used. The camera model in the render does not reproduce radial lens distortion. Small edge shifts are not reliable evidence of a geometry error.

| View | What agrees | Remaining differences or uncertainty |
|---|---|---|
| F · 163454132 | Overall span, four main corner masses, tower, doorway, title, dates and signature | Rectangular dark patches above moat, narrower apparent shadow under the base, more even crenels |
| F2 · 164640614 | Two through-holes, central key, shelf, paired scrolls, crown and three ornaments | The hand-cut arch lip and scallops are softer and less symmetrical in the photo. Threshold and paint line differ |
| FR · 163355556 | Front stair position, paired tower shutters, inscription and projecting gate | Stair posts and tread spacing need a closer angle to verify. Signature differs slightly in tilt |
| R · 163408316 | Tower positions, two arcades, parapet slots, central balcony | Smooth parapet faces, fewer visible painted stones along the central strip, different gloss on shutters |
| B · 163425388 | The full two-line gate text is visible above the opening. Rear wall, round tower and roof placement agree broadly | The thin horizontal line across the original door is indistinct in the model. Base and bridge shadows differ |
| BL · 163320833 | Curved wall, tower junction and crossed railing read continuously | Bridge relief looks thicker and the eaves cast a stronger shadow. Tower rim is more circular |
| L · 163437662 | Five lower openings, three upper openings, two roof tiers and projecting wall | Upper arches lack the distinct lower lip seen in the photo. Roof ribs appear more evenly spaced and reflective |
| FL · 163338295 | Two dark arches by the west landing, steps and projecting upper room | Model has brighter walls, less dense paving and a straighter parapet cap |
| C1 · 163622155 | Paired stair runs, two fan steps, balcony arch, doors and central keep | Grey gaps, regular cap heights and less-visible inner passage depth. Outer walk appears narrower in places |
| C2 · 163601473 | Both dark doorways beside the skull are visible. Six wall shutters and keep outline correspond | Skull appears slightly small, keep top flatter, and upper corner ledge more angular |
| C3 · 163636244 | Dark back corner opening is present in the updated build. Seven upper shutters, landing, steps and keep visible | Original landing has a more rounded underside. The dark transverse joint in the painted court is less distinct |

[Front, rear and skull](F-B-C2.jpg) · [West, right and portal](L-R-F2.jpg) · [Courtyard and tower](C1-C3-BL.jpg) · [Front corners](FL-FR.jpg)

## Eighteen additional references

These are visual cross-checks from different perspectives. [First nine](refs0.jpg) · [Second nine](refs1.jpg)

| Photo | Detail checked against the matched views |
|---|---|
| 163306313 | Rear skirt jog and chamfered barrier corners. Original skirt has less uniform paint edges |
| 163505294 | Left arch pair and stair. Both interiors are now dark, with less floor visible through the model |
| 163514130 | Small inner court and roof joins. Lower openings are partly hidden from the solved cameras |
| 163526673 | Rear roof overlap and recessed court. Ridge joints are more regular in the model |
| 163537050 | Round tower base, carved wall, crossed railing and bridge. Curved wall now reaches the gallery |
| 163548188 | Bridge arch and pierced parapet. Small holes tested separately in Blender. Side scroll curvature remains approximate |
| 163553859 | Hip ridges, batten intersections and tower rim. Original top edge has more variation |
| 163611393 | Recessed tower passage. Position and dark opening agree broadly, interior depth uncertain |
| 163628487 | Five open lower treads and tall pointed posts visible in reference. Exact spacing remains unverified |
| 163642922 | Gate crown, sloped shoulders and sill. Look at crest depth and black moat paint |
| 163649378 | West landing, roof overhang and painted terrace. More grey between stones in model |
| 163659394 | Warehouse arch count and railing. Lower panels are more regular in model |
| 163711907 | Gate text and door seam. Both lines present. Brush edges and seam need a closer render |
| 163721563 | Tower corner and twin arcades. Carved edge wear and uneven crenels simplified |
| 163731642 | Stair alignment and post spacing. Oblique view confirms turn at landing, lower supports partly obscured |
| 163743640 | Octagonal cap and intersection with red roof. Photograph shows irregular grey lip |
| 163800749 | Two lean-to roofs and battens. Gloss and rounded ends differ from render |
| 164517085 | Balcony deck, twin supports and fan stairs. General placement agrees, interior shadows differ |

## Geometry checks

[Per-mesh counts](mesh.csv) cover 243 evaluated castle meshes and 364,882 triangles. No boundary edges, other non-manifold edges or inconsistently oriented adjacent face pairs were found. This does not rule out intersections between separate pieces or certify a printable solid.

Ten zero-area triangles remain across the inner arcade (2), outer front arcade (4), outer walls (3) and round tower (1). Eleven polygon faces measured under 1e-10 square model units. These are separate tests and the counts should not be added. No zero-area triangles remain on the paving, arch reveals, bridge or portal. The barrier study previously checked all 12 post positions and a median height of 1.276 units from 16 observations.

The source photos remain in the project photos folder. Keep that folder alongside model for the interactive viewer. To repeat the geometry checks run Blender in background mode with the snapshot and render_checks.py. The script overwrites mesh.csv and the eleven PNGs. test_edges.py exercises both bridge dimensions, two arch sizes, the portal and the concave stage footprint.

