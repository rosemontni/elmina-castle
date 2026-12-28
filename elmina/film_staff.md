# Company personnel in the Elmina film

**Suggested caption.** The guards and clerks are imagined figures based on the work of the Dutch West India Company at Elmina. The surviving plan locates rooms. It cannot tell us who stood at a doorway on a particular day.

## Evidence and choices

- J. F. Trenks, [ground plan of Elmina, 1774](https://www.atlasofmutualheritage.nl/en/id/1227), Nationaal Archief VEL0779A. The project’s reading of the key places soldiers’ quarters and the chief bookkeeper’s lodging above a place of confinement. The camera approaches the entrance beneath stair 32. The exact lower boundaries remain uncertain.
- Yves Delepeleire, [Nederlands Elmina, part 3](https://www.ethesis.net/wic/wic_deel_3.htm), on Company personnel and their duties in 1715. The discussion of staffing describes individual soldiers covering posts during a shortage. The account of the bookkeeping staff describes checking accounts and entering them in the ledger. This is evidence for duties several decades earlier. It gives no 1774 station plan.
- Rijksmuseum, [BK-BR-331, 1775–1785](https://www.rijksmuseum.nl/en/collection/object/Full-Dress-Suit-habit-a-la-francaise--9c586fb5db03418f0ac02dc8ae8f740e). A reference for the period cut of European civilian coats, sleeves and knee breeches only. The museum garment is formal wear. Local dress, military issue, colours, hats and arms in this scene are conjectural.

The five figures are an illustrative group of Company personnel. Three guard the route from the outer walk through the Great Court to the stair. A clerk holds a book while another employee faces him. Counts, appearance, equipment, movements and the meeting are staging decisions. No named individual or particular arrival is portrayed. The group is not a census of the castle’s workforce. The camera route is a reconstruction. Avoid attributing it to a particular captive.

## Blender handoff

With the film’s existing module search path, import film_staff. After lowering the bridges and opening the gates, run once before the frame loop.

    staff = film_staff.add_staff()

After setting the shot time t in seconds, run on each frame.

    film_staff.pose_staff(staff, t)

The collection is independent of the simulated occupants. No figures enter either holding room. The layer uses the scene scale of one Blender unit per seven metres. Footing comes from a vertical ray at each figure’s centre. Use an empty output directory when testing a new cut because the film renderer skips existing frames.

The local proof, rendered before the final shoe adjustment, in renders/staff/approach.mp4 is a silent montage of four short samples from the existing approach, at 12 fps. It omits the interior and uses draft lighting samples. Its camera depends on the version of elmina/film.py present when rendered. Check placement again after route or terrain changes.
