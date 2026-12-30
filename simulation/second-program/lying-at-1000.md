# Q8 | Independent section 2.4 calculation

[Script](lying-at-1000.py), Python standard library, 20 runs per gap starting at 1482. No project simulation code, figure script or result files consulted. These are independent approximate capacities, not proven maxima or historical headcounts.

The 45.7 × 4.9 m room and 11.1 m room together must hold 1,000 adults. Each room uses only its own sex-specific distribution. First allow the split to follow available capacity. Values are medians [minimum, maximum] of side-lying counts with everyone else seated in files.

| Smaller width | Touching | Difference from supplied approximation | 2 cm |
|---|---:|---:|---:|
| 2.0 m | 165 [155, 173] | −15 vs 180 | 19.5 [5, 28] |
| 3.4 m | 243 [232, 256] | −7 vs 250 | 104 [94, 114] |

With the smaller room 2.0 m wide and all seated touching, the first feasible length on a 0.1 m grid from 30 to 50 m was **38.0 m [37.8, 38.5]**, median difference 0.0 m from 38. Every run found a feasible length. No comparison numbers were supplied for 2 cm.

**Allocation matters.** If the earlier floor-area rule instead fixes 90 or 144 women, the respective touching counts are 156 [138, 158] and 229 [214, 245]. At 2 cm the narrow case failed to seat all 1,000 in 12/20 runs. The eight feasible runs gave 18 [10, 24]. There is no unconditional feasible median there. The wider case gave 92 [78, 94] over all 20. No failed run counted as zero.

**Reconstruction choices.** I used rejection at ±2 SD and a second independent draw for width with variance chosen to reach the stated 9% before truncation. The text leaves covariance, clipping implementation and the order of random draws open. I generated separate unsorted streams for the two postures and a mixed end strip. A different partition can therefore sample different individuals. This estimates capacities, without holding one cohort fixed through all alternatives.

Each file uses the specified maximum of the two back pitches. At low level I enclosed the next hips plus two outside leg strips with the chosen clearance, interpolating conservatively by taking the wider envelope over the bend. The last footprint ends at buttock-to-knee. I bounded the high oval by a rectangle and used separate low and high intervals to set minimum file pitch. Rectangular bounds can lose capacity. The model does not independently validate anatomically exact outlines. Side-lying uses full-length rectangles. Gaps are between people and strips, with no wall margin.

I searched both orientations, plus transverse prefixes with a longitudinal end strip up to 3.5 m rounded down to 0.1 m. This limited mixed search is another potential underestimate. Lying partitions advance by 0.25 m in each room independently, including both pure endpoints. I combined feasible pairs by total count. Section 2.4 does not fully specify the leg bend, last feet, width covariance, end-strip search, cross-room allocation, or whether to re-use each sample. Those choices limit agreement, especially in the 2 m room. The narrow touching result falls below 180 even at its upper end.
