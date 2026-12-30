# Independent check of seated files with bodies touching

I used the written method in section 2.4 of version 1.1 of the paper and the room dimensions only. Run `python simulation/second-program/between-the-legs.py` with assertions enabled. For each of 20 draws I took the better file direction for each room and added the two room counts before computing the median. Half units average the two central integer counts. Differences are independent median minus supplied result.

| Case | Larger room + women’s room (m) | Median | Low | High | Supplied | Difference |
|---|---|---:|---:|---:|---:|---:|
| Smallest | 19.2 × 4.6 + 11.1 × 2.0 | 554.5 | 535 | 556 | 534 | +20.5 |
| Middle | 25.6 × 4.7 + 11.1 × 2.0 | 703 | 701 | 705 | 702 | +1 |
| Largest, plan width | 45.7 × 4.9 + 11.1 × 2.0 | 1,194.5 | 1,193 | 1,196 | 1,170 | +24.5 |
| Largest, scanned width | 45.7 × 4.9 + 11.1 × 3.4 | 1,278 | 1,276 | 1,279 | 1,253 | +25 |
| 1987 | 28.5 × 4.5 + 8.1 × 3.0 | 749.5 | 735 | 793 | 734 | +15.5 |
| Mukobeko, men only | 8 × 4 | 152 | 150 | 154 | 150 | +2 |

The middle and cell reference counts fall within the observed ranges. The smallest and 1987 counts fall one below the observed minima. All six medians are within 3.84% of their references. Both calculations exceed 1,000 only for the longest room, at either women’s room width. A feasible arrangement in this model does not establish historical occupancy or a maximum.

## Largest case and room labels

The paper agrees with the site’s rooms.small, middle, large and large_scan. Neither 1987 nor the cell is in rooms, so I used the paper’s dimensions. Claude clarified the two reference counts on 29 December at 04:30 UTC. The original comparison paired the scanned width with the plan-width reference. Matching widths gives differences of 2.09% for large and 2.00% for large_scan.

Changing only the width from 2.0 to 3.4 m added 82–84 people per paired run (median 83). The two reference counts also differ by 83. The difference of the independent medians is 83.5 because the median of paired differences need not equal the difference of medians. Separate medians were 1,080 men, 198 women at 3.4 m and 114 at 2.0 m.

## What the written method leaves open

- Heights and shoulder breadths use the paper’s means. I rejected standard normal draws outside ±2 before scaling. Relative breadth variation equals relative height variation plus an independent term with pre-truncation SD √(0.09² − height CV²). Seed 1482 plus twice the trial index and a sex offset. I reused each unsorted stream across layouts. The paper does not specify covariance, truncation mechanics or stream splitting.
- I used two levels. Shoulders occupy breadth × chest depth. Below, a central hip block joins two forward strips through a 2 cm transverse band inside the seat depth. Each strip is 7% of height wide. I assumed hips 75% of shoulder width. The legs spread to flank the next hips, using the sitter’s own hips for the last opening. Full depth is buttock to knee. The 2 cm band is material in the approximation, not a gap.
- Base spacing is 30 cm × height / 1.633. Increase it if needed for chest depth or to clear the next transverse band. This gives exactly 30 cm for mean men. Each straight file reserves the widest shoulder or leg envelope, allowing for both own and next hip widths. I fill a file before starting the next, keep the full last knee extent inside the room and compare the two uniform directions. No staggering, mixed directions, wall margin, sorting, or skipping wider people. An independent rectangle sweep verified bounds and no positive-area intersection within each level for both directions.
- Files enter or leave as whole units. Small changes in width or pitch can change a count sharply. The same 20 draws gave these medians when changing one assumption at a time.

| Alternative | Smallest | Middle | Largest, 2.0 m | Largest, 3.4 m | 1987 | Cell |
|---|---:|---:|---:|---:|---:|---:|
| Hip width 70% of shoulders | 555 | 712 | 1,240 | 1,334 | 794 | 156 |
| Hip width 80% of shoulders | 520 | 667.5 | 1,172 | 1,250.5 | 721 | 151 |
| Fixed 30 cm base spacing for both sexes | 551 | 698 | 1,190 | 1,260 | 747 | 150 |

With hip width at 80% of shoulder breadth, both long-room references fall within the 20-run ranges (1,170–1,175 and 1,246–1,256). This illustrates sensitivity to outline assumptions. It does not identify the original program’s hip ratio. The baseline remains 75%. To make the calculation reproducible, specify both lower and upper outlines, spacing for unequal neighbors, width assigned to a file, treatment of file ends, exact room keys and per-room counts.
