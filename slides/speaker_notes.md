# Speaker notes (about 10 minutes)

| Slide | Who | Time | Say this |
|---|---|---|---|
| 1. Title | Rana | 0:20 | We're Group 04. Our topic is the 0/1 knapsack, and we used it to pack a flood-relief truck. |
| 2. The decision | Rana | 0:45 | The warehouse holds 2,489 kg, but the truck takes 2,000. Each bundle is taken whole or left behind. Value is the number of people it supports for a week. The problem is NP-hard, so every method trades something. |
| 3. Three algorithms | Rana | 0:40 | Three methods. Two are exact and one is fast. 98 tests check them, and the exact ones agree on every instance we ran. |
| 4. Exhaustive | Syed | 1:00 | We try every subset as a bitmask. Each extra item doubles the work, and the flat line on the right confirms n·2ⁿ. Gray-code order changes one item per step, which removes the factor n. |
| 5. DP | Rana | 1:10 | The table recurrence is: skip the item, or take it plus the best answer for the remaining capacity. The time is linear in n and in W. NumPy fills a whole row at once, which is about 15 times faster. Memory is the real limit, and the 1-D version with a bit matrix cuts it down a lot. |
| 6. Greedy | Faizan | 0:50 | Sort by people per kg and add whatever still fits. It handles 100,000 items in about 55 ms and is often exactly optimal. Its worst family is strongly correlated, where every ratio is almost the same. |
| 7. Greedy trap | Faizan | 0:50 | A tiny gem blocks one big crate, and greedy gets almost nothing. Our fix, greedy+, keeps the better of greedy and the best single item. That always reaches at least half of optimal. |
| 8. Surprise | Syed | 0:50 | DP is pseudo-polynomial. With 10 items and a capacity of a million, brute force wins easily. Using our measured constants, we can tell which one to use. |
| 9. Case study | Faizan | 1:00 | At 2,000 kg greedy got lucky. At 500 kg it leaves 116 people behind, because it never reaches the water treatment kit. Exhaustive and DP agree on the reduced instance. |
| 10. Demo | Faizan | 1:30 | Open `visualizer/index.html` and use Compare at 500 kg. Then load the truck by hand. Then play the DP table on "Greedy fails". |
| 11. Takeaways | Rana | 0:40 | Small n: exhaustive. Moderate n·W: DP. Huge inputs: greedy+ with a bound. For the truck, DP takes a millisecond, so use it. |
| 12. Thanks | All | — | Questions. |

**Demo checklist:** open the visualizer before you start, in full screen. Pick dark or light with the button in the top-right corner. Everything works offline.
