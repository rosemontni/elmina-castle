# Simulation of the rooms of confinement at Elmina Castle

Places people of measured body size in the two rooms, standing, sitting, lying on the side and lying flat. The method and its assumptions are in section 4 of the paper and section S3 of the supplement. Bodies are rigid outlines that never overlap.

## Run

Python 3 with `numpy`, `numba` and `shapely`. The seed is fixed at 1482. Run in this order.

1. `python simulate.py 20` counts the tightest packing in each posture. Writes `results.csv`, `results.json` and `layouts.json`. About 40 minutes on 4 cores.
2. `python settle_rooms.py 5` spreads 300, 400, 500 and 1,000 people over the floor. Writes `settled.json` and `settled_layouts.json`. About 25 minutes.
3. `python holding.py 20` counts how many people can all sit, or all lie down, at the same time, with gaps of 2, 5 and 10 cm. Writes `holding.json`. Under a minute.
4. `python nested.py 20` counts how many people can all sit when each sits between the legs of the person behind, with bodies touching and with gaps of 1, 2 and 5 cm. It also runs the posture for a prison cell of known size and head count. Writes `nested.json`. About 7 minutes.
5. `python check_layouts.py` measures overlap in every saved layout with separate code. Writes `overlap-check.json`.
6. `python figures.py` draws the figures and writes `brookes.json`. `shapes.py` holds the drawn bodies.
7. `python site_format.py` writes `simulation-site.json` for the website and the film. Its `note` explains the fields.

8. `python threshold.py 20` counts how many of 1,000 people could lie on their side while the others sit between each other's legs, and how the count changes with the size of the rooms, the gap, the bodies and the share of women together. Writes `threshold.json`. About 20 minutes.
9. `python figure_threshold.py` draws `figure-threshold.svg` and prints the length of room that seats 1,000.
10. `python benchmark.py 400` compares the packing with the best answer on a 5 cm grid in very small rooms. Needs `scipy`. The saved results are in `benchmark.json`; a new run writes `benchmark-new.json`. About 10 minutes.
11. `python ship.py` draws the plan of the *Brookes* beside the rooms. Writes `ship.json`.
12. `python bounds.py` works out the upper limits from the floor area. Writes `bounds.json`.
13. `python spread_test.py` separates the effect of the people drawn from the effect of their order, near 1,000. Writes `spread.json`. About 5 minutes.
14. `python key_layouts.py` saves the 13 layouts behind the main numbers as outlines in metres. Writes `key-layouts.json`.
15. `python check_key_layouts.py` reads only that file, and tests overlap, walls and distances. Writes `key-layouts-check.json`.

`locator.py` draws the ground plan at the top of Figure 4 of the paper. `map.py` draws the map in Figure 3 and needs the npm package world-atlas 2.0.2 (Natural Earth, public domain).

`python validate.py` packs the body sizes of a published crowd model (arXiv 2508.19865), which reaches 7.2 people per square metre. This program reaches 8.0.

## Which number is which

- **All sit, all lie** (`holding.json`; `practical` in the site file): the number of people who can all sit, or all lie down, at the same time, with at least 5 cm between them. People held for days or weeks need to sit and to sleep, and standing for days harms people severely, so this is the main result. Above it, people can sit or lie only in turns, unless they sit between each other's legs.
- **Sitting between each other's legs** (`nested.json`; `nested` in the site file): `legs` = `under` is the result in the paper, where the legs pass under the shoulders of the person in front. In `beside` they stay outside the shoulders. `mukobeko` is the test on the prison cell of 8 by 4 m that held 140 to 150 people. This is reported as a number and is not drawn as a scene.
- **Rooms of 1987** (`plan_1987` in `holding.json` and `nested.json`): sizes we measured on the floor plan by Joustra and Six. `plan_1987_divided` treats the thin line in the larger room as a wall.
- **Tightest packing** (`results.json`; `capacity` in the site file): bodies touching. It is used only to check the program and compare it with a second one.
- **Scene limit**: nothing is drawn with less than 0.17 m² for each person, the least floor in the prisons we compared with (Rwanda, 1995).

In the result files the column `reading` holds the room size. `under_31` is the smallest room size, `to_stair_32` the middle, `under_31_33` the largest, and `under_31_33_scan` the largest with the women's room at its scanned width.

## Layouts for the website and the film

`spread` in `simulation-site.json` has one layout for each room size and number of people: 300, 400, 500 and 1,000, where the number is within the scene limit. Each person has a position, a turn, a size and a posture, for the larger room (`men`) and the women's room (`women`).

For the film we recommend **400 people at the middle room size** (`spread.middle["400"].men`). Postma writes that as many as 400 were often held there, and the middle size is the shortest room that fits the key of the 1774 plan. Each person has 0.36 m², and everyone can sit or lie. In both rooms together 358 people sit and 42 lie down. The larger room holds 338 of the 400.

## Sources

Room sizes: the plan of 1774 (Nationaal Archief, VEL0779A), measured twice, independently. Heights: African-born adults in Trinidad, 1813 (Higman 1979, in Flores Guzmán 2013, table 3). Proportions: Tetteh and others 2017 (Accra); Oduma and Oluka 2017 (south-eastern Nigeria); Dufour and others 2025 (chest depth). Floor in prison cells: Human Rights Watch 1995 and 2010, BINUH 2021 (p. 9), Médecins Sans Frontières 2015. Space on the *Brookes*: *Abstract of the evidence* (1791), chapter 3, on Wikisource. The boy's height in the figure is from the Act of 1788.
