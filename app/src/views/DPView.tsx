import { useEffect, useMemo, useRef, useState } from "react";
import { AnimatePresence, motion } from "motion/react";
import { Grid3x3, Package, Play, Pause, StepForward, RotateCcw, Check } from "lucide-react";
import { Tabs, TabsList, TabsTrigger } from "@/components/motion/tabs";
import { RangeSlider } from "@/components/motion/range-slider";
import { NumberTicker } from "@/components/motion/number-ticker";
import { BarChart, BarChartPlot, BarChartTooltip } from "@/components/charts/bar-chart";
import { toast } from "@/components/motion/animated-toast-stack";
import { Card, spring } from "@/lib/ui";
import { solveGreedy, sum } from "@/lib/knapsack";

const PRESETS = [
  { name: "Textbook", w: [1, 3, 4, 5], v: [1, 4, 5, 7], W: 7, labels: ["A", "B", "C", "D"] },
  { name: "Relief mini", w: [2, 4, 3, 5, 1], v: [6, 10, 7, 12, 3], W: 9, labels: ["water tabs", "food", "tarps", "medicine", "lamps"] },
  { name: "Greedy trap", w: [1, 5, 5], v: [3, 9, 9], W: 10, labels: ["gem", "crate 1", "crate 2"] },
];
type Mark = "cur" | "a" | "b" | "path";

export function DPView() {
  const [p, setP] = useState(0);
  const P = PRESETS[p], n = P.w.length;
  const cells = useMemo(() => { const c: [number, number][] = []; for (let i = 1; i <= n; i++) for (let x = 0; x <= P.W; x++) c.push([i, x]); return c; }, [p]); // eslint-disable-line
  const total = cells.length + n + 1;
  const [k, setK] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(7);

  // Full table, so any step can be shown without replaying.
  const full = useMemo(() => {
    const T = Array.from({ length: n + 1 }, () => Array(P.W + 1).fill(0));
    for (let i = 1; i <= n; i++) for (let c = 0; c <= P.W; c++) {
      T[i][c] = T[i - 1][c]; if (P.w[i - 1] <= c) T[i][c] = Math.max(T[i][c], T[i - 1][c - P.w[i - 1]] + P.v[i - 1]);
    }
    const back: { i: number; c: number; took: boolean }[] = []; let c = P.W;
    for (let i = n; i > 0; i--) { const took = T[i][c] !== T[i - 1][c]; back.push({ i, c, took }); if (took) c -= P.w[i - 1]; }
    return { T, back };
  }, [p]); // eslint-disable-line

  useEffect(() => { setK(0); setPlaying(false); }, [p]);
  const timer = useRef<number>(0);
  useEffect(() => {
    if (!playing) return;
    timer.current = window.setInterval(() => setK((x) => { if (x >= total) { setPlaying(false); return x; } return x + 1; }), 1100 - 100 * speed);
    return () => clearInterval(timer.current);
  }, [playing, speed, total]);
  const done = k >= total;
  useEffect(() => { if (done) toast.success(`Optimal value ${full.T[n][P.W]}`, { description: "Recovered by walking back through the table." }); }, [done]); // eslint-disable-line

  const filled = Math.min(k, cells.length);
  const marks = new Map<string, Mark>();
  let formula: React.ReactNode = "Press Play or Step.";
  const chosen: number[] = [];
  if (k > 0 && k <= cells.length) {
    const [i, c] = cells[k - 1], w = P.w[i - 1], v = P.v[i - 1];
    const skip = full.T[i - 1][c], take = w <= c ? full.T[i - 1][c - w] + v : null;
    marks.set(`${i - 1}_${c}`, "a"); if (take !== null) marks.set(`${i - 1}_${c - w}`, "b"); marks.set(`${i}_${c}`, "cur");
    formula = <>T[{i}][{c}] = max(<span className="text-cyan-400">skip {skip}</span>, {take === null ? <span className="text-amber-400">too heavy</span> : <span className="text-amber-400">take {full.T[i - 1][c - w]} + {v} = {take}</span>}) = <b className="text-foreground">{full.T[i][c]}</b></>;
  }
  const bsteps = Math.max(0, k - cells.length);
  full.back.slice(0, bsteps).forEach((s) => { marks.set(`${s.i}_${s.c}`, "path"); if (s.took) chosen.push(s.i - 1); });
  if (bsteps > 0 && bsteps <= n) { const s = full.back[bsteps - 1];
    formula = s.took ? <>T[{s.i}][{s.c}] ≠ T[{s.i - 1}][{s.c}], so <b className="text-foreground">{P.labels[s.i - 1]}</b> was taken. Move {P.w[s.i - 1]} left.</>
      : <>T[{s.i}][{s.c}] = T[{s.i - 1}][{s.c}], so {P.labels[s.i - 1]} was skipped.</>; }
  if (done) formula = <>Done. Optimal value <b className="text-foreground">{full.T[n][P.W]}</b>, recovered by walking back in O(n).</>;
  const isFilled = (i: number, c: number) => i === 0 || (i - 1) * (P.W + 1) + c < filled;

  return (
    <div className="grid gap-4 lg:grid-cols-[1.6fr_1fr]">
      <Card title="Watch the table fill" icon={<Grid3x3 className="size-3.5" />} color="#F87171" sub="Each cell asks one question: skip this item, or take it and add its value?">
        <div className="flex flex-wrap items-center gap-2.5">
          <Tabs sound variant="segment" value={String(p)} onValueChange={(v) => setP(+v)}>
            <TabsList>{PRESETS.map((x, j) => <TabsTrigger key={j} value={String(j)}>{x.name}</TabsTrigger>)}</TabsList>
          </Tabs>
          <span className="flex-1" />
          <motion.button whileTap={{ scale: .96 }} className="kbtn primary" onClick={() => { if (done) setK(0); setPlaying((x) => !x || done); }}>
            {playing ? <Pause className="size-3.5" /> : <Play className="size-3.5" />}{playing ? "Pause" : done ? "Replay" : "Play"}</motion.button>
          <motion.button whileTap={{ scale: .96 }} className="kbtn" onClick={() => setK((x) => Math.min(total, x + 1))}><StepForward className="size-3.5" />Step</motion.button>
          <motion.button whileTap={{ scale: .96 }} className="kbtn" onClick={() => { setK(0); setPlaying(false); }}><RotateCcw className="size-3.5" />Reset</motion.button>
        </div>
        <div className="mt-4 flex items-center gap-3 text-[12.5px] text-muted-foreground"><span>Speed</span>
          <div className="w-40"><RangeSlider sound min={1} max={10} step={1} value={speed} onValueChange={setSpeed} aria-label="Speed" /></div></div>
        <div className="dpwrap mt-4">
          <table className="dp"><tbody>
            <tr><th />{Array.from({ length: P.W + 1 }, (_, c) => <th key={c}>{c}</th>)}</tr>
            {Array.from({ length: n + 1 }, (_, i) => (
              <tr key={i}><th className="r">{i ? P.labels[i - 1] : "none"}</th>
                {Array.from({ length: P.W + 1 }, (_, c) => { const m = marks.get(`${i}_${c}`), f = isFilled(i, c);
                  return <td key={c} className={`${f ? "f" : ""} ${m ?? ""}`}>
                    <AnimatePresence mode="popLayout">{f && <motion.span key={`${p}-${i}-${c}`} initial={{ opacity: 0, scale: .5, filter: "blur(3px)" }} animate={{ opacity: 1, scale: 1, filter: "blur(0px)" }} transition={spring}>{full.T[i][c]}</motion.span>}</AnimatePresence>
                  </td>; })}
              </tr>))}
          </tbody></table>
        </div>
        <motion.div key={k} initial={{ opacity: 0, y: 4 }} animate={{ opacity: 1, y: 0 }} transition={spring} className="formula">{formula}</motion.div>
        <div className="mt-3 flex min-h-8 flex-wrap gap-1.5">
          <AnimatePresence>{chosen.map((j) => <motion.span key={j} layout initial={{ opacity: 0, scale: .8, filter: "blur(4px)" }} animate={{ opacity: 1, scale: 1, filter: "blur(0px)" }} exit={{ opacity: 0 }} transition={spring} className="pchip"><Check className="size-3" strokeWidth={3} />{P.labels[j]} · w {P.w[j]} · v {P.v[j]}</motion.span>)}</AnimatePresence>
        </div>
      </Card>
      <Card title="Items" icon={<Package className="size-3.5" />} color="#22D3EE" sub={`Capacity ${P.W}. Weight and value of each item.`}>
        <BarChart key={p} orientation="horizontal" layout="grouped" label="Item weights and values" categories={P.labels}
          series={[{ id: "w", name: "Weight", color: "#8B7BFF", values: P.w }, { id: "v", name: "Value", color: "#22D3EE", values: P.v }]}>
          <BarChartPlot labelWidth={90} />
          <BarChartTooltip side="right" />
        </BarChart>
        <div className="mt-4 grid grid-cols-2 gap-2.5">
          <div className="tile"><small>Cells filled</small><NumberTicker value={filled + P.W + 1} className="tile-v" /><small className="mt-1 block">of {(n + 1) * (P.W + 1)}: Θ(nW)</small></div>
          <div className="tile"><small>Greedy gets</small><NumberTicker value={sum(solveGreedy(P.w, P.v, P.W), P.v)} className="tile-v" /><small className="mt-1 block">optimal is {full.T[n][P.W]}</small></div>
        </div>
      </Card>
    </div>
  );
}
