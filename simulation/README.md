# Simulation of the rooms of confinement at Elmina Castle

Places people of measured body size in the two rooms, standing, sitting, lying on the side and lying flat. The method and its assumptions are in section 2.4 of the paper. Bodies are rigid outlines that never overlap.

## Run

Python 3 with `numpy`, `numba` and `shapely`. The seed is fixed at 1482. Run in this order.

1. `python simulate.py 20` counts the tightest packing in each posture. Writes `results.csv`, `results.json` and `layouts.json`. About 40 minutes on 4 cores.
2. `python settle_rooms.py 5` spreads 300, 400, 500 and 1,000 people over the floor, up to the practical limit. Writes `settled.json` and `settled_layouts.json`. About 25 minutes.
3. `python check_layouts.py` measures overlap in every saved layout with separate code. Writes `overlap-check.json`.
4. `python figures.py` draws the figures and writes `brookes.json`. `shapes.py` holds the drawn bodies.
5. `python site_format.py` writes `simulation-site.json` for the website and the film. Its `note` explains the fields.

`python validate.py` packs the body sizes of a published crowd model (arXiv 2508.19865), which reaches 7.2 people per square metre. This program reaches 8.0.

## Two numbers for each room size

- **Practical limit**: the floor divided by 0.23 m², the least floor for each person in the most crowded prison cells we found measurements for (Haiti, 2021). Scenes are drawn only up to this number.
- **Tightest packing**: bodies touching. It is given as a number and is not drawn as a scene.

In the result files the column `reading` holds the room size. `under_31` is the smallest room size, `to_stair_32` the middle, `under_31_33` the largest, and `under_31_33_scan` the largest with the women's room at its scanned width.

## Layouts for the website and the film

`spread` in `simulation-site.json` has one layout for each room size and number of people: 300, 400, 500 and 1,000, where the number is within the practical limit. Each person has a position, a turn, a size and a posture, for the larger room (`men`) and the women's room (`women`).

For the film we recommend **400 people at the middle room size** (`spread.middle["400"].men`). Postma writes that as many as 400 were often held there, and the middle size is the shortest room that fits the key of the 1774 plan. Each person has 0.36 m². In both rooms together 358 people sit and 42 lie down. The larger room holds 338 of the 400.

## Sources

Room sizes: the plan of 1774 (Nationaal Archief, VEL0779A), measured twice, independently. Heights: African-born adults in Trinidad, 1813 (Higman 1979, in Flores Guzmán 2013, table 3). Proportions: Tetteh and others 2017 (Accra); Oduma and Oluka 2017 (south-eastern Nigeria); Dufour and others 2025 (chest depth). Floor in prison cells: BINUH 2021, p. 9. Space on the *Brookes*: National Archives (USA), transcript of the print. It gives a man, a woman and a boy, and no figure for girls.
