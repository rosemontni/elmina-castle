# Inside Elmina Castle: A Simulation of the Rooms Where Captives Were Held

## Abstract

To our knowledge, this is the first simulation of how many captives the rooms of Elmina Castle, Ghana, could have held. Popular accounts say that 1,000 enslaved people were held there at one time. We took the two places of confinement named on a Dutch plan of 1774 and placed people of measured body size on their floors. The plan does not show where the larger room ended, so we tested three room sizes: 111, 143 and 246 m². The results apply to these two rooms.

People held for days or weeks need to sit and to sleep, so we counted how many could all sit at the same time. If each person has a place of their own, with 5 cm to the next person, the number is about 350, 450 or 770. If people sit between each other’s legs with their bodies touching, it is about 530, 700 or 1,170. That is as crowded as a prison cell in Zambia where 140 to 150 people shared 32 m². About 200, 260 or 460 could all lie on their side. Of the three room sizes, 1,000 adults could all sit only in the largest, with their bodies touching or no more than about 2 cm apart. The program could place at most about 180 of them lying on their side while the others sat, or about 250 with the women’s room as wide as in a recent scan. On Dutch slave ships about 30 percent of the captives were women and girls. If the same share of 1,000 people were held in the women’s room, those 300 could not all sit there.

We found no historical record for the figure of 1,000 at Elmina. The figure remains unproven. Our search covered online sources, mostly in English and Dutch, and the company’s archives are still to be checked. The best written evidence we found is in Postma’s history of the Dutch slave trade (1990), which gives the capacity of the “slave hole” as 300 and says that up to 400 were often held there. A definitive figure would require work in the archives and a survey on site.

The study began with a sculpture of the castle by the Ghanaian artist Paa Joe.

## 1. Introduction

### 1.1 The question

Many accounts of Elmina Castle say that 1,000 enslaved people were held inside it at one time. We asked two questions.

1. Does the number rest on a historical record?
2. Could the known places of confinement have held that many people, and in what conditions?

To answer the second question we built a simulation of the two rooms. A plan of 1774 names them as places of confinement. The simulation places people of measured body size on their floors and shows how many could lie down, how many could sit and how many would have had to stand. The plan’s key says where the captives were held but does not show where the larger room ended, so we tested several room sizes. Figure 1 shows the middle size. To our knowledge, no earlier study has set the number of captives against the measured floor of the castle.

![Floor plans of the two rooms with 300, 400 and 500 people, spread over the floor. At 300 about two thirds sit and one third lie. At 400 most sit. At 500 most sit and some stand. At 1,000 only the floor area per person is given.](figure-rooms-by-number.svg)

*Figure 1. Simulated floor plans of the two rooms at the middle size, seen from above. Each person has a place of their own. As many as possible lie down or sit, and people stand only where there is no such place to sit. One typical run is shown for each number.*

### 1.2 The sculpture

Paa Joe (Joseph Tetteh-Ashong, born 1947) is a Ghanaian artist known for figurative coffins. His sculpture *Elmina Castle – Elmina (1482 Portugal – 1637 Netherlands – 1872 Britain)* belongs to the [North Carolina Museum of Art](https://learn.ncartmuseum.org/artwork/elmina-castle-elmina-1482-portugal-1637-netherlands-1872-britain/). It is made of wood, enamel and nails, and is about 3.1 m long. The words “The Gate of No Return” are painted in red above its back doors.

We began by making a 3D model of the sculpture. We then studied the building and the people who were held there.

![Digital model of Paa Joe’s sculpture seen from above, with red roofs, white walls and painted paving](sculpture-model.jpg)

*Figure 2. Our digital model of Paa Joe’s sculpture, seen from above. The design is the artist’s.*

### 1.3 The castle

The Portuguese built the castle in 1482, first to protect the trade in gold. It later [became an important centre of the slave trade](https://eve.fcsh.unl.pt/en/places/sao-jorge-da-mina) as well. Dutch forces captured it in August 1637, and it became the [African headquarters of the Dutch West India Company](https://www.historischnieuwsblad.nl/slavenhandel-een-marginale-business/). Britain took it over in 1872. It is now part of a [UNESCO World Heritage Site](https://www.zamaniproject.org/site-ghana-elmina-elmina-castle.html).

### 1.4 Earlier work

[Ye and others (2022)](https://par.nsf.gov/servlets/purl/10353774) turned laser scans of the castle into a model for virtual reality. Their paper does not discuss how the rooms were used or how many people they held.

Studies of dense crowds measure how people stand and move when they are packed together. [Chatagnon, Tordeux and Chraibi (2025)](https://arxiv.org/abs/2505.05826) review this work. Dufour and others (2025) give each person an outline based on body measurements, as we do. These studies are about people on their feet.

Fitting many shapes into a given space is a known problem in computing. [Eisenbrand and others (2005)](http://graphics.stanford.edu/~sfunke/Papers/SPM05/SPM05.pdf) pack boxes into the trunk of a car by allowing only places on a grid, and we use the same idea to check our program (section 3.3). [Gardeyn, Vanden Berghe and Wauters (2025)](https://arxiv.org/abs/2509.13329) describe an open program for packing irregular shapes.

This study brings these subjects together. It takes rooms named on a historical plan, fills them with people of measured size who sit, lie or stand, and compares the result with written records of captives.

## 2. Sources and method

### 2.1 Plans and surveys

We used five sources for the shape of the building.

| Source | Date | Used for |
| --- | --- | --- |
| [Ground plan by J. F. Trenks](https://www.atlasofmutualheritage.nl/en/id/1227), Nationaal Archief VEL0779A | 1774 | Ground-floor rooms and their uses, from a key of 69 places |
| [Laser-scanned floor plan](https://pdfs.semanticscholar.org/bc02/48870ce91ef2fae5e106276628a6d28a2b46.pdf), Universities of Rochester and Ghana | 2017–2018 | Check of positions and room widths |
| Floor plan measured by Joustra and Six, in [*Bulletin KNOB*](https://bulletin.knob.nl/index.php/knob/article/view/Joustra15) (1989) | 1987 | The two rooms in the present building |
| [Zamani Project survey](https://www.zamaniproject.org/site-ghana-elmina-elmina-castle.html) | 2006 | Heights and outside views |
| [OpenStreetMap](https://www.openstreetmap.org/copyright) outline | Present day | Outline and scale |

We laid the 1774 plan over the present outline, and the two scales agree to about 1 percent. We scaled the scanned plan from the length of the Great Court, 52.2 m on the plan of 1774. Two other lengths then serve as a check. The court is 21.9 m wide in the scan and 22.1 m on the plan of 1774. The building measures 59.1 m from the hall to the sea end in the scan and 58.8 m in the present outline.

### 2.2 The two digital models

The first model is a study of the sculpture, made from photographs taken in the museum. The second is a model of the real castle in metres. Each part of the second model is marked as measured, read from an image, or imagined. The appendix gives the checks of both.

![Digital model of the real castle seen from above the entrance, with towers, courts and drawbridge, and the sea behind it](castle-model.jpg)

*Figure 3. Our model of the real castle, seen from above the entrance. The layout follows the plans and surveys. The colours, lettering and ornamental gate follow the sculpture. The stone paving follows photographs of the castle. The land and sea are a simple imagined setting.*

### 2.3 The rooms

The key of the 1774 plan names two places of confinement.

- **The larger room** lies beneath the soldiers’ quarters (number 31) and the chief bookkeeper’s quarters (number 33). We read the entry as “en legt onder No 31 & 33 het Slaven gat daartoe de Poorten onder de Trappen No 30 & 32 gaan”: the slaves’ hole lies beneath 31 and 33 and is reached by the gates under the stairs at 30 and 32. A second reading of the handwriting has “Mans gat”, the men’s hole.
- **The women’s room** (number 53) lies beside a small inner court. It measures 11.1 by 2.0 m on the plan. In the laser scan it is about 3.4 m wide. We do not know which floor the scan shows at this point, so we tested both widths.

A separate study supports the position of both rooms. [Delepeleire (2004)](https://www.ethesis.net/wic/wic_deel_2.htm) places the men’s cells under the large soldiers’ quarters, along the northeast wall. He places the women’s cells beside the small inner court of the governor’s quarters, apart from the men’s.

The rooms were measured twice on a scan of the plan, by two AI tools working independently. The results agree within 0.1 m. Room 31 is 19.2 by 4.6 m, or 88 m². The space of number 33, as far as the next wall, is 26.4 by 5.1 m, or 135 m². For errors in tracing the walls and in the scale we allow 6 and 8 m². The plan draws the quarters above, and we assume that the walls of the room below stand under them.

The key does not give the far end of the larger room. The next entry seems to describe a warehouse beneath numbers 34 to 36, so the room may have ended somewhere under 33. We tested three room sizes, each as one rectangle:

- **Smallest:** beneath 31 only, 19.2 by 4.6 m. This is a test case. It is shorter than the key describes, because it leaves out number 33.
- **Middle:** beneath 31 and on to stair 32, 25.6 by 4.7 m. This is the shortest room that fits the key, which names both quarters and both stairs.
- **Largest:** beneath all of 31 and 33, 45.7 by 4.9 m. This is the longest room that fits the key.

With the women’s room, the floor is 111 m² at the smallest size, 143 m² at the middle size and 246 m² at the largest. These three sizes use the width of the women’s room on the plan, 2.0 m. The scanned width of 3.4 m raises 246 to 262 m².

**The rooms in 1987.** The castle was altered after 1774. It later housed [a school, offices and a police academy](https://escholarship.org/content/qt8r99s82c/qt8r99s82c.pdf), and it was restored in the 1990s. We used the plan of 1774 because it names the rooms where captives were held at a time when the company was still trading in people. As a fourth case we measured the same places on the floor plan of 1987, which is drawn at the level of the court. It gives a larger room of about 28.5 by 4.5 m and a women’s room of about 8.1 by 3.0 m, or 153 m² in all, close to the middle size. The print is small, and lengths are good to about 0.4 m. The laser scan has walls in the same places to within half a metre. In both drawings a thin line may divide the larger room into two parts. The two court stairs of 1774 are gone, and one stair stands in another place.

![Outlines drawn to one scale: the larger room at 19.2 by 4.6 m, 25.6 by 4.7 m and 45.7 by 4.9 m, and the women’s room at 11.1 by 2.0 m or 3.4 m. Below them, the two rooms on the plan of 1987, 28.5 by 4.5 m and 8.1 by 3.0 m](figure-3-rooms.svg)

*Figure 4. The outlines used in the simulation, drawn to one scale. The rooms are not shown in their real positions.*

### 2.4 The simulation

**Bodies.** Each simulated person has their own height, shoulder breadth and chest depth. The mean heights are 163.3 cm for men and 153.9 cm for women. They come from African-born adults recorded in Trinidad in 1813 ([Flores Guzmán, 2013](https://www.scielo.org.mx/pdf/alhe/v20n2/v20n2a1.pdf), table 3, from Higman). We found no body widths from the period, so we took proportions from two modern surveys: 307 bus passengers in [Accra](https://ugspace.ug.edu.gh/bitstreams/6dac15bc-f918-4280-93de-6e6627fe49db/download) (Tetteh and others, 2017) and 600 farm workers in [south-eastern Nigeria](https://ajol.info/index.php/njt/article/view/150251/139825) (Oduma and Oluka, 2017). The two surveys differ in shoulder breadth, and we used the middle value. This gives a mean of 46 cm for men and 43 cm for women. Chest depth is 0.51 of shoulder breadth. We took this ratio from the mean sizes in a recent [crowd model](https://arxiv.org/abs/2508.19865), 25 and 49 cm (Dufour and others, 2025). The distance from buttock to knee is 33 percent of height for men and 31 percent for women. Sizes vary from person to person by the amount found in Accra: the standard deviation is about 4 percent of height for men and 6 percent for women, and 9 percent of shoulder breadth for both. Height is drawn from a normal distribution cut off at two standard deviations. Shoulder breadth follows height, with a second random part of the same kind. Chest depth and the distance from buttock to knee are fixed shares of each person’s breadth and height. People held after a long journey may have been thinner than the people in the modern surveys, and more of them would then fit. People are placed in random order and are not sorted by size.

**Postures.** People stand, sit with the knees drawn up, lie on the side, or lie flat on the back. Each has a rigid outline, shown in Figure 5. A standing person takes the breadth of the shoulders and the depth of the chest. A sitting person takes the breadth of the shoulders and the distance from buttock to knee, and is narrower at the hips and knees. A lying person takes their full height, and on the side the depth of the chest. No body overlaps or squeezes another, and no one sits or lies on another person.

![Body outlines seen from above, drawn to one scale: standing, sitting with the knees drawn up, lying on the side, lying flat on the back, and three people sitting one between the legs of the next](figure-postures.svg)

*Figure 5. The postures from above, at the mean size of the men. The drawn figures stay inside the outlines used in the simulation. On the right, three people sit between each other’s legs, with a gap of 2 cm. Dark: shoulders. Light: hips and legs.*

**A given number of people.** For 300, 400, 500 and 1,000 people, the program lets as many people as possible lie down, half of them on the side and half on the back to show both, while everyone else has room to sit. If all of them lay on the side, more could lie down. If they cannot all sit, as many as possible sit and the others stand. People close to a wall sit with their backs to it, and the others face different directions. The program then spreads everyone over the free floor, typically with about 5 cm between one person and the next. At single points people can be closer, down to 1.1 cm, so these floor plans can seat slightly more people than the count with a fixed gap below. This way of spreading people is our assumption. Men are in the larger room and women in the women’s room, in proportion to the space. Section 3.1 looks at other numbers of women. Each case was run five times with different people. We give the middle value.

**The number who can all sit, each in their own place.** People held for days or weeks have to sit, and to lie down to sleep (section 2.5). Our main result is therefore the most people the program can seat at the same time. Beside it we give the number who can all lie down. For these counts people are in rows, with at least 5 cm between any two of them. The gap is our assumption, and we also give the counts for 2 and 10 cm. Each count was run 20 times, and we give the middle value.

**Sitting between each other’s legs.** People in crowded cells also sit in files, each person between the legs of the one behind (section 2.5). A source of the time describes a similar arrangement on a ship. The note on the print of the *Brookes* says that she had once carried as many as 609 people, by [“stowing one within the distended legs of the other”](https://www.emersonkent.com/source_documents/slave_ship_brookes.htm). The note does not say whether they sat or lay. We simulated sitting in this way as a second posture. Everyone in a file faces the same way, with the knees drawn up and apart. Each person has two outlines, one low and one high.

- **Low:** the hips are a rectangle, 0.81 of the shoulder breadth wide and as deep as the chest. Each leg is a strip 7 percent of height in breadth. It bends out from the hip, passes just outside the hips of the person in front, and ends at the distance from buttock to knee, measured from the person’s own back.
- **High:** the shoulders are an oval of shoulder breadth and chest depth.

Outlines at the same height never overlap, but the legs pass under the shoulders of the person in front. The distance from one back to the next depends on the two people. It is the larger of two lengths: the chest depth of the person behind plus 3 cm for the thighs, or the distance from buttock to knee of the person behind less the chest depth of the person in front. For men of mean size this is 30 cm. A chosen gap is added to the second length, and replaces the 3 cm when it is larger. The first person has their back to the wall. The last has the legs straight ahead, no wider than the hips, and the feet must fit inside the room. No fixed width is set aside for a file. Each file is moved up to the one before it until outlines at the same height touch or reach the chosen gap. Files run along the room or across it, or across it with the last part of the room filled by files along it, and the arrangement that seats the most people is kept. We ran this 20 times with bodies touching, and with gaps of 1, 2 and 5 cm.

**Some lying, the others in files.** For 1,000 people in the largest size we also counted how many could lie on their side while everyone else sits between each other’s legs. One end of a room is given to people lying in rows, and the rest of the floor to files. The program tries every length of the lying part in steps of 25 cm and keeps the one where the most people lie while 1,000 still have a place. We ran this 20 times.

**Several changes at once.** To see what decides whether 1,000 people fit, we changed five things together: the length of the larger room (six lengths from 25.6 to 45.7 m), its width (4.4 and 4.9 m), the width of the women’s room (2.0 and 3.4 m), the gap (none, 2 and 5 cm) and the bodies. The bodies are those of the main results, bodies 10 percent smaller, bodies with the broader shoulders measured in Nigeria, and a group with children. In that group 12 percent of the people in the larger room are boys and 10 percent of those in the women’s room are girls, the shares on Dutch ships (section 3.1). They have 0.81 of adult size, which gives the boys the greatest height at which the Act of 1788 counted a child, 4 feet 4 inches. We ran each combination five times and counted people who sit between each other’s legs.

To test the files we ran them for the cell in Mukobeko prison described in section 2.5, which is 8 by 4 m and held 140 to 150 people.

**The tightest packing.** As a check, we also counted how many people would fit in one posture if their bodies touched, in two ways. In the first, people are placed in rows. In the second, they start at random places and face random directions, and the program pushes them apart. In both, the person with the largest overlap is taken out, again and again, until no outlines overlap. We ran each case 20 times, and we report the arrangement that holds more people. This is the densest arrangement our program found, and a better one may exist. People do not settle like this, and we do not draw it.

**Steps of the program.**

1. Draw random people of the sizes above.
2. For rows, place them side by side in random order, each as close to the last as the outlines and the gap allow. Try rows along the room, across it and in combination, with everyone facing one way or every other person turned round. Keep the arrangement that holds the most people.
3. For a free arrangement, start from random places. In each step, move every overlapping pair apart along the shortest direction by half the overlap each, and turn them slightly. Stop when the largest overlap is below 3 mm, or after a fixed number of steps. If overlap remains, take people out as described and repeat.
4. Test the finished layout at real body size.

The random seed is 1482. The code and all results are in the project repository.

**Checks.** A separate program measured every saved floor plan for overlap. A second simulation was written by another AI tool from a description of the method alone, before it saw our program.

**Assumptions.** The whole floor is free and flat. Doors, steps, buckets, water, irons and uneven walls are left out, and so are paths to move through the room. All of these would lower the numbers. Everyone is an adult in the main results. We also ran the simulation with bodies 10 percent smaller in every direction and with a share of children.

### 2.5 Crowded cells and long standing

**Floor area.** We looked for the floor area for each person in overcrowded prisons.

| Place | Floor for each person | What was reported |
| --- | --- | --- |
| [Rwanda, 1995](https://www.hrw.org/report/1995/04/01/crisis-continues) (Human Rights Watch, from the Red Cross) | In some prisons, 0.17 m² in dormitory buildings and 0.25 m² in open courtyards | Whether the dormitories had bunks is not stated. An elderly prisoner asked for money “to buy the space to sit down” |
| [Mukobeko prison, Zambia, 2010](https://www.hrw.org/report/2010/04/27/unjust-and-unhealthy/hiv-tb-and-abuse-zambian-prisons) (Human Rights Watch) | 0.21 to 0.23 m², from 140 to 150 people in a cell of 8 by 4 m | Locked in from 4 p.m. to 6 a.m. “We must sit, packed in like bags” |
| [Haiti, 2021](https://binuh.unmissions.org/sites/default/files/2021.06.26_rapport_detention_final.pdf), three places of detention (United Nations) | 0.23, 0.26 and 0.31 m² in the most crowded cells | Men were kept in their cells for more than 23 hours a day. A detainee said that someone had to get up so that another could lie down |
| [Maula prison, Malawi, 2015](https://www.msf.org/malawi-detained-having-dream) (Médecins Sans Frontières) | 0.29 m², from 204 people in a cell of 60 m² | People sat in rows for fifteen hours a day, with their heads on their knees |

The floor area alone does not show where people slept. The Haiti report describes bunks in some cells, people squeezed under them, and hammocks made from sheets. In the Zambian prisons, some inmates slept seated or in shifts. One man said: “We sit back against the wall with others in front of us.” This is the second way of sitting in our simulation. Such crowding causes great harm. In Gitarama prison in Rwanda, where each person had less than half a square metre, [902 people died in nine months](https://www.msf.fr/sites/default/files/1995-06-01-MSF.pdf), about one in eight. The prisoners stood on wet and dirty ground, and infected wounds on their feet led to amputations and to deaths from blood poisoning. The Red Cross [recommends at least 3.4 m²](https://www.icrc.org/en/doc/assets/files/publications/icrc-002-4083.pdf) for each person in a shared cell.

**Standing for days.** [Hinkle and Wolff (1956)](https://jamanetwork.com/journals/archneurpsyc/fullarticle/652242) described prisoners who were made to stand during interrogation. They report that after 18 to 24 hours fluid gathers in the legs, the feet and ankles swell to twice their normal circumference, the heart beats faster, and some people faint. Some prisoners stood for several days. In their account, the circulation sooner or later fails, most people become delirious, and the kidneys can stop working. We found no study that counts deaths from standing alone. Standing for days harms people severely, and people held for days or weeks need to sit and to sleep. This is why we count the number who can all sit.

### 2.6 The plan of the slave ship *Brookes*

For comparison we use the plan of the British slave ship *Brookes*, which opponents of the slave trade [first published in 1788](https://understandingslavery.com/artefact/description-of-a-slave-ship-about-1788/) to show its cruelty. The plan follows the space allowed under the Act of 1788 that regulated the trade. Each man had [6 feet by 1 foot 4 inches](https://en.wikisource.org/wiki/Abstract_of_the_evidence_for_the_abolition_of_the_slave-trade_%281791%29/Chapter_3), or 0.74 m². Each woman had 5 feet 10 inches by 1 foot 4 inches, or 0.72 m², each boy had 5 feet by 1 foot 2 inches, or 0.54 m², and each girl had 4 feet 6 inches by 1 foot, or 0.42 m². The print adds that so much space was [seldom allowed](https://www.emersonkent.com/source_documents/slave_ship_brookes.htm). The ship had been measured. Its lower deck was [100 feet long and 25 feet 4 inches wide inside](https://en.wikisource.org/wiki/Abstract_of_the_evidence_for_the_abolition_of_the_slave-trade_%281791%29/Chapter_3), with rooms for men, boys and women and a gun room. Shelves 6 feet wide ran along both sides, so people lay on two levels, with 2 feet 7 inches of height. The [printed plan](https://www.loc.gov/item/98504459/) shows 292 people on the lower deck and 130 on the shelves. The plan gives the space for lying down during a voyage, so it is an indirect comparison for rooms on shore where people waited for a ship.

### 2.7 Written sources

We searched for the number of people in the castle in December 2026, in three steps.

- **Web searches in English and Dutch.** We combined the name of the castle with words such as “1,000 slaves”, “held at one time”, “dungeon capacity”, “duizend slaven”, “slavengat” and “capaciteit”. We opened the reference works, news reports, travel pages and theses among the results that promised a number, and noted the number, whether it meant space or people held, and the source given.
- **Academic papers.** We ran 20 searches in English, Dutch, Portuguese and French in [OpenAlex](https://openalex.org), an index of academic work. We read the titles and abstracts of the first 100 results of each, 979 different works in all.
- **Sources behind the numbers.** Where an account named a source, we followed it as far as we could read it online. For Postma (1990) we read page 238.

Web results change from day to day, so another search may find other pages. We did not read the books by Lawrence and DeCorse listed under further reading, or search the archives.

## 3. Results

### 3.1 How many people could sit or lie down at once

The table gives the most people the program could seat at the same time, and the most it could place lying down. Each number is the middle of 20 runs, with the range in brackets. The range shows only the effect of drawing different people. The size of the rooms matters much more. A better arrangement may exist (section 3.3). The table shows who fits on the floor at one moment. It does not show how long people could bear it.

| Room size | All sit, each in their own place, 5 cm apart | All sit between each other’s legs, bodies touching | All lie on the side, 5 cm apart | All lie flat, 5 cm apart |
| --- | --- | --- | --- | --- |
| Smallest, 111 m² | 351 (349–355) | 534 (531–538) | 204 (202–208) | 115 (113–120) |
| Middle, 143 m² | 447 (444–450) | 702 (699–705) | 264 (261–266) | 153 (150–157) |
| Largest, 246 m² | 768 (766–773) | 1,170 (1,164–1,177) | 456 (454–464) | 267 (263–272) |
| Largest, with the scanned width of the women’s room, 262 m² | 827 (824–832) | 1,253 (1,249–1,262) | 488 (486–495) | 285 (282–290) |
| Plan of 1987, 153 m² | 485 (480–492) | 734 (726–748) | 278 (275–285) | 163 (158–169) |

![Bar chart for five room sizes. Each group has four bars: the number of people who can all sit between each other’s legs, who can all sit 5 cm apart, who can all lie on the side, and who can all lie flat.](figure-capacity.svg)

*Figure 6. The number of people who can all sit, or all lie down, at the same time. The dashed lines mark 400, the number Postma gives as often held, and 1,000.*

Above the number who can all sit, some people have to stand, and they could sit only when others got up. Above the number who can all lie on the side, people could lie down to sleep only in turns.

If the floor area is off by the amounts in section 2.3, the sitting number at 5 cm changes by about 20 at the smallest size and 45 at the largest.

**A prison cell as a test.** For the cell in Mukobeko, with bodies touching, the simulation seats 150 people of the size used for Elmina (147 to 153 in 20 runs) and 134 people of the height measured in Accra in 2017 (130 to 141). The report gives 140 to 150. Sitting between each other’s legs with bodies touching is therefore close to the most crowded sitting we have a report of. With a gap of 5 cm the simulation seats 97 to 109.

**1,000 people.** With 5 cm between people, 1,000 is above the sitting number in every room size. When people sit between each other’s legs, 1,000 can all sit in the largest size, with the women’s room at either width, and with bodies touching or up to about 2 cm apart. In places of their own, 1,000 can all sit only at 262 m², the largest size with the scanned width of the women’s room, and only with bodies touching. They cannot all sit in the smallest and middle sizes, or in the rooms of 1987.

Some of the 1,000 could lie down. The table gives the most who could lie on their side in the largest size while the others sit between each other’s legs. The range over the 20 runs is in brackets.

| Room size | Bodies touching | 2 cm apart |
| --- | --- | --- |
| Largest, 246 m² | 176 (168–191) | 15 (4–23) |
| Largest, with the scanned width of the women’s room, 262 m² | 254 (248–272) | 105 (95–116) |

The other 750 to 985 people would have to sleep sitting up, or wait for a turn to lie down.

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

**Women and men.** The numbers above fill both rooms, so women are only about 10 to 23 percent of the people. On 370 voyages of Dutch slave ships between 1680 and 1739, 61 percent of the captives were men, 27 percent women, 8 percent boys, 3 percent girls and 1 percent infants (Postma, 1990, table 10.2, in [Delepeleire, 2004](https://www.ethesis.net/wic/wic_deel_4.htm)). We do not know the share at the castle, and these voyages are earlier than the plan of 1774. As a scenario, suppose that women and girls were 30 percent of the people there and were all held in the women’s room. That room would then fill up first.

| Women’s room | Women it can seat | People in the castle at that point, if 30 percent are women and girls |
| --- | --- | --- |
| Plan of 1774, 22 m², 5 cm apart | 76 | about 250 |
| Plan of 1774, 22 m², between each other’s legs, touching | 119 | about 400 |
| Scanned width, 38 m², 5 cm apart | 134 | about 450 |
| Scanned width, 38 m², between each other’s legs, touching | 202 | about 670 |
| Plan of 1987, 24 m², 5 cm apart | 87 | about 290 |
| Plan of 1987, 24 m², between each other’s legs, touching | 134 | about 450 |

In this scenario 1,000 people include 300 women and girls. They cannot all sit in the women’s room at any of these widths. In the tightest packing, 232 women can stand in the room at its size on the plan, and 396 at the scanned width.

**What decides whether 1,000 fit.** Figure 7 shows the count when the size of the rooms, the gap and the bodies change together.

![Three charts of the number of people who can sit between each other’s legs against the length of the larger room, for bodies touching, 2 cm apart and 5 cm apart. With both rooms filled, the count passes 1,000 at about 38 metres with bodies touching and 45 metres with 2 cm. With 30 percent women and girls in the women’s room, it stays below 1,000 everywhere.](figure-threshold.svg)

*Figure 7. The number of people who can all sit between each other’s legs, by the length of the larger room. The lines are for the bodies of the main results, a larger room 4.9 m wide and the women’s room 2.0 m wide. The bands cover all the widths and bodies we tested.*

If both rooms are filled as the space allows, the larger room has to be about 38 m long to seat 1,000 with bodies touching, and about 45 m long with a gap of 2 cm. With the scanned width of the women’s room it has to be about 35 and 41 m long. A group with children needs 1 to 2 m less, and bodies 10 percent smaller need about 9 m less. With 5 cm between people, 1,000 fit only with the smaller bodies, the scanned width and a room of 43 m or more. A shorter room also stands for floor that people could not use. If a fifth of the longest room was taken up by doors, steps and buckets, the floor left is that of a room about 37 m long. Smaller bodies alone do not bring the count to 1,000 at the middle size. If 30 percent are women and girls and all of them are in the women’s room, 1,000 people cannot all sit in any combination we tested. The highest count is about 880, with the smaller bodies touching and the scanned width.

**Postma’s figures.** Postma (1990, p. 238) gives 300 as the number the “slave hole” could hold and 400 as the number often packed into it. Delepeleire takes this as the number for the men’s and women’s cells together. In that case everyone can sit 5 cm apart at 300 in every room size, and at 400 in all but the smallest. If “slave hole” means the larger room alone, 300 is slightly above the sitting number at the smallest size (275), and 400 is above it at the middle size (371). Sitting between each other’s legs, 400 people fit in the larger room at every size.

**The gap.** The number depends on the gap between people. With 2 cm, about 900 people can sit in their own places in the largest size, and with 10 cm about 630. Section 3.3 gives all the counts.

### 3.2 The rooms at 300, 400, 500 and 1,000 people

The next table gives the floor for each person and the postures people take in the simulation when as many as possible lie down or sit, each in their own place. When people sit between each other’s legs, fewer have to stand.

| Room size | 300 people | 400 people | 500 people | 1,000 people |
| --- | --- | --- | --- | --- |
| Smallest, 111 m² | 0.37 m² each. 33 lie, 267 sit | 0.28 m² each. 330 sit, 70 stand | 0.22 m² each. 244 sit, 256 stand | 0.11 m² each |
| Middle, 143 m² | 0.48 m² each. 109 lie, 191 sit | 0.36 m² each. 42 lie, 358 sit | 0.29 m² each. 434 sit, 66 stand | 0.14 m² each |
| Largest, 246 m² | 0.82 m² each. 300 lie | 0.62 m² each. 254 lie, 146 sit | 0.49 m² each. 180 lie, 320 sit | 0.25 m² each. 613 sit, 387 stand |
| Largest, with the scanned width of the women’s room, 262 m² | 0.87 m² each. 300 lie | 0.65 m² each. 302 lie, 98 sit | 0.52 m² each. 227 lie, 273 sit | 0.26 m² each. 706 sit, 294 stand |

At 300 people, no one has to stand in any room size, with men and women placed in proportion to the space. At 400, everyone can sit or lie in all but the smallest size. There, 70 people have to stand at any moment. At 500, about half have to stand in the smallest size and 66 in the middle size.

At 1,000 people, the smallest and middle sizes give 0.11 and 0.14 m² for each person. This is less floor than in any of the prisons in section 2.5, and we do not draw it. The largest size gives 0.25 m², which is within the range reported from those prisons. In the simulation about 610 people sit in their own places and 390 stand (585 to 648 sit in five runs). If people sit between each other’s legs, all 1,000 can sit (section 3.1). Figure 8 shows people in their own places.

![Floor plans of the largest room size with 300, 400, 500 and 1,000 people. At 300 all lie down. At 400 and 500 people sit and lie. At 1,000 they fill the floor, sitting and standing.](figure-largest-room.svg)

*Figure 8. Simulated floor plans at the largest room size. The rule for placing people is the same as in Figure 1.*

### 3.3 Checks of the simulation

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

In these files, the gap is kept between a back and the knees behind it, between the feet and the next legs, and between files. Where the thighs pass the back in front, people are closer. If the legs also have to pass outside the shoulders of the person in front, the numbers with bodies touching are 467, 596 and 1,011 for the three main sizes.

In their own places, 1,000 adults can all sit in the touching arrangement we found for the largest size with the scanned width of the women’s room, and not in the arrangement with 2 cm. With bodies 10 percent smaller and a gap of 5 cm, about 540 people can sit at the middle size, 930 at the largest, and 1,000 at the largest with the scanned width.

A separate program written by Codex repeated the counts for people in their own places with a 5 cm gap. It agrees within 1.4 percent for sitting and 3.5 percent for lying flat. For lying on the side it places 4.7 to 5.4 percent more people than ours, so our counts are not the largest possible.

Codex also repeated the count for people who sit between each other’s legs, from the description in section 2.4 and without seeing our program. The table gives the middle of 20 runs with bodies touching.

| Rooms | Ours | Codex |
| --- | --- | --- |
| Smallest, 111 m² | 534 | 554.5 |
| Middle, 143 m² | 702 | 703 |
| Largest, 246 m² | 1,170 | 1,194.5 |
| Largest, with the scanned width of the women’s room, 262 m² | 1,253 | 1,278 |
| Plan of 1987, 153 m² | 734 | 749.5 |
| Cell in Mukobeko, 32 m² | 150 | 152 |

The second program seats up to 4 percent more people than ours. In both programs, 1,000 people in files can all sit only in the largest size.

**A second program.** The second simulation used its own values where our description was incomplete, for example for the spread of body sizes. The table gives the tightest packing from both programs, ours first. The standing numbers are for this comparison only.

| Room size | Standing | Sitting | Lying on the side | Lying flat |
| --- | --- | --- | --- | --- |
| Smallest, 111 m² | 1,025 and 1,033 | 443 and 393 | 271 and 272 | 144 and 133 |
| Middle, 143 m² | 1,313 and 1,341 | 573 and 521 | 346 and 355 | 187 and 176 |
| Largest, 246 m² | 2,248 and 2,339 | 968 and 875 | 597 and 612 | 326 and 300 |

The two programs differ by at most 4.1 percent for standing people and 2.6 percent for people lying on the side. For sitting, the second program places 9 to 11 percent fewer. It treats a sitting person as a full rectangle in both comparisons, and ours is narrower at the hips and knees. With a 5 cm gap this difference almost disappears, because our rows leave slightly more than 5 cm between people at most points. For lying flat it places 6 to 8 percent fewer.

**Overlap.** In the files of people who sit between each other’s legs, no outlines at the same height overlap in any run. For the other layouts, the separate check found no overlap in any of the floor plans with 300 to 1,000 people. In the tightest packings, five pairs of bodies overlap by up to about 0.5 mm in the saved files, because positions are saved to the nearest millimetre. We tested 76 packings of single rooms at full precision and found no overlap. In the floor plans, the typical distance to the nearest person is about 5 cm, and the smallest is 1.1 cm. The typical distance is 6 cm for 300 people at 246 m² and 9 cm at 262 m².

**Small rooms with a known best answer.** In a very small room a computer can find the best possible packing, if people may be placed only at the points of a grid and turn by quarter turns (method after Eisenbrand and others, 2005). We did this for men of mean size with bodies touching, on a grid of 5 cm, and ran our program in the same rooms.

| Posture | Room | Ours | Best on the grid |
| --- | --- | --- | --- |
| Sitting in their own places | 1.5 by 1.0 m | 5 | 5 |
| Sitting in their own places | 1.5 by 1.5 m | 8 | 8 |
| Sitting in their own places | 2.0 by 1.5 m | 11 | 11 |
| Lying on the side | 2.0 by 1.0 m | 4 | 4 |
| Between each other’s legs | 1.5 by 1.0 m | 4 | 6 |
| Between each other’s legs | 2.0 by 1.0 m | 6 | 8 |

For people between each other’s legs, the best answer seats two more in these very small rooms, because our program keeps to straight files. We also tried two larger rooms on a coarser grid of 10 cm, where the computer could only give an upper limit in the time allowed. In a room of 3.0 by 2.0 m ours seats 27, and no more than 25 fit on that grid. In a room of 4.0 by 1.8 m ours seats 30, and the limit is 34. The counts for files in the real rooms could therefore be somewhat higher than ours. To seat 1,000 at the middle size, they would have to be over 40 percent higher.

**Room for improvement.** At the largest size, the outlines of the 968 people who sit in their own places with bodies touching cover 79 percent of the floor. If the floor were covered completely by outlines of the same average size, it would hold about 1,230.

**Body size.** The table gives the tightest packing at the middle room size.

| Bodies | Sitting | Lying on the side | Lying flat |
| --- | --- | --- | --- |
| Middle value, used above | 573 | 346 | 187 |
| Shoulder breadth from Accra | 610 | 367 | 199 |
| Shoulder breadth from Nigeria | 544 | 327 | 177 |
| Middle value, 10 percent smaller | 700 | 428 | 234 |

**Standing crowds.** We also tested the program with the body sizes of a published crowd model, 49 by 25 cm on average. That model reaches 7.2 people to the square metre when packed at random (Dufour and others, 2025). Ours reaches 8.0, because it keeps moving people until the gaps are closed. The same paper reports that real crowds sometimes exceed 8.

### 3.4 Space per person beside the *Brookes*

![Rectangles drawn to one scale. The top row shows the space for a man, a woman and a boy on the Brookes, with body outlines. The lower rows show the floor for each person at Elmina at 300, 400, 500 and 1,000 people.](figure-brookes.svg)

*Figure 9. Space per person on the plan of the Brookes and in the rooms at Elmina, drawn to one scale. The man and the woman have the mean size used in the simulation. The boy is 4 feet 4 inches (1.32 m) tall, the greatest height at which the [Act of 1788](https://worldhistorycommons.org/dolbens-act-1788) counted a captive as a child, and we gave him the proportions of the man. The shoulders of all three are wider than the space the plan allowed.*

If the floor is divided equally, 400 people have 0.36 m² each at the middle room size and 0.62 m² at the largest. Both are less than the 0.74 m² that the *Brookes* plan allowed for one man. Of the numbers we tested at the three main room sizes, only 300 people at the largest size, with 0.82 m² each, have more floor than the plan allowed for a man.

![Four plans at one scale, seen from above. The lower deck of the Brookes with people lying in rows in the rooms for men, boys and women and in the gun room. The shelves along both sides with one row each. The two rooms at Elmina with 400 people, most of them sitting. The same two rooms with 177 people lying in rows.](figure-ship-and-rooms.svg)

*Figure 10. The lower deck of the Brookes and the two rooms at Elmina at the middle size, drawn to one scale. The sizes of the ship’s rooms are from the text of 1791. The numbers of people, the order of the rooms and the way people lie follow the printed plan. The drawing is simplified: the rooms are rectangles, the gun room has two rows where the print has three, and the few people who lie lengthwise on the print are left out. With the space the plan allows, it holds 289 people on the deck and 132 on the shelves. People are drawn no wider than that space.*

Figure 10 compares the plan of the ship with the rooms. The plan shows 422 people on two levels, over 214 m² of deck, or 0.51 m² of deck for each person. In the simulation of Elmina, 400 people at the middle size have 0.36 m² each, all on one level, and most of them have to sit. If everyone lay on the floor with the space allowed on the plan, the two rooms would hold about 140 people at the smallest size, 180 at the middle and 320 at the largest. At the plan’s 0.51 m² of deck for each person, they would hold about 220, 280 and 490. We do not know of any shelves in the rooms at Elmina.

The print shows the ship as the Act of 1788 regulated it, with 454 people allowed. Its note says that she had earlier carried as many as 609, by placing people between each other’s legs. Our second way of sitting (section 3.1) tests how many people the rooms at Elmina could seat in a similar arrangement. We found no record that people were placed like this in the castle.

### 3.5 Written evidence for the number of captives

The best evidence we found is in Postma (1990, p. 238), who writes that the “slave hole or dungeon” could “accommodate 300 slaves, although as many as 400 were often packed into it”. The note cites the company’s records, including minutes of January 1737. We read this as a description of Elmina, as Delepeleire (2004) does. The key of the 1774 plan gives the same name, “Slaven gat”, in our reading.

[Delepeleire](https://www.ethesis.net/wic/wic_deel_4.htm) studied the castle’s journal and letters for one year, 1715. The slave overseer was expected to record how many people were in the cells, but his records are lost. From the castle’s journal, Delepeleire adds about 190 people sent by the other forts in the first nine months and 200 bought on the Ivory Coast. He concludes that the cells at their peak held “meer dan 300 of 400 slaven”, more than 300 or 400 slaves. The same thesis records the ships that left. The table compares these departures with the arrivals.

| 1715 | Arrivals on record | Departures by ship on record |
| --- | --- | --- |
| January to March | 9 from other Dutch forts | None |
| April to June | 62 from other Dutch forts | 104 on 23 May |
| July to September | 118 from other Dutch forts | 89 on 7 August, 48 later in August, 153 on 30 September |
| Within these nine months, dates not given | About 200 from the Ivory Coast | |
| **Total** | **About 390** | **394** |

In these records about as many people left as arrived. If everyone arrived as early as the record allows and nobody died, the highest point came just before 7 August. The recorded movements then add up to about 285 people more than on 1 January. The number on 1 January and the purchases at Elmina itself are unknown, so we cannot give the peak for 1715.

### 3.6 Where the number 1,000 appears

We found 1,000 in news reports, travel pages and community websites. One report repeats a tour guide. None of them names a historical document. Some describe the space available and others the number of people held. Other accounts give very different numbers.

| Account | Captives at one time | Source it gives |
| --- | --- | --- |
| [Bosman, *Historisch Nieuwsblad*](https://www.historischnieuwsblad.nl/slavenhandel-een-marginale-business/) | Up to 500 at certain times | None. Says the number is hard to establish |
| [Ghana News Agency](https://gna.org.gh/2026/01/beyond-the-walls-how-elmina-castle-mirrors-past-brutality-present-responsibility/) | 150 to 200 men, over 100 women | None |
| [PBS](https://www.pbs.org/wonders/Episodes/Epi3/elmina.htm) | Up to 200 in each cell | None |
| [Public Agenda](https://www.publicagendagh.com/never-forget-the-history-of-elmina-castle/) | Space for 1,000: 600 men and 400 women | None |
| [Scripps News](https://www.scrippsnews.com/world/africa/ghana-s-elmina-castle-shows-horrors-of-slave-trade) | 1,000 | None |
| [Planet Janet Travels](https://www.planetjanettravels.com/ghana-historic-slave-forts-visit-to-elmina-st-george-castle/) | Over 1,000 | A local guide |
| [Global Shapers, Cape Coast](https://ccshapers.org/discover-central-region-issue-6-elmina-castle/) | More than 1,000, in a space for about 200 | None |
| [Ancient History Sites](https://www.ancient-history-sites.com/sites/elmina-castle/) | Space for 1,500: 1,000 men and 500 women | None |
| [History Hit](https://www.historyhit.com/locations/elmina-castle/) | Up to 1,500 | None |

The number also appears in a historical text about another castle. Barbot (1732) wrote of the slave dungeon at Cape Coast Castle that “it will conveniently contain a thousand blacks” (quoted from Lawrence in [Apoh, Anquandah and Amenyo-Xa, 2018](https://ugspace.ug.edu.gh/bitstreams/c992b564-9c5e-485b-9186-44b749ede1b8/download), p. 120). A [travel page](https://theculturetrip.com/africa/ghana/articles/ghana-s-slave-castles-the-shocking-story-of-the-ghanaian-cape-coast) gives 1,000 men and 500 women for Cape Coast Castle, the same numbers that another page in the table gives for Elmina. Numbers may have passed from one castle to the other, but we found no document that shows this.

Two accounts also describe single rooms. A [Dutch travel guide](https://www.afrika.nl/ghana/reisgids/fort-van-elmina/) gives rooms of 10 by 5 m with 150 people in each, or 0.33 m² per person. A [report from a University of Potsdam field trip](https://www.uni-potsdam.de/en/headlines-and-featured-stories/detail/2023-12-18-auf-nach-ghana-tag-67-auf-elmina-castle-in-die-dunkle-vergangenheit) repeats a figure of 400 men in a room of about 30 m², or 0.08 m² per person. That is about 13 people to each square metre, more than the simulation could place.

### 3.7 Residents of the castle

The castle also housed its garrison and staff. The number of residents changed over time.

| Period | Residents | Number |
| --- | --- | --- |
| 1500s | Portuguese residents, [a limit on their number](https://eve.fcsh.unl.pt/en/places/sao-jorge-da-mina) | 50 to 60 |
| 1645 | Europeans, of whom 69 were the garrison | 85 |
| 1645 | Enslaved people who worked for the company | 84 |
| 1645 | Captives waiting for the crossing | 100 |
| 1682 | White soldiers, with “perhaps as many” Black soldiers | 100, perhaps 200 in all |

In 1715 the staff was much smaller. The castle and the nearby fort together had 78 men, of whom 29 were soldiers (Delepeleire, 2004). The figures for 1645 and 1682 come from Lawrence (1963), as quoted in [reading notes by Manu Herbstein](https://manuherbstein.com/menu5/elmina.htm). The division of the 184 enslaved people of 1645 follows Lawrence as cited by [Reed (2006)](https://core.ac.uk/download/213814898.pdf).

*Correction, 29 December 2026: an earlier copy of version 1.2 counted all 184 as people who worked for the castle. The PDF of version 1.2 still has the old row.*

On the 1774 plan, the soldiers’ quarters are directly above the larger place of confinement.

## 4. Discussion

### 4.1 What the simulation shows

The results apply to the two rooms named on the plan of 1774. At 300 people, everyone can sit in every room size, and at 400 everyone can sit in the middle and largest sizes, each in their own place. In the middle size only about 260 people can lie down at once, so 400 people held for weeks would have had to take turns to lie down and sleep.

Of the three sizes we tested, 1,000 people can all sit only in the largest, with bodies touching or up to about 2 cm apart. That is about as close as in the cell in Zambia. The program could place about 180 of them lying on their side while the others sat, or about 250 with the scanned width of the women’s room, so most people would have had to sleep sitting up or in turns. The larger room would need to be at least about 35 m long for adults of the size we used, and about 38 m with the women’s room as wide as on the plan. Whether it was that long is not known, because the plan does not show where it ended. In the smallest and middle sizes, each person would have had less floor than in any of the prisons we found reports on, and some would have had to stand. With the share of women and girls recorded on Dutch ships, a group of 1,000 would include 300 of them. They could not all sit in the women’s room at any width we tested.

The number of people actually held in the rooms has to come from written records. The evidence we found gives 300 as the number the “slave hole” could hold and 400 as the number often held.

The popular figure of 1,000 is about the whole castle, and it comes without a date. The footprint of the castle is [over 8,000 m²](https://par.nsf.gov/servlets/purl/10353774), and it had many stores. For 1,000 people to sit 5 cm apart, about 180 m² of other floor would be needed beside the two rooms at the middle size, and about 75 m² at the largest. With people between each other’s legs, about 60 m² would be enough at the middle size. We found no record that other rooms were used in this way.

### 4.2 People also waited on ships

In 1715 the trade at Elmina was irregular. The company bought many people only when a ship was waiting. In November the head of the castle [ordered the other forts to stop buying](https://www.ethesis.net/wic/wic_deel_4.htm), because no other ship was available. He feared that long confinement in the cells would make the captives ill, and he described this as a loss to the company.

Postma (1990, p. 238) reports the same concern from another company director. Captives who waited long were at great risk of dying, and feeding them was costly. Postma adds that people at Elmina were put to work while they waited, and that some were taken on board before a ship was ready to leave. In 1705, 95 people died out of a group of about 650 who boarded at Elmina.

Captives did not always wait in the castle until a full ship was ready. The Dutch ship *Leusden* lay on the coast from May to November 1737 and took people on board in stages. She left Elmina with about 700. Some had already spent [more than three months in the hold](https://pure.uva.nl/ws/files/1369555/97466_11.pdf). The size of a ship’s load therefore does not tell us how many people the castle held.

Earlier voyages of the same ship show that the supply varied. In 1724 she arrived when captives at Elmina were very scarce. In November 1725 she left with 747 people. For the voyage of 1722, [Balai](https://pure.uva.nl/ws/files/1369553/97465_10.pdf) states that no data are known on how many people died while they waited in the castle.

### 4.3 Water

Water was also limited. In 1715 the castle [rarely had enough in store](https://www.ethesis.net/wic/wic_deel_2.htm) to supply the Company’s ships. This would have made it harder to hold a very large number of people for long.

### 4.4 Limits

The written evidence, the plan and the scan come from different years, and the rooms may have changed between them. The larger room is measured from the quarters above it. Postma’s “slave hole” may not be the same space as our two rooms. We worked from published studies and did not consult the company’s archives. The body proportions are modern. AI tools read the Dutch key of the plan. No historian, archaeologist or architect has reviewed the work.

### 4.5 Next steps

Further work should include a check of the company records that Postma cites, a study of the castle’s journals for the busiest years, an expert reading of the 1774 key, a published copy of the plan with our outlines drawn on it, earlier plans of the castle, and a direct measurement of the two rooms. Ghanaian historians and the guides at the castle could also help to trace where the number 1,000 came from.

## 5. Conclusion

This study simulates the rooms of confinement at Elmina Castle with people of measured body size, to our knowledge for the first time. In the two rooms on the plan of 1774, about 350, 450 or 770 adults could all sit at the same time with 5 cm between them, depending on the size of the larger room. Sitting between each other’s legs with bodies touching, about 530, 700 or 1,170 could. All of 1,000 people could sit only in the largest of the three sizes, with their bodies touching or nearly touching, and most of them would have had no room to lie down. If 300 of the 1,000 were women and girls, as on Dutch ships, they could not all sit in the women’s room, at its width on the plan or in the scan. The simulation covers these two rooms and does not test whether other parts of the castle were used.

In a search of online sources, mostly in English and Dutch, we found no historical record that 1,000 people were held at Elmina at one time. The claim remains unproven. Postma gives the capacity of the “slave hole” as 300 and says that up to 400 were often held there. The simulation can be run again if the archives or a survey on site give better measurements.

## Appendix: checks of the two digital models

The numbers of people do not depend on these models.

### The castle

The laser scan agrees with our model of the Great Court, the ranges around it, the hall and the warehouse to about 1 m. It also led us to move the round tower by 1.6 m and the eight-sided tower by 1.8 m.

We tested the model with a simulated walk from the entrance. The walk reaches 112 of 113 chosen places. Many of the doors and stairs on the way are imagined.

### The sculpture

We compared the model of the sculpture with the 11 photographs used to build it, divided into 932 regions, in images 1,200 pixels wide. Most regions line up within 6 pixels. In 156 regions the model was further off. In 245 regions there was too little detail to judge. The backs, undersides and dark interiors are estimates.

The sculpture is a work of art and differs from the building in many places. We kept these differences in the model of the sculpture.

## Data and credits

**How to cite.** Lagostim Gomes et al. (2026). *Inside Elmina Castle: A Simulation of the Rooms Where Captives Were Held*. Version 1.2, 29 December 2026. https://rosemontni.github.io/elmina-castle/

The simulation, its results, the models and the measurements are in the [project repository](https://github.com/rosemontni/elmina-castle) and can be explored on the [project site](https://rosemontni.github.io/elmina-castle/). It is an independent study and is not endorsed by Paa Joe or the museum.

**Contributions and tools.** Lagostim Gomes conceived the study, posed its central question, photographed the sculpture, and decided what to investigate, what to include and how to present it, guiding each revision of the models, the paper and the site. The work was carried out with AI tools: Claude for literature search, interpreting Dutch sources, measurement, 3D modelling and drafting, and for coordinating the other tools and bringing their findings together; Codex and Antigravity for building and checking the models, and Codex for measuring the rooms and simulating them a second time; Gemini for finding sources; and the [Stanford Agentic Reviewer](https://paperreview.ai/) and [SAI](https://sai.science) for comments on drafts.

**Licence.** Our own text, figures and code are under the Apache License 2.0. The licence does not cover the design of Paa Joe’s sculpture, or the plans, surveys and data of others.

## References

- *Abstract of the evidence for the abolition of the slave-trade* (1791), [chapter 3](https://en.wikisource.org/wiki/Abstract_of_the_evidence_for_the_abolition_of_the_slave-trade_%281791%29/Chapter_3). Dimensions of the *Brookes* and the space for each person.
- [Act of 1788 regulating the carrying of slaves in British ships](https://worldhistorycommons.org/dolbens-act-1788). World History Commons.
- Apoh, W., Anquandah, J. and Amenyo-Xa, S. (2018). [Shit, blood, artifacts, and tears: interrogating visitor perceptions and archaeological residues at Ghana’s Cape Coast Castle slave dungeon](https://ugspace.ug.edu.gh/bitstreams/c992b564-9c5e-485b-9186-44b749ede1b8/download). *Journal of African Diaspora Archaeology and Heritage* 7(2), 105–130.
- Balai, L. W. (2011). *Het slavenschip Leusden*, [part 5](https://pure.uva.nl/ws/files/1369555/97466_11.pdf). PhD thesis, University of Amsterdam. Also the chapter on the ship’s earlier voyages.
- BINUH (2021). [*« N ap mouri » : rapport sur les conditions de détention en Haïti*](https://binuh.unmissions.org/sites/default/files/2021.06.26_rapport_detention_final.pdf). Human rights service of the United Nations Integrated Office in Haiti, June 2021, p. 9.
- Bosman, M. (2013). [Slavenhandel: een marginale business](https://www.historischnieuwsblad.nl/slavenhandel-een-marginale-business/). *Historisch Nieuwsblad*.
- Delepeleire, Y. (2004). *Nederlands Elmina: een socio-economische analyse van de Tweede Westindische Compagnie in West-Afrika in 1715*. Thesis, Ghent University. Sections on [the castle](https://www.ethesis.net/wic/wic_deel_2.htm), [the staff](https://www.ethesis.net/wic/wic_deel_3.htm) and [the trade](https://www.ethesis.net/wic/wic_deel_4.htm).
- *Stowage of the British slave ship Brookes under the regulated slave trade act of 1788*. Print, [Library of Congress, LCCN 98504459](https://www.loc.gov/item/98504459/). Its text is also [transcribed online](https://www.emersonkent.com/source_documents/slave_ship_brookes.htm).
- Chatagnon, T., Tordeux, A. and Chraibi, M. (2025). [Exploring dense crowd dynamics: state of the art and emerging paradigms](https://arxiv.org/abs/2505.05826). arXiv 2505.05826.
- Dufour, O., Stapelle, M. and Nicolas, A. (2025). [LEMONS, an open-source platform for generating non-circular, anthropometry-based pedestrian shapes](https://arxiv.org/abs/2508.19865). arXiv 2508.19865.
- Eisenbrand, F., Funke, S., Karrenbauer, A., Reichel, J. and Schömer, E. (2005). [Packing a trunk – now with a twist!](http://graphics.stanford.edu/~sfunke/Papers/SPM05/SPM05.pdf) *ACM Symposium on Solid and Physical Modeling*.
- Ferreira, J. L. (2009). [São Jorge da Mina](https://eve.fcsh.unl.pt/en/places/sao-jorge-da-mina). *Encyclopaedia of Portuguese Expansion*.
- Flores Guzmán, R. A. (2013). [The feeding of slave population in the United States, the Caribbean, and Brazil](https://www.scielo.org.mx/pdf/alhe/v20n2/v20n2a1.pdf). *América Latina en la Historia Económica* 20(2), 5–35. Table 3, from Higman (1979).
- Gardeyn, J., Vanden Berghe, G. and Wauters, T. (2025). [An open-source heuristic to reboot 2D nesting research](https://arxiv.org/abs/2509.13329). arXiv 2509.13329.
- Herbstein, M. [Reading notes on Elmina](https://manuherbstein.com/menu5/elmina.htm).
- Hinkle, L. E. and Wolff, H. G. (1956). [Communist interrogation and indoctrination of “enemies of the states”](https://jamanetwork.com/journals/archneurpsyc/fullarticle/652242). *A.M.A. Archives of Neurology and Psychiatry* 76(2), 115–174.
- Human Rights Watch (1995). [Rwanda: The Crisis Continues](https://www.hrw.org/report/1995/04/01/crisis-continues).
- Human Rights Watch (2010). [Unjust and Unhealthy: HIV, TB, and Abuse in Zambian Prisons](https://www.hrw.org/report/2010/04/27/unjust-and-unhealthy/hiv-tb-and-abuse-zambian-prisons).
- International Committee of the Red Cross (2012). [*Water, Sanitation, Hygiene and Habitat in Prisons: Supplementary Guidance*](https://www.icrc.org/en/doc/assets/files/publications/icrc-002-4083.pdf).
- Jeychandran, N. (2014). [PhD dissertation](https://escholarship.org/content/qt8r99s82c/qt8r99s82c.pdf), University of California, Los Angeles, p. 31.
- Joustra, A. and Six, D. (1989). [Elmina](https://bulletin.knob.nl/index.php/knob/article/view/Joustra15). *Bulletin KNOB* 88(6), 15–17. Floor plan of 1987 in figure 2.
- Médecins Sans Frontières (1995). [Report on the prisoners of Gitarama](https://www.msf.fr/sites/default/files/1995-06-01-MSF.pdf), 23 June 1995. In French.
- Médecins Sans Frontières (2015). [Malawi: Detained for having a dream](https://www.msf.org/malawi-detained-having-dream), 24 July 2015.
- North Carolina Museum of Art. [*Elmina Castle – Elmina*](https://learn.ncartmuseum.org/artwork/elmina-castle-elmina-1482-portugal-1637-netherlands-1872-britain/), object 2021.13.
- Oduma, O. and Oluka, S. I. (2017). [Comparative analysis of anthropometric dimensions of male and female agricultural workers in south-eastern Nigeria](https://ajol.info/index.php/njt/article/view/150251/139825). *Nigerian Journal of Technology* 36(1), 261–266.
- Perucchio, R., Tezcan, S. and Sun, J. [The structural function of the Dutch buttressing of the east curtain wall of Elmina Castle](https://pdfs.semanticscholar.org/bc02/48870ce91ef2fae5e106276628a6d28a2b46.pdf). University of Rochester. Floor plan from scans by M. Jarvis.
- Postma, J. M. (1990). *The Dutch in the Atlantic Slave Trade, 1600–1815*. Cambridge University Press, p. 238. Table 10.2 (p. 231) is cited from Delepeleire.
- Tetteh, S., Bowen-Dodoo, L. and Kwofie, S. K. (2017). [Ergonomics assessment of locally fabricated passenger seats in trotro vehicles in Accra, Ghana](https://ugspace.ug.edu.gh/bitstreams/6dac15bc-f918-4280-93de-6e6627fe49db/download). *Journal of Transport & Health* 6, 167–176.
- Trenks, J. F. (1774). [Ground plan of the castle at Elmina](https://www.atlasofmutualheritage.nl/en/id/1227). Nationaal Archief, VEL0779A.
- Ye, S., Wu, T., Jarvis, M. and Zhu, Y. (2022). [Digital reconstruction of Elmina Castle for mobile virtual reality](https://par.nsf.gov/servlets/purl/10353774). *IS&T Electronic Imaging*.
- Zamani Project. [Elmina Castle](https://www.zamaniproject.org/site-ghana-elmina-elmina-castle.html), survey of 2006.

The popular accounts are linked in section 3.6.

### Further reading

- DeCorse, C. R. (2001). *An Archaeology of Elmina*. Smithsonian Institution Press.
- Lawrence, A. W. (1963). *Trade Castles and Forts of West Africa*. Jonathan Cape.
