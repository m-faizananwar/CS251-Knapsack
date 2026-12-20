import { useEffect, useMemo, useRef, useState } from "react";
import { AnimatePresence, LayoutGroup, motion } from "motion/react";
import { Truck, Warehouse, LineChart as LineIcon, PieChart, RotateCcw, Check } from "lucide-react";
import { Tabs, TabsList, TabsTrigger } from "@/components/motion/tabs";
import { RangeSlider } from "@/components/motion/range-slider";
import { NumberTicker } from "@/components/motion/number-ticker";
import { TextCascade } from "@/components/motion/text-cascade";
import { LineChart, LineChartPlot, LineChartTooltip, LineChartLegend } from "@/components/charts/line-chart";
import { BarChart, BarChartPlot, BarChartTooltip } from "@/components/charts/bar-chart";
import { DonutChart, DonutChartPlot, DonutChartCenter, DonutChartLegend } from "@/components/charts/donut-chart";
import { Sparkline } from "@/components/charts/sparkline";
import { toast } from "@/components/motion/animated-toast-stack";
import { Card, Delta, GroupLabel, spring } from "@/lib/ui";
import { TRUCK as T, SWEEP, CATS, CAT_OF, fmt, sum, solveDP, solveGreedy, names, type Cat } from "@/lib/knapsack";

type Mode = "dp" | "greedy" | "cmp" | "me";
const VIOLET = "#8B7BFF", GREEN = "#34D399", RED = "#F87171", AMBER = "#FBBF24", CYAN = "#22D3EE";

function Lane({ items, W, tag }: { items: number[]; W: number; tag: string }) {
  let x = 0;
  return (
    <div className="lane">
      <span className="absolute left-2 top-1 z-[2] text-[11px] font-medium text-muted-foreground"><TextCascade text={tag} /></span>
      <AnimatePresence initial={false}>
        {items.map((i, k) => {
          const left = (100 * x) / W, width = (100 * T.weights[i]) / W; x += T.weights[i];
          return (
            <motion.div key={i} layout title={`${T.labels[i]}\n${T.weights[i]} kg · ${T.values[i]} people`}
              initial={{ opacity: 0, y: -12, filter: "blur(4px)" }} animate={{ opacity: 1, y: 0, filter: "blur(0px)", left: `${left}%`, width: `calc(${width}% - 2px)` }}
              exit={{ opacity: 0, y: 10, filter: "blur(3px)" }}
              transition={{ ...spring, delay: Math.min(k, 13) * 0.034 }}
              className="block-item" style={{ background: CATS[CAT_OF[i]].color }} />
          );
        })}
      </AnimatePresence>
    </div>
  );
}

export function TruckView() {
  const [W, setW] = useState(2000);
  const [mode, setMode] = useState<Mode>("dp");
  const [mine, setMine] = useState<Set<number>>(new Set());
  const dp = useMemo(() => solveDP(T.weights, T.values, W), [W]);
  const gr = useMemo(() => solveGreedy(T.weights, T.values, W), [W]);
  const opt = useMemo(() => new Set(dp), [dp]);
  const best = sum(dp, T.values), gval = sum(gr, T.values);
  const shown = mode === "greedy" ? gr : mode === "me" ? [...mine] : dp;
  const val = sum(shown, T.values), wt = sum(shown, T.weights);
  const gap = mode === "cmp" ? best - gval : best - val;
  const matched = mode === "me" && mine.size > 0 && wt <= W && val >= best;
  const was = useRef(false);
  useEffect(() => { if (matched && !was.current) toast.success("Optimal load", { description: "You matched dynamic programming." }); was.current = matched; }, [matched]);
  useEffect(() => { if (wt > W && mode === "me") toast.error(`${fmt(wt - W)} kg over`, { description: "The truck can't leave like this." }); }, [wt > W]); // eslint-disable-line

  const toggle = (i: number) => {
    const next = new Set(mode === "me" ? mine : shown);
    next.has(i) ? next.delete(i) : next.add(i);
    setMine(next); setMode("me");
  };

  const byCat = useMemo(() => {
    const m: Partial<Record<Cat, number>> = {};
    shown.forEach((i) => (m[CAT_OF[i]] = (m[CAT_OF[i]] || 0) + T.values[i]));
    return (Object.keys(CATS) as Cat[]).filter((c) => m[c]).map((c) => ({ id: c, name: CATS[c].label, color: CATS[c].color, value: m[c]! }));
  }, [shown.join(",")]); // eslint-disable-line

  const sweepCats = SWEEP.filter((_, j) => j % 2 === 0);
  const lostRows = SWEEP.filter((s) => s.lost > 0);
  const gs = new Set(gr);
  const msg = mode === "cmp" || mode === "greedy"
    ? best === gval ? <>At <b>{fmt(W)} kg</b> greedy happens to find the optimum.</>
      : <>Greedy leaves <b className="text-[--color-red]">{fmt(best - gval)} people</b> behind. Optimal takes <b>{names(dp.filter((i) => !gs.has(i)))}</b>; greedy takes <b>{names(gr.filter((i) => !opt.has(i)))}</b> instead.</>
    : mode === "me" ? wt > W ? <b style={{ color: RED }}>{fmt(wt - W)} kg over. The truck can't leave.</b>
      : matched ? <b style={{ color: GREEN }}>You matched dynamic programming.</b>
      : <><b>{fmt(W - wt)} kg</b> free. Optimal reaches <b>{fmt(best)}</b> people.</>
    : <><b>{dp.length}</b> bundles, <b>{fmt(W - sum(dp, T.weights))} kg</b> unused.</>;

  return (
    <div className="grid gap-4">
      <div className="grid gap-4 lg:grid-cols-[1.6fr_1fr]">
        <Card title="Load the relief truck" icon={<Truck className="size-3.5" />} color={VIOLET} sub="40 bundles. Value = people supported for a week.">
          <div className="flex flex-wrap items-center gap-3">
            <Tabs sound variant="segment" value={mode} onValueChange={(v) => setMode(v as Mode)}>
              <TabsList>
                <TabsTrigger value="dp">Optimal</TabsTrigger>
                <TabsTrigger value="greedy">Greedy</TabsTrigger>
                <TabsTrigger value="cmp">Compare</TabsTrigger>
                <TabsTrigger value="me">You</TabsTrigger>
              </TabsList>
            </Tabs>
            <span className="flex-1" />
            <AnimatePresence>{mode === "me" && (
              <motion.button initial={{ opacity: 0, scale: .9, filter: "blur(4px)" }} animate={{ opacity: 1, scale: 1, filter: "blur(0px)" }} exit={{ opacity: 0, scale: .9 }}
                transition={spring} className="kbtn" onClick={() => setMine(new Set())}><RotateCcw className="size-3.5" />Unload</motion.button>)}
            </AnimatePresence>
          </div>
          <div className="mt-5">
            <div className="mb-2 flex justify-between text-[12.5px] text-muted-foreground"><span>Truck capacity</span>
              <NumberTicker value={W} suffix=" kg" locale="en-US" className="font-num text-sm font-semibold text-foreground" /></div>
            <RangeSlider sound showTicks={false} min={100} max={2500} step={10} value={W} onValueChange={setW} aria-label="Truck capacity" formatValueText={(v) => `${v} kg`} />
          </div>

          <GroupLabel>Load</GroupLabel>
          <div className="grid gap-2.5 sm:grid-cols-3">
            <div className="tile">
              <small>{mode === "cmp" ? "People · optimal" : "People supported"}</small>
              <NumberTicker value={mode === "cmp" ? best : val} locale="en-US" className="tile-v" />
              <AnimatePresence>{mode !== "dp" && (gap > 0
                ? <Delta key="b" tone="bad" dir="down">{fmt(gap)} {mode === "cmp" ? "greedy" : "vs best"}</Delta>
                : (mode !== "me" || mine.size > 0) && <Delta key="g" tone="good" dir="ok">optimal</Delta>)}</AnimatePresence>
              <Sparkline className="mt-2" data={SWEEP.map((s) => s.opt)} label="Best possible people supported, 100 to 2,500 kg" variant="area" color={VIOLET} height={30} />
            </div>
            <div className="tile">
              <small>Weight</small>
              <div className="flex items-baseline gap-1"><NumberTicker value={wt} locale="en-US" className="tile-v" /><em className="text-sm not-italic text-muted-foreground">kg</em></div>
              <AnimatePresence>{wt > W && <Delta tone="bad" dir="up">{fmt(wt - W)} over</Delta>}</AnimatePresence>
              <div className="fillbar mt-3"><motion.i animate={{ scaleX: Math.min(1, wt / W) }} transition={spring} style={{ background: wt > W ? RED : `linear-gradient(90deg, ${VIOLET}, ${CYAN})` }} /></div>
              <small className="mt-1.5 block">{Math.round((100 * wt) / W)}% of capacity</small>
            </div>
            <div className="tile">
              <small>{mode === "me" ? "Score vs optimal" : "Bundles"}</small>
              {mode === "me" ? <NumberTicker value={best ? (100 * val) / best : 100} decimals={1} suffix="%" className="tile-v" />
                : <NumberTicker value={shown.length} className="tile-v" />}
              <small className="mt-3 block">{mode === "cmp" ? `Greedy: ${gr.length} bundles, ${fmt(gval)} people` : `of ${T.labels.length} in the warehouse`}</small>
            </div>
          </div>

          <div className="truck">
            <Lane items={shown} W={W} tag={{ dp: "Optimal", greedy: "Greedy", cmp: "Optimal", me: "Your load" }[mode]} />
            <AnimatePresence>{mode === "cmp" && (
              <motion.div initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: "auto" }} exit={{ opacity: 0, height: 0 }} transition={spring} className="mt-2 overflow-hidden">
                <Lane items={gr} W={W} tag="Greedy" />
              </motion.div>)}</AnimatePresence>
            <div className="axle"><i /><i /><i /></div>
          </div>
          <div className="flex justify-between font-num text-[11px] tabular-nums text-muted-foreground/70"><span>0 kg</span><span>{fmt(W / 2)} kg</span><span>{fmt(W)} kg</span></div>
          <div className="mt-2.5 flex flex-wrap gap-3 text-xs text-muted-foreground">
            {(Object.keys(CATS) as Cat[]).map((c) => <span key={c} className="inline-flex items-center gap-1.5"><i className="inline-block size-2.5 rounded-[3px]" style={{ background: CATS[c].color }} />{CATS[c].label}</span>)}
          </div>
          <motion.div key={mode + W} initial={{ opacity: 0, y: 6, filter: "blur(4px)" }} animate={{ opacity: 1, y: 0, filter: "blur(0px)" }} transition={spring}
            className="note" aria-live="polite">{msg}</motion.div>
        </Card>

        <Card title="Warehouse" icon={<Warehouse className="size-3.5" />} color={CYAN} sub="Check = in the optimal load. Click to load or unload.">
          <LayoutGroup>
            <div className="inv">
              {T.labels.map((l, i) => {
                const sel = shown.includes(i);
                return (
                  <button key={i} onClick={() => toggle(i)} aria-pressed={sel} className={`item ${sel ? "sel" : ""}`}>
                    {sel && <motion.span layoutId={`sel-${i}`} className="item-bg" transition={spring} />}
                    <b className="relative z-[1] flex items-start gap-1.5"><i className="mt-1 size-2 shrink-0 rounded-[3px]" style={{ background: CATS[CAT_OF[i]].color }} />{l}</b>
                    <span className="relative z-[1] font-num tabular-nums">{T.weights[i]} kg · {T.values[i]} people</span>
                    {opt.has(i) && <Check className="absolute right-2 top-2 z-[1] size-3.5" strokeWidth={3} style={{ color: VIOLET }} />}
                  </button>
                );
              })}
            </div>
          </LayoutGroup>
        </Card>
      </div>

      <div className="grid gap-4 lg:grid-cols-[2fr_1fr]">
        <Card title="Every truck size" icon={<LineIcon className="size-3.5" />} color={AMBER} sub="People supported by the optimal and greedy loads, 100 to 2,500 kg. Hover to read any size.">
          <LineChart variant="area" curve="monotone" label="Optimal and greedy people supported for each truck size"
            categories={sweepCats.map((s) => `${fmt(s.W)} kg`)}
            series={[{ id: "opt", name: "Optimal (DP)", color: VIOLET, values: sweepCats.map((s) => s.opt) },
                     { id: "greedy", name: "Greedy", color: GREEN, values: sweepCats.map((s) => s.greedy) }]}
            formatValue={(v) => `${fmt(v)} people`} formatTick={(v) => fmt(v)}>
            <LineChartPlot height={240} />
            <LineChartTooltip />
            <LineChartLegend />
          </LineChart>
        </Card>
        <Card title="Load mix" icon={<PieChart className="size-3.5" />} color="#F472B6" sub="People supported, by bundle type, in the load shown.">
          <DonutChart segments={byCat} thickness={26} gap={2} label="People supported by category" formatValue={fmt}>
            <DonutChartPlot><DonutChartCenter totalLabel="people" /></DonutChartPlot>
            <DonutChartLegend />
          </DonutChart>
        </Card>
      </div>

      <Card title="Where greedy loses people" icon={<LineIcon className="size-3.5" />} color={RED} sub={`Greedy is below the optimum at ${lostRows.length} of ${SWEEP.length} truck sizes. Each bar is the people it leaves behind.`}>
        <BarChart label="People greedy leaves behind, by truck size" categories={lostRows.map((s) => `${fmt(s.W)} kg`)}
          series={[{ id: "lost", name: "People lost", color: RED, values: lostRows.map((s) => s.lost) }]} formatValue={(v) => `${fmt(v)} people`}>
          <BarChartPlot height={200} />
          <BarChartTooltip />
        </BarChart>
      </Card>
    </div>
  );
}
