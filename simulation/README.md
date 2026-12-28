# Simulation of the rooms of confinement at Elmina Castle

Counts how many people fit on the floor of the two rooms when standing, sitting and lying down. The method and its assumptions are in section 2.4 of the paper.

Run in this order (Python 3 with `numpy` and `numba`). The seed is fixed at 1482.

1. `python simulate.py 30` writes `results.csv`, `results.json` and `layouts.json`. About 30 minutes on 4 cores.
2. `python mixed.py 10` writes `mixed.json` and `mixed_layouts.json`: how many can sit while the others stand.
3. `python figures.py` draws the three figures and writes `brookes.json`.
4. `python site_format.py` writes `simulation-site.json` for the website. Its `note` explains the fields.

`python validate.py` packs the body sizes of a published crowd model (arXiv 2508.19865), which reaches 7.2 people per square metre. This program reaches 8.7.

Columns of `results.csv`: reading, floor area, body sizes, posture, arrangement (`rows` or `free`), runs, number asked for, and the middle, smallest and largest number placed.

Sources. Heights: African-born adults in Trinidad, 1813 (Higman 1979, in Flores Guzmán 2013, table 3). Proportions: Tetteh and others 2017 (Accra); Oduma and Oluka 2017 (south-eastern Nigeria); Dufour and others 2025 (chest depth). Space on the *Brookes*: National Archives (USA), transcript of the print. It gives a man, a woman and a boy, and no figure for girls.
