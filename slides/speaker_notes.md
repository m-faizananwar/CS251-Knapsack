# Speaker notes: who says what (about 11 minutes)

| Slide | Who | Time | Say this |
|---|---|---|---|
| 1. Title | Faizan | 0:20 | We're Group 04. Our topic is the 0/1 knapsack problem, and we used it to decide what goes on a flood-relief truck. |
| 2. The problem | Faizan | 0:50 | The warehouse holds 2,489 kg, but the truck takes only 2,000, so 489 kg must stay behind. Each bundle goes whole or not at all. Value is the number of people a bundle supports for a week. With n bundles there are 2ⁿ possible loads, so the problem is NP-hard. |
| 3. Three algorithms | Faizan | 0:50 | We solved it three ways. Exhaustive search and DP are both exact but pay in different things: 2ⁿ for exhaustive, n times W for DP. Greedy is fast but can miss the optimum. Syed covers exhaustive, Rana covers DP, and I cover greedy. |
| 4. Method | Faizan | 0:40 | Before timing anything we tested it: 98 tests, and for every small instance exhaustive and DP must agree. Each setting uses 10 random instances timed 5 times, and we report the median. |
| 5. Exhaustive | Syed | 1:00 | The y-axis is logarithmic, so the straight line means exponential growth: one more item doubles the time. At 20 items the plain version takes about 0.7 seconds. Gray-code order changes one item per step and is 6.5 times faster. |
| 6. DP | Rana | 1:10 | Each cell is the better of skipping or taking the item. Time grows linearly with n and with W. NumPy updates a whole row at once and is 16 times faster. Memory is the real limit, and keeping one row plus a bit matrix uses 21 times less. |
| 7. Greedy | Faizan | 0:50 | Greedy sorts by people per kilogram. It packs 100,000 items in 55 ms and was exactly optimal in 38% of runs. The hardest family is strongly correlated, where every ratio looks alike. At 1,000 items every gap is under 0.21%. |
| 8. Greedy trap | Faizan | 0:50 | But greedy can be arbitrarily bad. A tiny gem with the best ratio blocks a big crate, and greedy reaches 0.002% of the optimum. Our fix, greedy+, also checks the single best item, which guarantees at least half the optimum. |
| 9. Surprise | Syed | 0:50 | DP's cost grows with the value of W. With 10 items and a capacity of one million, brute force takes 0.1 ms and DP takes 5.8 ms and 90 MB. Our measured constants tell you when to switch. |
| 10. Case study | Rana | 0:50 | We solved the truck at every capacity. At 2,000 kg greedy matches DP by luck. At 500 kg it leaves 116 people behind, and it is suboptimal at 35% of capacities. |
| 11. Why greedy lost | Rana | 0:50 | Each block is one bundle. DP takes the water treatment kit, 310 kg serving 400 people. Greedy fills up with smaller high-ratio bundles first, and then the kit no longer fits. |
| 12. Demo | Syed | 1:30 | Open the visualizer. Compare at 500 kg, then load the truck by hand, then play the DP table and drag the trap. |
| 13. Takeaways | Rana | 0:40 | Small n: exhaustive. Moderate n times W: DP. Huge inputs: greedy+ with a bound. For the truck, DP takes about a millisecond, so there is no reason to risk greedy. |
| 14. Thanks | All | 0:10 | Thank you. Questions? |

**Demo checklist:** open `visualizer/index.html` in full screen before you start. Everything works offline.
