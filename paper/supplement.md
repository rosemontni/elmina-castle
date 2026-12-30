# Supplement to “Inside Elmina Castle: A Simulation of the Rooms Where Captives Were Held”

This supplement gives the full method, all the counts, the checks and further evidence, so that the study can be repeated. Tables and figures of the paper are not printed again unless they are needed here. The program, its results and the measurements are in the [project repository](https://github.com/rosemontni/elmina-castle).

## S1. Plans and surveys

We used five sources for the shape of the building.

| Source | Date | Used for |
| --- | --- | --- |
| [Ground plan by J. F. Trenks](https://www.atlasofmutualheritage.nl/en/id/1227), Nationaal Archief VEL0779A | 1774 | Ground-floor rooms and their uses, from a key of 69 places |
| [Laser-scanned floor plan](https://pdfs.semanticscholar.org/bc02/48870ce91ef2fae5e106276628a6d28a2b46.pdf), Universities of Rochester and Ghana | 2017–2018 | Check of positions and room widths |
| Floor plan measured by Joustra and Six, in [*Bulletin KNOB*](https://bulletin.knob.nl/index.php/knob/article/view/Joustra15) (1989) | 1987 | The two rooms in the present building |
| [Zamani Project survey](https://www.zamaniproject.org/site-ghana-elmina-elmina-castle.html) | 2006 | Heights and outside views |
| [OpenStreetMap](https://www.openstreetmap.org/copyright) outline | Present day | Outline and scale |

We laid the 1774 plan over the present outline, and the two scales agree to about 1 percent. We scaled the scanned plan from the length of the Great Court, 52.2 m on the plan of 1774. Two other lengths then serve as a check. The court is 21.9 m wide in the scan and 22.1 m on the plan of 1774. The building measures 59.1 m from the hall to the sea end in the scan and 58.8 m in the present outline.

## S2. The rooms

The key of the 1774 plan names two places of confinement.

- **The larger room** lies beneath the soldiers’ quarters (number 31) and the chief bookkeeper’s quarters (number 33). We read the entry as “en legt onder No 31 & 33 het Slaven gat daartoe de Poorten onder de Trappen No 30 & 32 gaan”: the slaves’ hole lies beneath 31 and 33 and is reached by the gates under the stairs at 30 and 32. A second reading of the handwriting has “Mans gat”, the men’s hole.
- **The women’s room** (number 53) lies beside a small inner court. It measures 11.1 by 2.0 m on the plan. In the laser scan it is about 3.4 m wide. We do not know which floor the scan shows at this point, so we tested both widths.

A separate study supports the position of both rooms. [Delepeleire (2004)](https://www.ethesis.net/wic/wic_deel_2.htm) places the men’s cells under the large soldiers’ quarters, along the northeast wall. He places the women’s cells beside the small inner court of the governor’s quarters, apart from the men’s.

The rooms were measured twice on a scan of the plan, by two AI agents working independently. The results agree within 0.1 m. Room 31 is 19.2 by 4.6 m, or 88 m². The space of number 33, as far as the next wall, is 26.4 by 5.1 m, or 135 m². For errors in tracing the walls and in the scale we allow 6 and 8 m². The plan draws the quarters above, and we assume that the walls of the room below stand under them.

The key does not give the far end of the larger room. The next entry seems to describe a warehouse beneath numbers 34 to 36, so the room may have ended somewhere under 33. We tested three room sizes, each as one rectangle:

- **Smallest:** beneath 31 only, 19.2 by 4.6 m. This is a test case. It is shorter than the key describes, because it leaves out number 33.
- **Middle:** beneath 31 and on to stair 32, 25.6 by 4.7 m. This is the shortest room that fits the key, which names both quarters and both stairs.
- **Largest:** beneath all of 31 and 33, 45.7 by 4.9 m. This is the longest room that fits the key.

With the women’s room, the floor is 111 m² at the smallest size, 143 m² at the middle size and 246 m² at the largest. These three sizes use the width of the women’s room on the plan, 2.0 m. The scanned width of 3.4 m raises 246 to 262 m².

**The rooms in 1987.** The castle was altered after 1774. It later housed [a school, offices and a police academy](https://escholarship.org/content/qt8r99s82c/qt8r99s82c.pdf), and it was restored in the 1990s. We used the plan of 1774 because it names the rooms where captives were held at a time when the company was still trading in people. As a fourth case we measured the same places on the floor plan of 1987, which is drawn at the level of the court. It gives a larger room of about 28.5 by 4.5 m and a women’s room of about 8.1 by 3.0 m, or 153 m² in all, close to the middle size. The print is small, and lengths are good to about 0.4 m. The laser scan has walls in the same places to within half a metre. In both drawings a thin line may divide the larger room into two parts. The two court stairs of 1774 are gone, and one stair stands in another place.

## S3. The simulation

**Bodies.** Each simulated person has their own height, shoulder breadth and chest depth. The mean heights are 163.3 cm for men and 153.9 cm for women. They come from African-born adults recorded in Trinidad in 1813 ([Flores Guzmán, 2013](https://www.scielo.org.mx/pdf/alhe/v20n2/v20n2a1.pdf), table 3, from Higman). We found no body widths from the period, so we took proportions from two modern surveys: 307 bus passengers in [Accra](https://doi.org/10.1016/j.jth.2017.06.005) (Tetteh and others, 2017) and 600 farm workers in [south-eastern Nigeria](https://doi.org/10.4314/njt.v36i1.31) (Oduma and Oluka, 2017). The two surveys differ in shoulder breadth, and we used the middle value. This gives a mean of 46 cm for men and 43 cm for women. Chest depth is 0.51 of shoulder breadth. We took this ratio from the mean sizes in a recent [crowd model](https://arxiv.org/abs/2508.19865), 25 and 49 cm (Dufour and others, 2025). The distance from buttock to knee is 33 percent of height for men and 31 percent for women. Sizes vary from person to person by the amount found in Accra: the standard deviation is about 4 percent of height for men and 6 percent for women, and 9 percent of shoulder breadth for both. Height is drawn from a normal distribution cut off at two standard deviations. Shoulder breadth follows height, with a second random part of the same kind. Chest depth and the distance from buttock to knee are fixed shares of each person’s breadth and height. People held after a long journey may have been thinner than the people in the modern surveys, and more of them would then fit. People are placed in random order and are not sorted by size.

**Postures.** People stand, sit with the knees drawn up, lie on the side, or lie flat on the back. Each has a rigid outline, shown in Figure 5 of the paper. A standing person takes the breadth of the shoulders and the depth of the chest. A sitting person takes the breadth of the shoulders and the distance from buttock to knee, and is narrower at the hips and knees. A lying person takes their full height, and on the side the depth of the chest. No body overlaps or squeezes another, and no one sits or lies on another person.

**A given number of people.** For 300, 400, 500 and 1,000 people, the program lets as many people as possible lie down, half of them on the side and half on the back to show both, while everyone else has room to sit. If all of them lay on the side, more could lie down. If they cannot all sit, as many as possible sit and the others stand. People close to a wall sit with their backs to it, and the others face different directions. The program then spreads everyone over the free floor, typically with about 5 cm between one person and the next. At single points people can be closer, down to 1.1 cm, so these floor plans can seat slightly more people than the count with a fixed gap below. This way of spreading people is our assumption. Men are in the larger room and women in the women’s room, in proportion to the space. Section S6 looks at other numbers of women. Each case was run five times with different people. We give the middle value.

**The number who can all sit, each in their own place.** People held for days or weeks have to sit, and to lie down to sleep (section S4). Our main result is therefore the most people the program can seat at the same time. Beside it we give the number who can all lie down. For these counts people are in rows, with at least 5 cm between any two of them. The gap is our assumption, and we also give the counts for 2 and 10 cm. Each count was run 20 times, and we give the middle value.

**Sitting between each other’s legs.** People in crowded cells also sit in files, each person between the legs of the one behind (section S4). A source of the time describes a similar arrangement on a ship. The note on the print of the *Brookes* says that she had once carried as many as 609 people, by [“stowing one within the distended legs of the other”](https://www.emersonkent.com/source_documents/slave_ship_brookes.htm). The note does not say whether they sat or lay. We simulated sitting in this way as a second posture. Everyone in a file faces the same way, with the knees drawn up and apart. Each person has two outlines, one low and one high.

- **Low:** the hips are a rectangle, 0.81 of the shoulder breadth wide and as deep as the chest. Each leg is a strip 7 percent of height in breadth. It bends out from the hip, passes just outside the hips of the person in front, and ends at the distance from buttock to knee, measured from the person’s own back.
- **High:** the shoulders are an oval of shoulder breadth and chest depth.

Outlines at the same height never overlap, but the legs pass under the shoulders of the person in front. The distance from one back to the next depends on the two people. The program works out two lengths and uses the larger one.

- **Length for the body and thighs** = chest depth of the person behind + 3 cm
- **Length for the feet** = distance from buttock to knee of the person behind − chest depth of the person in front

For two men of mean size, the first is 27 cm and the second is 30 cm, so their backs are 30 cm apart. If a gap is chosen, it is added to the second length. In the first length it takes the place of the 3 cm if it is larger.

The first person has their back to the wall. The last has the legs straight ahead, no wider than the hips, and the feet must fit inside the room. No fixed width is set aside for a file. Each file is moved up to the one before it until outlines at the same height touch or reach the chosen gap. Files run along the room or across it, or across it with the last part of the room filled by files along it, and the arrangement that seats the most people is kept. We ran this 20 times with bodies touching, and with gaps of 1, 2 and 5 cm.

**Some lying, the others in files.** For 1,000 people in the largest size we also counted how many could lie on their side while everyone else sits between each other’s legs. One end of a room is given to people lying in rows, and the rest of the floor to files. The program tries lying parts of zero length and of every full step of 25 cm that fits in the room. It keeps the one where the most people lie while 1,000 still have a place. We ran this 20 times.

**Several changes at once.** To see what decides whether 1,000 people fit, we changed five things together: the length of the larger room (six lengths from 25.6 to 45.7 m), its width (4.4 and 4.9 m), the width of the women’s room (2.0 and 3.4 m), the gap (none, 2 and 5 cm) and the bodies. The bodies are those of the main results, bodies 10 percent smaller, bodies with the broader shoulders measured in Nigeria, and a group with children. In that group 12 percent of the people in the larger room are boys and 10 percent of those in the women’s room are girls, the shares on Dutch ships (section S6). They have 0.81 of adult size, which gives the boys the greatest height at which the Act of 1788 counted a child, 4 feet 4 inches. We ran each combination five times and counted people who sit between each other’s legs.

To test the files we ran them for the cell in Mukobeko prison described in section S4, which is 8 by 4 m and held 140 to 150 people.

**The tightest packing.** As a check, we also counted how many people would fit in one posture if their bodies touched, in two ways. In the first, people are placed in rows. In the second, they start at random places and face random directions, and the program pushes them apart. In both, the person with the largest overlap is taken out, again and again, until no outlines overlap. We ran each case 20 times, and we report the arrangement that holds more people. This is the densest arrangement our program found, and a better one may exist. People do not settle like this, and we do not draw it.

**Steps of the program.**

1. Draw random people of the sizes above.
2. For rows, place them side by side in random order, each as close to the last as the outlines and the gap allow. Try rows along the room, across it and in combination, with everyone facing one way or every other person turned round. Keep the arrangement that holds the most people.
3. For a free arrangement, start from random places. In each step, move every overlapping pair apart along the shortest direction by half the overlap each, and turn them slightly. Stop when the largest overlap is below 3 mm, or after a fixed number of steps. If overlap remains, take people out as described and repeat.
4. Test the finished layout at real body size.

The random seed is 1482. The code and all results are in the project repository.

**Checks.** A separate program measured every saved floor plan for overlap. We also wrote a second algorithm with separate code (section S8). Its first version, for bodies that touch, was written from a description of the method alone. The later versions were written when results of the main program were known.

**Assumptions.** The whole floor is free and flat. Doors, steps, buckets, water, irons and uneven walls are left out, and so are paths to move through the room. All of these would lower the numbers. Everyone is an adult in the main results. We also ran the simulation with bodies 10 percent smaller in every direction and with a share of children.

## S4. Crowded cells and long standing

**Floor area.** We looked for the floor area for each person in overcrowded prisons.

| Place | Floor for each person | What was reported |
| --- | --- | --- |
| [Rwanda, 1995](https://www.hrw.org/report/1995/04/01/crisis-continues) (Human Rights Watch, from the Red Cross) | In some prisons, 0.17 m² in dormitory buildings and 0.25 m² in open courtyards | Whether the dormitories had bunks is not stated. An elderly prisoner asked for money “to buy the space to sit down” |
| [Mukobeko prison, Zambia, 2010](https://www.hrw.org/report/2010/04/27/unjust-and-unhealthy/hiv-tb-and-abuse-zambian-prisons) (Human Rights Watch) | 0.21 to 0.23 m², from 140 to 150 people in a cell of 8 by 4 m | Locked in from 4 p.m. to 6 a.m. “We must sit, packed in like bags” |
| [Haiti, 2021](https://binuh.unmissions.org/sites/default/files/2021.06.26_rapport_detention_final.pdf), three places of detention (United Nations) | 0.23, 0.26 and 0.31 m² in the most crowded cells | Men were kept in their cells for more than 23 hours a day. A detainee said that someone had to get up so that another could lie down |
| [Maula prison, Malawi, 2015](https://www.msf.org/malawi-detained-having-dream) (Médecins Sans Frontières) | 0.29 m², from 204 people in a cell of 60 m² | People sat in rows for fifteen hours a day, with their heads on their knees |

The floor area alone does not show where people slept. The Haiti report describes bunks in some cells, people squeezed under them, and hammocks made from sheets. In the Zambian prisons, some inmates slept seated or in shifts. One man said: “We sit back against the wall with others in front of us.” This is the second way of sitting in our simulation. Such crowding causes great harm. In Gitarama prison in Rwanda, where each person had less than half a square metre, [902 people died in nine months](https://www.msf.fr/sites/default/files/1995-06-01-MSF.pdf), about one in eight. The prisoners stood on wet and dirty ground, and infected wounds on their feet led to amputations and to deaths from blood poisoning. The Red Cross [recommends at least 3.4 m²](https://www.icrc.org/en/doc/assets/files/publications/icrc-002-4083.pdf) for each person in a shared cell.

**Standing for days.** [Hinkle and Wolff (1956)](https://jamanetwork.com/journals/archneurpsyc/fullarticle/652242) described prisoners who were made to stand during interrogation. They report that after 18 to 24 hours fluid gathers in the legs, the feet and ankles swell to twice their normal circumference, the heart beats faster, and some people faint. Some prisoners stood for several days. In their account, the circulation sooner or later fails, most people become delirious, and the kidneys can stop working. We found no study that counts deaths from standing alone. Standing for days harms people severely, and people held for days or weeks need to sit and to sleep. This is why we count the number who can all sit.

## S5. The plan of the slave ship *Brookes*

For comparison we use the plan of the British slave ship *Brookes*, which opponents of the slave trade [first published in 1788](https://understandingslavery.com/artefact/description-of-a-slave-ship-about-1788/) to show its cruelty. The plan follows the space allowed under the Act of 1788 that regulated the trade. Each man had [6 feet by 1 foot 4 inches](https://en.wikisource.org/wiki/Abstract_of_the_evidence_for_the_abolition_of_the_slave-trade_%281791%29/Chapter_3), or 0.74 m². Each woman had 5 feet 10 inches by 1 foot 4 inches, or 0.72 m², each boy had 5 feet by 1 foot 2 inches, or 0.54 m², and each girl had 4 feet 6 inches by 1 foot, or 0.42 m². The print adds that so much space was [seldom allowed](https://www.emersonkent.com/source_documents/slave_ship_brookes.htm). The ship had been measured. Its lower deck was [100 feet long and 25 feet 4 inches wide inside](https://en.wikisource.org/wiki/Abstract_of_the_evidence_for_the_abolition_of_the_slave-trade_%281791%29/Chapter_3), with rooms for men, boys and women and a gun room. Shelves 6 feet wide ran along both sides, so people lay on two levels, with 2 feet 7 inches of height. The [printed plan](https://www.loc.gov/item/98504459/) shows 292 people on the lower deck and 130 on the shelves. The plan gives the space for lying down during a voyage, so it is an indirect comparison for rooms on shore where people waited for a ship.

## S6. How many people could sit or lie down at once

The table gives the most people the program could seat at the same time, and the most it could place lying down. Each number is the middle of 20 runs, with the range in brackets. The range shows only the effect of drawing different people. The size of the rooms matters much more. A better arrangement may exist (section S8). The table shows who fits on the floor at one moment. It does not show how long people could bear it.

| Room size | All sit, each in their own place, 5 cm apart | All sit between each other’s legs, bodies touching | All lie on the side, 5 cm apart | All lie flat, 5 cm apart |
| --- | --- | --- | --- | --- |
| Smallest, 111 m² | 351 (349–355) | 534 (531–538) | 204 (202–208) | 115 (113–120) |
| Middle, 143 m² | 447 (444–450) | 702 (699–705) | 264 (261–266) | 153 (150–157) |
| Largest, 246 m² | 768 (766–773) | 1,170 (1,164–1,177) | 456 (454–464) | 267 (263–272) |
| Largest, with the scanned width of the women’s room, 262 m² | 827 (824–832) | 1,253 (1,249–1,262) | 488 (486–495) | 285 (282–290) |
| Plan of 1987, 153 m² | 485 (480–492) | 734 (726–748) | 278 (275–285) | 163 (158–169) |

![Bar chart for five room sizes. Each group has four bars: the number of people who can all sit between each other’s legs, who can all sit 5 cm apart, who can all lie on the side, and who can all lie flat.](figure-capacity.svg)

*Figure S1. The number of people who can all sit, or all lie down, at the same time. The dashed lines mark 400, the number Postma gives as often held, and 1,000.*

In these layouts, above the number who can all sit, some people stand until others get up. Above the number who can all lie on the side, people lie down to sleep in turns.

If the floor area is off by the amounts in section S2, the sitting number at 5 cm changes by about 20 at the smallest size and 45 at the largest.

**A prison cell as a test.** For the cell in Mukobeko, with bodies touching, the simulation seats 150 people of the size used for Elmina (147 to 153 in 20 runs) and 134 people of the height measured in Accra in 2017 (130 to 141). The report gives 140 to 150. Sitting between each other’s legs with bodies touching is therefore close to the most crowded sitting we have a report of. With a gap of 5 cm the simulation seats 97 to 109.

**1,000 people.** With 5 cm between people, 1,000 is above the sitting number in every room size. When people sit between each other’s legs, 1,000 can all sit in the largest size, with the women’s room at either width, and with bodies touching or with the gap set to 2 cm. In places of their own, 1,000 can all sit only at 262 m², the largest size with the scanned width of the women’s room, and only with bodies touching. The program found no way to seat them all in the smallest and middle sizes, or in the rooms of 1987.

Some of the 1,000 could lie down. The table gives the most that the program could place on their side in the largest size while the others sit between each other’s legs. Each number is the middle of 20 runs. The range over the 20 runs is in brackets.

| Room size | Bodies touching | 2 cm apart |
| --- | --- | --- |
| Largest, 246 m² | 176 (168–191) | 15 (4–23) |
| Largest, with the scanned width of the women’s room, 262 m² | 266 (256–284) | 106 (95–116) |

In these layouts the other 730 to 985 people sleep sitting up, or wait for a turn to lie down.

**Each room on its own.** The table gives the numbers for the larger room and the women’s room separately.

| Room | Sit, 5 cm apart | Sit between legs, touching | Lie on the side, 5 cm apart |
| --- | --- | --- | --- |
| Larger room, smallest size, 88 m² | 275 | 414 | 163 |
| Larger room, middle size, 120 m² | 371 | 582 | 222 |
| Larger room, largest size, 224 m² | 692 | 1,051 | 415 |
| Larger room, plan of 1987, 128 m² | 398 | 600 | 232 |
| Women’s room, plan of 1774, 22 m² | 76 | 119 | 42 |
| Women’s room, scanned width, 38 m² | 134 | 202 | 73 |
| Women’s room, plan of 1987, 24 m² | 87 | 134 | 45 |

**Women and men.** The numbers above fill both rooms, so women are only about 10 to 23 percent of the people. On 370 voyages of Dutch slave ships between 1680 and 1739, 61 percent of the captives were men, 27 percent women, 8 percent boys, 3 percent girls and 1 percent infants (Postma, 1990, table 10.2, in [Delepeleire, 2004](https://www.ethesis.net/wic/wic_deel_4.htm)). On 90 later voyages of another Dutch company, 41 percent were women and girls ([Postma, 1970](https://d.lib.msu.edu/etd/27483), p. 180). We do not know the share at the castle, and these voyages are earlier than the plan of 1774. As a scenario, suppose that women and girls were 30 percent of the people there and were all held in the women’s room. That room would then fill up first.

| Women’s room | Women it can seat | People in the castle at that point, if 30 percent are women and girls |
| --- | --- | --- |
| Plan of 1774, 22 m², 5 cm apart | 76 | about 250 |
| Plan of 1774, 22 m², between each other’s legs, touching | 119 | about 400 |
| Scanned width, 38 m², 5 cm apart | 134 | about 450 |
| Scanned width, 38 m², between each other’s legs, touching | 202 | about 670 |
| Plan of 1987, 24 m², 5 cm apart | 87 | about 290 |
| Plan of 1987, 24 m², between each other’s legs, touching | 134 | about 450 |

In this scenario 1,000 people include 300 women and girls. The program found no way to seat them all in the women’s room at any of these widths. In the tightest packing, 232 women can stand in the room at its size on the plan, and 396 at the scanned width.

**What decides whether 1,000 fit.** Figure 7 of the paper shows the count when the size of the rooms, the gap and the bodies change together.

For adults of the size in section S3, with both rooms filled as the space allows, the larger room has to be about 38 m long to seat 1,000 with bodies touching, and about 45 m long with a gap of 2 cm. With the scanned width of the women’s room it has to be about 35 and 41 m long. A group with children needs 1 to 2 m less, and bodies 10 percent smaller need about 9 m less. With 5 cm between people, 1,000 fit only with the smaller bodies, the scanned width and a room of 43 m or more. A shorter room also stands for floor that people could not use. If a fifth of the longest room was taken up by doors, steps and buckets, the floor left is that of a room about 37 m long. At 25.6 m, the length of the middle size, the smaller bodies touching give only about 880 people with the women’s room on the plan, even in a larger room 4.9 m wide. The count reaches 1,000 at that length only if the women’s room also has its scanned width. If 30 percent are women and girls and all of them are in the women’s room, the program did not seat 1,000 people in any combination we tested. The highest count is about 880, with the smaller bodies touching and the scanned width.

**Postma’s figures.** Postma (1990, p. 238) gives 300 as the number the “slave hole” could hold and 400 as the number often packed into it. Delepeleire takes this as the number for the men’s and women’s cells together. In that case everyone can sit 5 cm apart at 300 in every room size, and at 400 in all but the smallest. If “slave hole” means the larger room alone, 300 is slightly above the sitting number at the smallest size (275), and 400 is above it at the middle size (371). Sitting between each other’s legs, 400 people fit in the larger room at every size.

**The gap.** The number depends on the gap between people. With 2 cm, about 900 people can sit in their own places in the largest size, and with 10 cm about 630. Section S8 gives all the counts.

## S7. The rooms at 300, 400, 500 and 1,000 people

The next table gives the floor for each person and the postures people take in the simulation when as many as possible lie down or sit, each in their own place. When people sit between each other’s legs, fewer have to stand.

| Room size | 300 people | 400 people | 500 people | 1,000 people |
| --- | --- | --- | --- | --- |
| Smallest, 111 m² | 0.37 m² each. 33 lie, 267 sit | 0.28 m² each. 330 sit, 70 stand | 0.22 m² each. 244 sit, 256 stand | 0.11 m² each |
| Middle, 143 m² | 0.48 m² each. 109 lie, 191 sit | 0.36 m² each. 42 lie, 358 sit | 0.29 m² each. 434 sit, 66 stand | 0.14 m² each |
| Largest, 246 m² | 0.82 m² each. 300 lie | 0.62 m² each. 254 lie, 146 sit | 0.49 m² each. 180 lie, 320 sit | 0.25 m² each. 613 sit, 387 stand |
| Largest, with the scanned width of the women’s room, 262 m² | 0.87 m² each. 300 lie | 0.65 m² each. 302 lie, 98 sit | 0.52 m² each. 227 lie, 273 sit | 0.26 m² each. 706 sit, 294 stand |

At 300 people, no one has to stand in any room size, with men and women placed in proportion to the space. At 400, everyone can sit or lie in all but the smallest size. There, 70 people have to stand at any moment. At 500, about half have to stand in the smallest size and 66 in the middle size.

At 1,000 people, the smallest and middle sizes give 0.11 and 0.14 m² for each person. This is less floor than in any of the prisons in section S4, and we do not draw it. The largest size gives 0.25 m², which is within the range reported from those prisons. In the simulation about 610 people sit in their own places and 390 stand (585 to 648 sit in five runs). If people sit between each other’s legs, all 1,000 can sit (section S6). Figure S2 shows people in their own places.

![Floor plans of the largest room size with 300, 400, 500 and 1,000 people. At 300 all lie down. At 400 and 500 people sit and lie. At 1,000 they fill the floor, sitting and standing.](figure-largest-room.svg)

*Figure S2. Simulated floor plans at the largest room size. The rule for placing people is the same as in Figure 6 of the paper.*

## S8. Checks of the simulation

**The gap between people.** The first table gives the number of people who can all sit in their own places, for three gaps and for the tightest packing, in which bodies touch.

| Room size | 10 cm | 5 cm | 2 cm | Touching |
| --- | --- | --- | --- | --- |
| Smallest, 111 m² | 288 | 351 | 397 | 443 |
| Middle, 143 m² | 366 | 447 | 513 | 573 |
| Largest, 246 m² | 630 | 768 | 899 | 968 |
| Largest, with the scanned width of the women’s room, 262 m² | 672 | 827 | 969 | 1,041 |

The second table gives the same for people who sit between each other’s legs.

| Room size | 5 cm | 2 cm | 1 cm | Touching |
| --- | --- | --- | --- | --- |
| Smallest, 111 m² | 365 | 459 | 495 | 534 |
| Middle, 143 m² | 471 | 588 | 642 | 702 |
| Largest, 246 m² | 849 | 1,014 | 1,097 | 1,170 |
| Largest, with the scanned width of the women’s room, 262 m² | 918 | 1,096 | 1,176 | 1,253 |
| Plan of 1987, 153 m² | 524 | 633 | 671 | 734 |

In these files, the gap is kept between a back and the knees behind it, between the feet and the next legs, and between files. Where the thighs pass the back in front, people are closer. With the gap set to 2 cm, the smallest distance in the layouts is 3 mm. If the legs also have to pass outside the shoulders of the person in front, the numbers with bodies touching are 467, 596 and 1,011 for the three main sizes.

In their own places, 1,000 adults can all sit in the touching arrangement we found for the largest size with the scanned width of the women’s room, and not in the arrangement with 2 cm. With bodies 10 percent smaller and a gap of 5 cm, about 540 people can sit at the middle size, 930 at the largest, and 1,000 at the largest with the scanned width.

**A second algorithm.** We repeated the main counts with a separate algorithm that shares no code with the main program. Bodies are mostly plain rectangles, and standing people are ellipses. In files, each body has a level for the shoulders and a level for the legs. For people 5 cm apart, the algorithm takes them in random order and calculates the best row breaks and the best direction exactly, which is possible for rectangles. For files, it sets whole files side by side and keeps the better of two directions. For bodies that touch, it sorts people by size and looks for the largest number that fits in rows, with standing people also in staggered rows. A second search there starts from random places and directions and pushes overlapping people apart. It never beat the rows in 960 trials. Each case was run 20 times, or 30 times for bodies that touch, and we give the middle result. The code is in the folder `simulation/second-program` of the project repository.

The versions were written at different times. The one for bodies that touch in one posture was written from our description alone, and its results were saved before the main program was opened. The one for a gap of 5 cm was written after the method, the results and the program of the main simulation had been read. The ones for files and for 1,000 people were written from the description, with results of the main program known and without its code.

For people in their own places with a 5 cm gap, the second algorithm agrees within 1.4 percent for sitting and 3.5 percent for lying flat. For lying on the side it places 4.7 to 5.4 percent more people than the main program, so our counts are not the largest possible.

The next table gives both counts for people who sit between each other’s legs, with bodies touching.

| Rooms | Main program | Second algorithm |
| --- | --- | --- |
| Smallest, 111 m² | 534 | 554.5 |
| Middle, 143 m² | 702 | 703 |
| Largest, 246 m² | 1,170 | 1,194.5 |
| Largest, with the scanned width of the women’s room, 262 m² | 1,253 | 1,278 |
| Plan of 1987, 153 m² | 734 | 749.5 |
| Cell in Mukobeko, 32 m² | 150 | 152 |

The second algorithm seats up to 4 percent more people than the main program. Of the sizes in the table, both seat 1,000 people in files only in the largest.

We also repeated two of the tests for 1,000 people. The second search is simpler here and can count too few people. The range over 20 runs is in brackets.

| Test for 1,000 people, bodies touching | Main program | Second algorithm |
| --- | --- | --- |
| Length of the larger room needed to seat all, women’s room 2.0 m wide | about 38 m | 38.0 m (37.8–38.5) |
| Most who can lie on their side at the largest size, 246 m² | 176 (168–191) | 165 (155–173) |
| The same with the scanned width of the women’s room, 262 m² | 266 (256–284) | 243 (232–256) |

**Upper limits.** The search finds how many people fit. To find a number that can never fit, we use the floor area. Outlines at the same height never overlap, so all outlines of a group together cannot be larger than the floor. For people in files we count the outline near the floor, the hips and the two legs. Its area is 0.81 × shoulder breadth × chest depth + 2 × 0.07 × height × (buttock to knee − chest depth), and it does not depend on the neighbours. The table gives the mean area of an adult and the largest number of adults whose outlines could cover the floor, men in the larger room and women in the women’s room. The limits are for a group drawn at random from our body sizes.

| | Sitting in files | Sitting in own places | Lying on the side |
| --- | --- | --- | --- |
| Mean area, man | 0.158 m² | 0.205 m² | 0.302 m² |
| Mean area, woman | 0.133 m² | 0.169 m² | 0.262 m² |
| Smallest, 111 m² | 725 (found 534) | 561 (443) | 376 (271) |
| Middle, 143 m² | 927 (702) | 717 (573) | 481 (346) |
| Largest, 246 m² | 1,583 (1,170) | 1,223 (968) | 824 (597) |
| Largest, with the scanned width of the women’s room, 262 m² | 1,700 (1,253) | 1,315 (1,041) | 883 (636) |
| Plan of 1987, 153 m² | 994 (734) | 768 | 516 |

The number in brackets is what our program found with bodies touching. Three results follow for adults of these sizes. At the smallest and middle sizes 1,000 people cannot all sit, in either way of sitting or in a mixture of sitting and lying. At no size can 1,000 people all lie on their side. And 300 women cannot all sit in the women’s room, which has space for at most 167 at its width on the plan and 284 at the scanned width. For people 10 percent smaller the limits are about 23 percent higher, and at the middle size they no longer exclude 1,000. Between the number found and the limit, we do not know the answer. Standing is not excluded: about 1,025 and 1,310 adults could stand in the smallest and middle sizes with bodies touching.

**One group of people, many searches.** The counts vary for two reasons: other people are drawn, and the same people are placed in another order. To separate the two, we took 15 groups of 881 men, the number needed in the larger room when 119 women sit in the women’s room. For each group the program looked for the shortest room, 4.9 m wide, that seats all of them in files with bodies touching, in 10 random orders. The middle value is 38.3 m, and the range is 38.0 to 38.7 m. The standard deviation is 0.12 m between orders of the same group and 0.09 m between groups. Both are small beside the 25.6 to 45.7 m that the plan leaves open. We also placed each group in order of shoulder breadth. People of similar breadth then sit in the same file, and 36.7 m is enough (36.4 to 36.8 m). The main counts use random order.

**The layouts behind the main numbers.** We saved 13 layouts: sitting 5 cm apart, lying on the side 5 cm apart and sitting in files with bodies touching at the three main sizes, 1,015 people in files at the largest size with the gap set to 2 cm, the 1,005 smaller people at 25.6 m, and the two cases in which 1,000 people have a place and 176 or 267 of them lie on their side. A program that shares no code with the simulation read the saved outlines. It found no overlap, no one outside the walls, and at least 5.8 cm between people in the layouts with a 5 cm gap. The layouts are still pictures. They show that people fit, and they do not show whether anyone could get up and change places.

**The second algorithm, for bodies that touch.** This version used its own values where the description was incomplete, for the spread of body sizes and the length from buttock to knee. The table gives the tightest packing, the main program first. The standing numbers are for this comparison only.

| Room size | Standing | Sitting | Lying on the side | Lying flat |
| --- | --- | --- | --- | --- |
| Smallest, 111 m² | 1,025 and 1,033 | 443 and 393 | 271 and 272 | 144 and 133 |
| Middle, 143 m² | 1,313 and 1,341 | 573 and 521 | 346 and 355 | 187 and 176 |
| Largest, 246 m² | 2,248 and 2,339 | 968 and 875 | 597 and 612 | 326 and 300 |

The two programs differ by about 4 percent or less for standing people and by about 2.6 percent or less for people lying on the side. For sitting, the second one places about 9 to 11 percent fewer. It treats a sitting person as a full rectangle in both comparisons, and ours is narrower at the hips and knees. With a 5 cm gap this difference almost disappears, because our rows leave slightly more than 5 cm between people at most points. For lying flat it places 6 to 8 percent fewer.

**Overlap.** In the files of people who sit between each other’s legs, no outlines at the same height overlap in any run. For the other layouts, the separate check found no overlap in any of the floor plans with 300 to 1,000 people. In the saved files of the tightest packings, five pairs among 24,509 bodies overlap, by up to about 1 mm. All of them lie on the side in the free arrangement. The files keep positions to the nearest millimetre and directions to a tenth of a degree, and this rounding can move two outlines towards each other by up to about 3 mm. We tested 76 packings of single rooms at full precision and found no overlap. In the floor plans, the typical distance to the nearest person is about 5 cm, and the smallest is 1.1 cm. The typical distance is 6 cm for 300 people at 246 m² and 9 cm at 262 m².

**Small rooms with a known best answer.** In a very small room a computer can find the best possible packing, if people may be placed only at the points of a grid and turn by quarter turns (method after Eisenbrand and others, 2005). We did this for men of mean size with bodies touching, on a grid of 5 cm, and ran our program in the same rooms.

| Posture | Room | Ours | Best on the grid |
| --- | --- | --- | --- |
| Sitting in their own places | 1.5 by 1.0 m | 5 | 5 |
| Sitting in their own places | 1.5 by 1.5 m | 8 | 8 |
| Sitting in their own places | 2.0 by 1.5 m | 11 | 11 |
| Lying on the side | 2.0 by 1.0 m | 4 | 4 |
| Between each other’s legs | 1.5 by 1.0 m | 4 | 6 |
| Between each other’s legs | 2.0 by 1.0 m | 6 | 8 |

For people between each other’s legs, the best answer seats two more in these very small rooms, because our program keeps to straight files. We also tried two larger rooms. There the computer needed a coarser grid of 10 cm, and in the time allowed it gave only an upper limit for that grid. In a room of 4.0 by 1.8 m the limit is 34, and ours seats 30. In a room of 3.0 by 2.0 m the limit is 25. Ours seats 27 there, because our program can place people between the points of the grid. The counts for files in the real rooms could therefore be somewhat higher than ours. To seat 1,000 at the middle size, they would have to be over 40 percent higher.

**Room for improvement.** At the largest size, the outlines of the 968 people who sit in their own places with bodies touching cover 79 percent of the floor. If the floor were covered completely by outlines of the same average size, it would hold about 1,230.

**Body size.** The table gives the tightest packing at the middle room size.

| Bodies | Sitting | Lying on the side | Lying flat |
| --- | --- | --- | --- |
| Middle value, used above | 573 | 346 | 187 |
| Shoulder breadth from Accra | 610 | 367 | 199 |
| Shoulder breadth from Nigeria | 544 | 327 | 177 |
| Middle value, 10 percent smaller | 700 | 428 | 234 |

**Standing crowds.** We also tested the program with the body sizes of a published crowd model, 49 by 25 cm on average. That model reaches 7.2 people to the square metre when packed at random (Dufour and others, 2025). Ours reaches 8.0, because it keeps moving people until the gaps are closed. The same paper reports that real crowds sometimes exceed 8.

## S9. Space per person beside the *Brookes*

![Rectangles drawn to one scale. The top row shows the space for a man, a woman and a boy on the Brookes, with body outlines. The lower rows show the floor for each person at Elmina at 300, 400, 500 and 1,000 people.](figure-brookes.svg)

*Figure S3. Space per person on the plan of the Brookes and in the rooms at Elmina, drawn to one scale. The man and the woman have the mean size used in the simulation. The boy is 4 feet 4 inches (1.32 m) tall, the greatest height at which the [Act of 1788](https://worldhistorycommons.org/dolbens-act-1788) counted a captive as a child, and we gave him the proportions of the man. The shoulders of all three are wider than the space the plan allowed.*

If the floor is divided equally, 400 people have 0.36 m² each at the middle room size and 0.62 m² at the largest. Both are less than the 0.74 m² that the *Brookes* plan allowed for one man. Of the numbers we tested at the three main room sizes, only 300 people at the largest size, with 0.82 m² each, have more floor than the plan allowed for a man.

Figure 8 of the paper compares the plan of the ship with the rooms. The plan shows 422 people on two levels, over 214 m² of deck, or 0.51 m² of deck for each person. The people on the shelves are counted and the shelves are not. With their 98 m² there are 0.74 m² for each person. In the simulation of Elmina, 400 people at the middle size have 0.36 m² each, all on one level, and most of them have to sit. If everyone lay in rows on the floor with the space allowed on the plan, the two rooms would hold about 140 people at the smallest size, 180 at the middle and 320 at the largest. At the plan’s 0.51 m² of deck for each person, they would hold about 220, 280 and 490. We do not know of any shelves in the rooms at Elmina.

The print shows the ship as the Act of 1788 regulated it, with 454 people allowed. Its note says that she had earlier carried as many as 609, by placing people between each other’s legs. Our second way of sitting (section S6) tests how many people the rooms at Elmina could seat in a similar arrangement. We found no record that people were placed like this in the castle.

## S10. Written sources

We searched for the number of people in the castle in December 2026, in four steps.

- **Web searches in English and Dutch.** We combined the name of the castle with words such as “1,000 slaves”, “held at one time”, “dungeon capacity”, “duizend slaven”, “slavengat” and “capaciteit”. We opened the reference works, news reports, travel pages and theses among the results that promised a number, and noted the number, whether it meant space or people held, and the source given.
- **Academic papers.** We ran 20 searches in English, Dutch, Portuguese and French in [OpenAlex](https://openalex.org), an index of academic work, and took the first 100 results of each, 979 different works in all. A script searched their titles and abstracts for the name of Elmina, of another slave castle or fort, or the word barracoon, together with a word for size or number, such as capacity, floor area, density, dungeon, laser or computer. We read the works it marked. A number that stands only in the full text of a work would not be found in this way. The searches are listed at the end of this section.
- **Portuguese period.** We searched the web in English and Portuguese for the number of captives at São Jorge da Mina, the Portuguese name of the castle, and read the studies that gave numbers (section S11). On 30 December 2026 we also ran 12 searches in Portuguese in OpenAlex, with words such as “escravos”, “cativos”, “feitoria”, “armazém”, “regimento”, “arquitetura” and “masmorra” beside the name of the castle. They gave 851 different works. A script marked those whose title or abstract names the castle together with captives, its trading post, its rules or its plan, and we read the two marked works that deal with the castle.
- **Sources behind the numbers.** Where an account named a source, we followed it back to its origin.

**The 20 searches in OpenAlex** (28 December 2026): Elmina castle; Elmina slave dungeon; Elmina castle captives capacity; Elmina castle dungeon area number of slaves; “Cape Coast Castle” dungeon capacity captives; “slave dungeon” Ghana; slave castles Ghana dungeons architecture space; slave fort holding capacity captives floor area; barracoon capacity captives space; slavengat Elmina; kasteel Elmina slaven; Fort Elmina slavenhandel kerkers; São Jorge da Mina castelo escravos capacidade; slave trade fort 3D reconstruction laser scanning captives; Gorée Maison des Esclaves capacité captifs; computational archaeology slave trade confinement crowding; slave ship crowding space per captive; slave fort archaeology dungeon density Ghana; Christiansborg castle archaeology slave; Bunce Island slave yard capacity computer reconstruction.

## S11. Written evidence for the number of captives

The best evidence we found is in Postma (1990, p. 238), who writes that the “slave hole or dungeon” could “accommodate 300 slaves, although as many as 400 were often packed into it”. The note cites the company’s records, including minutes of January 1737. Postma’s dissertation (1970, p. 202) gives the same numbers for “the Slave Dungeon (slavengat)” in the castle. The archive sources in the dissertation are WIC vol. 487, p. 35, and NBKG vol. 7, minutes of 27 January 1737, both in the National Archives in The Hague. The key of the 1774 plan gives the same name, “Slaven gat”, to the larger room, in our reading. Delepeleire (2004) writes of the “mannelijke en vrouwelijke ‘slavengaten’”, the male and female slave holes, and cites Postma’s page for 300 to 400 people in them. We therefore take the numbers for both rooms together. Section S6 gives the result if they are for the larger room alone.

[Delepeleire](https://www.ethesis.net/wic/wic_deel_4.htm) studied the castle’s journal and letters for one year, 1715. The slave overseer was expected to record how many people were in the cells, but his records are lost. From the castle’s journal, Delepeleire adds about 190 people sent by the other forts in the first nine months and 200 bought on the Ivory Coast. He concludes that the cells at their peak held “meer dan 300 of 400 slaven”, more than 300 or 400 slaves. The same thesis records the ships that left. The table compares these departures with the arrivals.

| 1715 | Arrivals on record | Departures by ship on record |
| --- | --- | --- |
| January to March | 9 from other Dutch forts | None |
| April to June | 62 from other Dutch forts | 104 on 23 May |
| July to September | 118 from other Dutch forts | 89 on 7 August, 48 later in August, 153 on 30 September |
| Within these nine months, dates not given | About 200 from the Ivory Coast | |
| **Total** | **About 390** | **394** |

In these records about as many people left as arrived. If everyone arrived as early as the record allows and nobody died, the highest point came just before 7 August. The recorded movements then add up to about 285 people more than on 1 January. The number on 1 January and the purchases at Elmina itself are unknown, so we cannot give the peak for 1715.

**The Portuguese period.** Under the Portuguese, captives were brought to the castle by sea and sold there for gold. [Rocha and Wheat (2023)](https://doi.org/10.3989/chdj.2023.016) give nearly 6,000 people on almost 50 voyages from São Tomé and Príncipe between 1515 and 1536, from the work of Vogt and Ballong-Wen-Mewuda. In the years 1518 to 1520 the ships of one contractor carried 70 to 80 people on each voyage. [Guimarães (2011)](https://anpuh.org.br/uploads/anais-simposios/pdf/2019-01/1548855457_1ffef4062929fa1707aa9b1ea021297b.pdf) cites a contract that asked for up to 500 people a year, and shipments every 50 days. At 500 a year, 1,000 people are the arrivals of two years. The highest number is from [Mendes (2004, p. 23)](https://ojs.letras.up.pt/index.php/AfricanaStudia/article/download/7151/6570/23621): 2,060 people entered the castle in ten months, between June 1528 and February 1529, and a small ship came from São Tomé about every six weeks. This is about 200 people a month, or almost 300 on each voyage. At that rate 1,000 people are the arrivals of almost five months without a sale. These studies do not say how many captives were in the castle at one time, or in which rooms. [Ferreira (2010, p. 485)](https://www.scielo.br/j/vh/a/sygWPsc9Q6xRzxQFyJ8xF6m/?lang=pt&format=pdf), who follows Van Dantzig, writes that until 1646 the castle had no special place to keep captives for shipment to the Americas. The rooms on the plan of 1774 belong to the Dutch period.

**The group of 1705.** Postma (1990, p. 238) writes: “In 1705, for example, 95 slaves died out of a group of approximately 650 boarded at Elmina, which is a 15 percent mortality rate.” The sentence is about deaths among waiting captives, and its source is the statements of death that the company’s officers made. “Boarded” can mean lodged at Elmina or put on board there. The page gives no dates and does not say whether the 650 were there at one time.

His [dissertation](https://d.lib.msu.edu/etd/27483) (1970, p. 204) gives the group another number: “In 1705, for example, 95 slaves of a group of 612-2/3 piezas de India died or escaped.” The source there is volume 99 of the company’s papers, pp. 199–205. A *pieza de India* was a unit of trade. A healthy adult counted as one, and a child as a fraction (p. 104). Postma puts the difference between these units and people at about 5 percent (pp. 104 and 181), and 612-2/3 units are then about 643 people. This is close to his later “approximately 650”. We conclude that the 650 were worked out from a trade account. A trade account is usually a total, and two things agree with this. In the three years 1702 to 1704, 1,213 captives were exported from Elmina, about 400 a year ([Delepeleire, 2004](https://www.ethesis.net/wic/wic_deel_1.htm)), so 650 is more than a year of that trade. In 1705 two of the company’s ships took their captives on the Gold Coast (Postma, 1970, table 14), so the group may have left on more than one ship. The sources do not say directly that the 650 were never together. If all 650 were in the two rooms together, they would be more than the 447 who can sit 5 cm apart at the middle size, and fewer than the 702 who can sit in files with bodies touching.

**The day and the night.** An instruction of 5 December 1710 for the supervisor of the captives at Elmina is translated in Postma ([1970](https://d.lib.msu.edu/etd/27483), pp. 270–272). In the morning the gate was opened. Those who went to work were counted and let out, and those who were too weak stayed in the dungeon. In the evening all were counted as they came inside. Women ground millet and cooked it on the Kattenplaats, a part of the castle. Each person received one can of millet a day, eaten in two parts. People with contagious diseases were sent to St. Jago. The instruction is for one year, and we do not know how long it was followed. We use it for the simulation in one way: the rooms were fullest at night.

**Counts and advice.** In April 1748 there were fifty captives in stock at Elmina, in a poor period for the trade (Postma, 1970, p. 168). The same work says that captives bought at the end of a year were often kept for several months (p. 105), and that officials sometimes urged that few be kept when no ship was expected (p. 204, citing a letter of 25 June 1774).

**How many people the trade could keep in the castle.** The average number of people held is the number who arrive in a year, multiplied by the time they wait in years. We assume that everyone who was exported passed through the castle, which gives the highest result. The trade in the first row left from all the company’s forts on the Gold Coast.

| Trade on record | People a year | Average held, if each waited 1 month | 3 months | 6 months | Wait needed for an average of 1,000 |
| --- | --- | --- | --- | --- | --- |
| Gold Coast, 1674–1738: 43,038 people in 65 years ([Delepeleire, 2004](https://www.ethesis.net/wic/wic_deel_4.htm)) | about 660 | 55 | 165 | 330 | about 18 months |
| Elmina, twelve months before October 1771: 1,500 to 1,600 people (Yarak, 1990, in [Herbstein’s notes](https://manuherbstein.com/menu5/elmina.htm)) | about 1,550 | 130 | 390 | 775 | almost 8 months |

These are averages, and the number changed with the arrival of ships and people. The counts of the slave overseer, and Elmina’s own list of captives for 1715, are lost. A short peak can therefore not be excluded from these numbers alone. The three ships that left Elmina for America in 1715 carried 104, 153 and 257 people.

## S12. More on the accounts of the number

The accounts of the number are in section 3.3 of the paper. The pages were read in December 2026.

Two accounts also describe single rooms. A [Dutch travel guide](https://www.afrika.nl/ghana/reisgids/fort-van-elmina/) gives rooms of 10 by 5 m with 150 people in each, or 0.33 m² per person. A [report from a University of Potsdam field trip](https://www.uni-potsdam.de/en/headlines-and-featured-stories/detail/2023-12-18-auf-nach-ghana-tag-67-auf-elmina-castle-in-die-dunkle-vergangenheit) repeats a figure of 400 men in a room of about 30 m², or 0.08 m² per person. That is about 13 people to each square metre, more than the simulation could place.

## S13. Residents of the castle

The castle also housed its garrison and staff. The number of residents changed over time.

| Period | Residents | Number |
| --- | --- | --- |
| 1500s | Portuguese residents, [a limit on their number](https://eve.fcsh.unl.pt/en/places/sao-jorge-da-mina) | 50 to 60 |
| 1645 | Europeans, of whom 69 were the garrison | 85 |
| 1645 | Enslaved people who worked for the company | 84 |
| 1645 | Captives waiting for the crossing | 100 |
| 1682 | White soldiers, with “perhaps as many” Black soldiers | 100, perhaps 200 in all |
| 1736 | Soldiers (142 on the whole coast, in a staff of 244) | 43 |

In 1715 the staff was much smaller. The castle and the nearby fort together had 78 men, of whom 29 were soldiers (Delepeleire, 2004). The numbers for 1736 are from the company’s roster (Postma, 1970, p. 39). The figures for 1645 and 1682 come from Lawrence (1963), as quoted by [Reed (2006)](https://core.ac.uk/download/213814898.pdf) and in [reading notes by Manu Herbstein](https://manuherbstein.com/menu5/elmina.htm). Earlier versions of the paper gave the 84 workers and the 100 captives as one group of 184.

On the 1774 plan, the soldiers’ quarters are directly above the larger place of confinement.

## S14. Checks of the two digital models

The numbers of people do not depend on these models.

#### The castle

The laser scan agrees with our model of the Great Court, the ranges around it, the hall and the warehouse to about 1 m. It also led us to move the round tower by 1.6 m and the eight-sided tower by 1.8 m.

The land around the castle follows the [Shuttle Radar Topography Mission](https://doi.org/10.5067/MEASURES/SRTM/SRTMGL1.003), measured in February 2000 on a grid of about 30 m. We lowered these heights by 15 percent to allow for roofs and trees, which is our estimate, and added small uneven places. They apply fully from 75 m outside the walls. Beside the walls the ground is flat, at a height taken from old views and sections. The heights may be wrong by about 5 m. The shore, the river and the lagoon were traced from a map of 1799 and may be off by about 20 m near the castle and by up to 60 m at the lagoon.

We tested the model with a simulated walk from the entrance. The walk reaches 112 of 113 chosen places. Many of the doors and stairs on the way are imagined.

#### The sculpture

We compared the model of the sculpture with the 11 photographs used to build it, divided into 932 regions, in images 1,200 pixels wide. Most regions line up within 6 pixels. In 156 regions the model was further off. In 245 regions there was too little detail to judge. The backs, undersides and dark interiors are estimates.

The sculpture is a work of art and differs from the building in many places. We kept these differences in the model of the sculpture.

## S15. Figures in the film

| Figure | Part | Source |
| --- | --- | --- |
| Captives, 338 men | Places and body sizes | The simulation with 400 people in both rooms at the middle size. Forty modelled men are used again and again |
| | All men | Delepeleire (2004) places the men’s cells under the large soldiers’ quarters and the women’s cells beside the small inner court |
| | A plain cotton wrap | Isert, letter from Christiansborg near Accra, 1785, on the larger cloth of men on the coast. Quoted in [von Hesse (2023)](https://doi.org/10.1017/S0021853723000294), p. 275, who adds that the cloth was often of coarse cotton |
| | Colours and length of the cloth, and whether captives were given or kept one | No source found |
| | No wounds and no irons | Our choice, out of respect |
| Guards inside the castle, three | Outline of hat, coat and musket | [Print by H. W. Caspari](https://artsandculture.google.com/asset/herschepping-van-de-kees-caspari-hendrik-willem/dQE4GDKjBMqB3w), 1787, a caricature of a Dutch citizen soldier |
| | Musket | [Low Countries, about 1730 to 1740](https://emuseum.colonialwilliamsburg.org/objects/21559/dutch-musket), Colonial Williamsburg 1935-210 |
| | Bayonet | Low Countries, about 1740 to 1760, Colonial Williamsburg 2004-6 |
| | Grey-blue colour, plain coat without a badge, number and posts of the guards | No source found |
| Clerk and company agent | Cut of the coats | [Suit of 1775 to 1785](https://www.rijksmuseum.nl/en/collection/BK-BR-331), Rijksmuseum BK-BR-331. This is formal dress |
| | Work | Delepeleire (2004) on the bookkeeping staff in 1715. The plan of 1774 places the chief bookkeeper’s quarters above the larger room |
| | Colours, the cane, and their meeting in the court | No source found |
| All | Bodies, skin and hair | Made with the open program MakeHuman. The faces are invented |
| Opening | Guns on the walls | The keys of the plans of 1774, which record 76 guns for the castle. The film shows 74. The keys for the service yard and St. Jago are printed in [Delepeleire (2004)](https://www.ethesis.net/wic/wic_bijlagen.htm). Those for the sea batteries are on the sheets [VEL0779E](https://www.atlasofmutualheritage.nl/en/id/1231) and [VEL0779G](https://www.atlasofmutualheritage.nl/en/id/1233) |
| | Flag | The key of 1774 places the flagpole on the round tower. Prints of 1704 to 1747 show a very large flag with three stripes. We found no source that gives the colours of the castle’s flag. Those in the film are our choice |
| | Soldiers on the walls and outside, houses and people outside | Reconstructions. We found no source for their number and places in the 1770s |
| Sound | Sea, footsteps and lock | Recordings from [Freesound](https://freesound.org/) under the CC0 licence, by apintofmild, OBXJohn, Pipe98x, TrygveN and bruno.auzet |
| | Gate | Made by computer |

## References

- *Abstract of the evidence for the abolition of the slave-trade* (1791), [chapter 3](https://en.wikisource.org/wiki/Abstract_of_the_evidence_for_the_abolition_of_the_slave-trade_%281791%29/Chapter_3). Dimensions of the *Brookes* and the space for each person.
- [Act of 1788 regulating the carrying of slaves in British ships](https://worldhistorycommons.org/dolbens-act-1788). World History Commons.
- BINUH (2021). [*« N ap mouri » : rapport sur les conditions de détention en Haïti*](https://binuh.unmissions.org/sites/default/files/2021.06.26_rapport_detention_final.pdf). Human rights service of the United Nations Integrated Office in Haiti, June 2021, p. 9.
- Delepeleire, Y. (2004). *Nederlands Elmina: een socio-economische analyse van de Tweede Westindische Compagnie in West-Afrika in 1715*. Thesis, Ghent University. Sections on [the castle](https://www.ethesis.net/wic/wic_deel_2.htm), [the staff](https://www.ethesis.net/wic/wic_deel_3.htm) and [the trade](https://www.ethesis.net/wic/wic_deel_4.htm).
- Dufour, O., Stapelle, M. and Nicolas, A. (2025). [LEMONS, an open-source platform for generating non-circular, anthropometry-based pedestrian shapes](https://arxiv.org/abs/2508.19865). arXiv 2508.19865.
- Eisenbrand, F., Funke, S., Karrenbauer, A., Reichel, J. and Schömer, E. (2005). [Packing a trunk – now with a twist!](http://graphics.stanford.edu/~sfunke/Papers/SPM05/SPM05.pdf) *ACM Symposium on Solid and Physical Modeling*.
- Ferreira, J. L. (2009). [São Jorge da Mina](https://eve.fcsh.unl.pt/en/places/sao-jorge-da-mina). *Encyclopaedia of Portuguese Expansion*.
- Ferreira, R. (2010). [A primeira partilha da África: decadência e ressurgência do comércio português na Costa do Ouro (ca. 1637–ca. 1700)](https://www.scielo.br/j/vh/a/sygWPsc9Q6xRzxQFyJ8xF6m/?lang=pt&format=pdf). *Varia Historia* 26(44), 479–498.
- Flores Guzmán, R. A. (2013). [The feeding of slave population in the United States, the Caribbean, and Brazil](https://www.scielo.org.mx/pdf/alhe/v20n2/v20n2a1.pdf). *América Latina en la Historia Económica* 20(2), 5–35. Table 3, from Higman (1979).
- Guimarães, C. S. (2011). [O comércio de escravos na África Ocidental e Centro-Ocidental – século XVI](https://anpuh.org.br/uploads/anais-simposios/pdf/2019-01/1548855457_1ffef4062929fa1707aa9b1ea021297b.pdf). *Anais do XXVI Simpósio Nacional de História*, ANPUH, São Paulo.
- Herbstein, M. [Reading notes on Elmina](https://manuherbstein.com/menu5/elmina.htm).
- Hinkle, L. E. and Wolff, H. G. (1956). [Communist interrogation and indoctrination of “enemies of the states”](https://jamanetwork.com/journals/archneurpsyc/fullarticle/652242). *A.M.A. Archives of Neurology and Psychiatry* 76(2), 115–174.
- Human Rights Watch (1995). [Rwanda: The Crisis Continues](https://www.hrw.org/report/1995/04/01/crisis-continues).
- Human Rights Watch (2010). [Unjust and Unhealthy: HIV, TB, and Abuse in Zambian Prisons](https://www.hrw.org/report/2010/04/27/unjust-and-unhealthy/hiv-tb-and-abuse-zambian-prisons).
- International Committee of the Red Cross (2012). [*Water, Sanitation, Hygiene and Habitat in Prisons: Supplementary Guidance*](https://www.icrc.org/en/doc/assets/files/publications/icrc-002-4083.pdf).
- Jeychandran, N. (2014). [PhD dissertation](https://escholarship.org/content/qt8r99s82c/qt8r99s82c.pdf), University of California, Los Angeles, p. 31.
- Joustra, A. and Six, D. (1989). [Elmina](https://bulletin.knob.nl/index.php/knob/article/view/Joustra15). *Bulletin KNOB* 88(6), 15–17. Floor plan of 1987 in figure 2.
- Lawrence, A. W. (1963). *Trade Castles and Forts of West Africa*. Jonathan Cape. Cited from Reed (2006), Herbstein’s notes and Apoh and others (2018).
- Médecins Sans Frontières (2015). [Malawi: Detained for having a dream](https://www.msf.org/malawi-detained-having-dream), 24 July 2015.
- Médecins Sans Frontières (1995). [Report on the prisoners of Gitarama](https://www.msf.fr/sites/default/files/1995-06-01-MSF.pdf), 23 June 1995. In French.
- Mendes, A. de A. (2004). [Portugal e o tráfico de escravos na primeira metade do século XVI](https://ojs.letras.up.pt/index.php/AfricanaStudia/article/download/7151/6570/23621). *Africana Studia* 7, 13–30.
- Oduma, O. and Oluka, S. I. (2017). [Comparative analysis of anthropometric dimensions of male and female agricultural workers in south-eastern Nigeria](https://doi.org/10.4314/njt.v36i1.31). *Nigerian Journal of Technology* 36(1), 261–266.
- Perucchio, R., Tezcan, S. and Sun, J. [The structural function of the Dutch buttressing of the east curtain wall of Elmina Castle](https://pdfs.semanticscholar.org/bc02/48870ce91ef2fae5e106276628a6d28a2b46.pdf). University of Rochester. Floor plan from scans by M. Jarvis.
- Postma, J. M. (1990). *The Dutch in the Atlantic Slave Trade, 1600–1815*. Cambridge University Press, p. 238. Table 10.2 (p. 231) is cited from Delepeleire.
- Reed, A. (2006). [*Gateway to Africa: The Pilgrimage Tourism of Diaspora Africans to Ghana*](https://core.ac.uk/download/213814898.pdf). PhD dissertation, Indiana University.
- Rocha, G. de A. and Wheat, D. (2023). [The uncertain Atlantic: African and European transformations of São Tomé Island c. 1533](https://doi.org/10.3989/chdj.2023.016). *Culture & History Digital Journal* 12(2), e016. The numbers for Elmina are from Vogt (1973) and Ballong-Wen-Mewuda (1993).
- *Stowage of the British slave ship Brookes under the regulated slave trade act of 1788*. Print, [Library of Congress, LCCN 98504459](https://www.loc.gov/item/98504459/). [Transcription](https://www.emersonkent.com/source_documents/slave_ship_brookes.htm).
- Tetteh, S., Bowen-Dodoo, L. and Kwofie, S. K. (2017). [Ergonomics assessment of locally fabricated passenger seats in trotro vehicles in Accra, Ghana](https://doi.org/10.1016/j.jth.2017.06.005). *Journal of Transport & Health* 6, 167–176.
- Trenks, J. F. (1774). [Ground plan of the castle at Elmina](https://www.atlasofmutualheritage.nl/en/id/1227). Nationaal Archief, VEL0779A.
- Von Hesse, H. W. (2023). [“A modest, but peculiar style”: self-fashioning, Atlantic commerce, and the culture of adornment on the urban Gold Coast](https://doi.org/10.1017/S0021853723000294). *The Journal of African History* 64(2), 269–291.
- Zamani Project. [Elmina Castle](https://www.zamaniproject.org/site-ghana-elmina-elmina-castle.html), survey of 2006.
