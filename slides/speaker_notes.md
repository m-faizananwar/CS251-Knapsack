# Speaker notes: who says what (about 10 minutes)

Keep it simple: one idea per slide. Say the headline, point at the highlighted part of the chart, then read the big number on the right.

| Slide | Who | Time | Say this |
|---|---|---|---|
| 1. Title | Faizan | 0:20 | We're Group 04. We used the 0/1 knapsack problem to decide what goes on a flood-relief truck. |
| 2. The problem | Faizan | 0:50 | The warehouse holds more than the 2,000 kg truck can carry, so some supplies must stay behind. Each bundle goes whole or not at all, and its value is how many people it supports for a week. With 40 bundles there are about a trillion possible loads. |
| 3. Three ways | Faizan | 0:50 | We solved it three ways. Exhaustive search and dynamic programming always find the best load but cost time or memory. Greedy is fast but can get it wrong. Syed covers exhaustive, Rana covers DP, and I cover greedy. |
| 4. Method | Faizan | 0:40 | Before timing anything we tested it: 98 tests, and the two exact methods must always agree. Every timing is repeated on random inputs, and we also built cases designed to break greedy. |
| 5. Exhaustive | Syed | 1:00 | Each extra item doubles the time. At 20 items it takes 0.7 seconds, and at 40 items it would take days. Gray-code order makes it 6.5 times faster, but it still doubles. |
| 6. DP | Rana | 1:00 | The time grows in a straight line with the number of items, so DP scales well. With NumPy filling a whole row at once it is 16 times faster. The real limit is memory, and keeping one row cuts it about 20 times. |
| 7. Greedy | Faizan | 0:50 | Greedy takes the most people-per-kg bundles first. It packs 100,000 items in 55 ms and is usually within a few percent of the best. It struggles when every bundle has a similar ratio. |
| 8. Greedy trap | Faizan | 0:50 | But it can fail badly. A tiny gem with a great ratio fills the space a huge crate needed, and greedy gets almost nothing. Our fix, greedy+, also tries the single best item, which guarantees at least half the best answer. |
| 9. Surprise | Syed | 0:50 | With only 10 items but a huge capacity, brute force beats DP by 55 times. DP pays for every kilogram of capacity, exhaustive search only pays for items. |
| 10. Case study | Rana | 0:50 | We solved our truck at every capacity. At 2,000 kg greedy happens to match the best load, 1,914 people. But at 500 kg it leaves 116 people behind. |
| 11. Why | Rana | 0:50 | Each block is one bundle. The best load takes the heavy water treatment kit, which serves 400 people. Greedy grabs small bundles first, and then the kit no longer fits. |
| 12. Demo | Syed | 1:30 | Open the visualizer. Load the truck by hand, then let DP solve it and compare. |
| 13. Takeaways | Rana | 0:40 | Few items: exhaustive. Normal size: DP. Huge inputs: greedy+. For the relief truck, DP takes about a millisecond, so use it. |
| 14. Thanks | All | 0:10 | Thank you. Questions? |

**Demo checklist:** open `visualizer/index.html` in full screen before you start. Everything works offline.
