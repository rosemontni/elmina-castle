# Inside Elmina Castle: A Simulation of the Rooms Where Captives Were Held

A simulation of how many captives the rooms of Elmina Castle in Ghana could have held, two digital models of the castle, and the paper.

1. **The sculpture** (`model/`): a study of *Elmina Castle—Elmina* (2004–2005, 2014) by **Paa Joe (Joseph Tetteh-Ashong)**, a memorial to the enslaved people who were held in the castle and forced through it. It was modelled from visitor photographs.
2. **The real castle** (`elmina/`): the building in metres, with colours taken from the sculpture.
3. **The simulation** (`simulation/`): the program that places people in the two rooms named on the plan of 1774, and its results. The site reads the same results.
4. **The paper** (`paper/`): the full text and its supplement, their PDFs, the script that puts the paper on the page (`node paper/build.js`) and the files that make the PDFs with LaTeX (`paper/latex/`). It is also on Zenodo: <https://doi.org/10.5281/zenodo.25777907>.

The site is at <https://rosemontni.github.io/elmina-castle/>, one page with both models, the paper and its sources. It has not been peer reviewed.

Open `index.html` for the site or `Castle.html` for the offline 3D viewer of the sculpture.

## Sources for the model of the castle

Every size is in `elmina/plan.py`; `elmina/SOURCES.md` lists the source of each part.

- **Measured:** the outline, the main levels (to about half a metre) and the ground-floor rooms, which follow a plan of 1774.
- **Read from images:** most windows and doors, the arcades and balcony of the small court, and the vaulted ceilings.
- **Imagined:** most upper-floor walls, some stairs, how doors and shutters were made, and the exact line of the passage to the Gate of No Return.

## Build

Needs Blender 5.3.

    blender -b --factory-startup -P model/build.py
    blender -b --factory-startup -P elmina/build.py

## Credits

- Sculpture: Paa Joe (Joseph Tetteh-Ashong). This is an independent study, not made or endorsed by the artist.
- Survey of the castle: [Zamani Project, Elmina Castle](https://www.zamaniproject.org/site-ghana-elmina-elmina-castle.html), used as a reference. All rights reserved by the project; none of its images or models are included here.
- Plans of 1774 by J. F. Trenks: Nationaal Archief, VEL0779 and its detail sheets, seen at the [Atlas of Mutual Heritage](https://www.atlasofmutualheritage.nl/en/id/1227). Not included here.
- Footprint: © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, ODbL.
- Viewer: three.js, MIT.
- Study: Lagostim Gomes conceived it, posed its central question, photographed the sculpture, and decided what to investigate, what to include and how to present it, guiding each revision. The work was carried out by AI agents: Claude for literature search, interpreting Dutch sources, measurement, 3D modelling and drafting, and for coordinating the other agents and bringing their findings together, and Codex and Antigravity for building and checking the models. Gemini helped to find sources, and the Stanford Agentic Reviewer commented on a draft.

`photos-public/` holds resized photographs without location data. Photographs with visitors in view were left out. 

## License

Our own work (code, research and models) is under the [Apache License 2.0](LICENSE). The license does not cover Paa Joe's design, or the survey material, plans, photographs and map data of others; see [NOTICE](NOTICE).
