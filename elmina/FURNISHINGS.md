# The castle as it may have looked in the 1770s

`furnish.py` adds these things to the model of the castle as a layer of their own, so the bare building can always be seen. Every object in the layer carries its mark and a sentence about it.

**E** recorded at Elmina, with the date. **W** recorded elsewhere on the coast or for the Dutch company. **I** imagined.

| Thing | Mark | What it follows |
| --- | --- | --- |
| Pole of the flag, on the round tower | E 1774, height I | Key of the ground plan of 1774, number 63, in [Delepeleire's appendix](https://www.ethesis.net/wic/wic_bijlagen.htm) |
| Very large flag of three stripes | E, prints of 1704 to 1747 | [View engraved by N. Parr, 1745](https://www.atlasofmutualheritage.nl/en/id/1129) |
| Red, white and blue | W 1715 | Flag of the Dutch ships, [Delepeleire, 2004](https://www.ethesis.net/wic/wic_deel_2.htm) |
| 74 of the 76 guns on the sheets: 26 of 28 on C (service yard), 12 on D (General's and Church Battery), 9 on E and 24 on G (sea batteries), 3 on F (South Bastion) | E 1774 | Sheets VEL0779 [C](https://www.atlasofmutualheritage.nl/en/id/1229), D, [E](https://www.atlasofmutualheritage.nl/en/id/1231), F and [G](https://www.atlasofmutualheritage.nl/en/id/1233), read in `openings-1774.json`. The sea walls were rebuilt up to 6 m further out in 1782 and 1783, and the guns there stand at the later wall. Two guns, C cc and dd, are left out: the model has a solid terrace at their place. Sheet D shows four guns of C a second time (D13, D16, D21, D22), and they are counted once |
| Wall tops with an opening for each gun | places E 1774, shapes I | `defences.py`. Shown with the furnishings only. Without them the page shows the wall tops of today. Where the sheets record no opening, the blocks are as today |
| 27 guns of the fort on St. Jago, its two walls and four sentry boxes | E 1774, heights I | Read from [VEL0780](https://www.atlasofmutualheritage.nl/en/id/1120), likely error .6 m on the sheet and 22 m for the place on the hill |
| Captives at work in the service yard: three women at the millet, three men | E 1710, shown in the 1770s as an assumption; faces, places, the men's tasks and the number of people I | An instruction of 5 December 1710 let healthy captives out to work by day, and women ground and boiled millet on the Kattenplaats (Postma 1970, pp. 270 to 272). The plan of 1774 gives that name to this yard |
| Chests, sponges and rammers at the batteries | I | `furnish.py`, `powder()` |
| Low carriages with small wheels | E 1715, shape I | Delepeleire, 2004; size after a [model of a 12-pounder](https://www.rijksmuseum.nl/en/collection/NG-MC-776), about 1800 |
| Piles of shot | I | 3,000 iron balls lay in the castle in 1645; where is not recorded |
| Fishing canoes, 4.1 m | E, printed 1771 | 13 to 14 feet, [Benezet](https://www.gutenberg.org/files/11489/11489-h/11489-h.htm); width, ends and places I |
| Large canoes, 9 m | W 1715, size I | Goods between the forts, [Delepeleire, 2004](https://www.ethesis.net/wic/wic_deel_4.htm) |
| Ships at anchor | E, views of about 1665 and 1745; type I | [Vingboons](https://www.atlasofmutualheritage.nl/page/1116/gezicht-op-het-fort-elmina), Parr |
| Bridge to St. Jago with a lifting span | E 1786, timbers I | [VEL0776](https://www.atlasofmutualheritage.nl/en/id/1226), letter K; the far landing stands on the nearest firm bank, 11 m from the end read on the map of 1799. Earth ramps I |
| Fort Coenraadsburg on the hill | E, outline 1799, tower 1774; other heights I | [Map of 1799](https://commons.wikimedia.org/wiki/File:Bergeman_-_Elmina_%281799%29.png), key of 1774 |
| Town: extent and main lanes | E 1799, likely error 18 to 28 m | Map of 1799 (`town.py`) |
| Low houses with ridged roofs | E, print of 1745 | Parr; thatch on older houses after Hyland, stone walls and narrow lanes after Hutton, 1821, both in [Manu Herbstein's reading notes](https://manuherbstein.com/menu5/elmina.htm) |
| Each of the 407 houses, its place, doors and court, and the palms | I | |
| Dress of the people | W 1705, colours I | Bosman, [*A New and Accurate Description of the Coast of Guinea*](https://archive.org/details/newaccuratedescr00bosm), letter IX: men wear a cloth from the waist halfway down the legs, fishers a short cloth and a cap; women a long cloth with a red band and a thin cloth over the upper body |
| Loads on the head, work at the canoes | W, loads I | Delepeleire, 2004; reading notes by Manu Herbstein |
| The 119 people of the shore, town, bridge and paths, their faces, number and places | I | `townsfolk.py`, `people.py` |
| 21 soldiers: sentries, a patrol, men at two guns | garrison E 1645 to 1774; posts, tasks and dress I | `figures.py`, `people.py`. In 1736, 43 soldiers were stationed at Elmina (WIC 488, in Postma 1970, p. 39). The staff roll of 1788 lists 58 soldiers here and 14 on St. Jago ([Nationaal Archief, 1.05.01.02, 153A](https://www.nationaalarchief.nl/onderzoeken/archief/1.05.01.02/invnr/%40153A/file/NL-HaNA_1.05.01.02_153a_0002), our count). No number for the 1770s was found |
| Well 24 and common kitchen 25 in the Great Court | E 1774, shapes I | [Ground plan](https://www.atlasofmutualheritage.nl/en/id/1227). The kitchen stands 3 m nearer to the sea than on the plan, because the model has a stair there; the plan draws stair 23 on the other side of the building |
| Two hearths of the smith's shop, cooper's shop, carpenter's shop | E 1774, chimneys and tools I | [Plan of the service yard](https://www.atlasofmutualheritage.nl/en/id/1229), hearths 9 and 10 |
| Planks, beams, coal, lime | E 1715 for the yard, heaps and places I | [Delepeleire, 2004](https://www.ethesis.net/wic/wic_deel_2.htm) |
| Casks, bales of cloth, iron bars | W 1715, places I | [Delepeleire, 2004](https://www.ethesis.net/wic/wic_deel_4.htm) |
| Sentry box on the General's Battery | E 1774, exact place I | Key 3 of the plan of the yard; a second one, key 18, is not placed yet |
| Firewood, tiles, saw, anvil, bench, well frames | I | `courtyard.py` |
| Furniture of the rooms: bunks, cots, sick beds, desk and shelves, gun rack, long table, governor's bed and cabinet, goods in the stores | E or W for the kinds, I for each piece and its place | `chambers.py`. The rooms' uses follow the key of 1774; each piece says what is known. The rooms of confinement hold no furniture |
| Paths, grass, bushes, stones, goats, hens, nets, drying fish, hearths, mortars, stalls | I | `life.py`. Paths join the gate, the bridge, the beach and the fort on the hill; `web/paths.png` holds the worn ground |

## The land

`terrain.py` and `terrain.json` hold the land, each line and height with its source and likely error.

| Part | Mark | Likely error |
| --- | --- | --- |
| Shore, river, mouth and lagoon | read from the map of 1799 | 17 to 25 m by the castle, up to 60 m at the lagoon |
| St. Jago hill and the ground of the town | measured by radar in February 2000 (SRTM), with roofs and trees in it; lowered by 15 percent, which is a guess | about 5 m |
| Ground at the walls, height of the court above the sea (7.4 m) | read from views and sections | about 1.5 m |
| Beaches, rocks, depth of the water, plants | imagined, rocks where the map of 1799 marks them | |

The shore has changed since: a breakwater of our time holds a wider beach on the sea side.
