# Knapsack Lab (interactive visualizer)

React + Motion app built on beUI components (tabs, number ticker, line, bar, donut and sparkline charts, range slider, toast stack, text cascade) and React Bits (Spotlight Card, Blur Text, Shiny Text). It reads the measured results from `src/data.json`.

```bash
python ../visualizer/build.py   # refresh src/data.json from results/
npm install
npm run dev                     # local preview
npx vite build                  # one self-contained file: dist/index.html
cp dist/index.html ../visualizer/index.html
```

Credits: beUI (MIT). React Bits by David Haz (MIT + Commons Clause, licence in `src/components/reactbits/LICENSE.md`). Fonts: Clash Display (ITF Free Font License), Inter Tight, Geist Mono.
