import { useState } from "react";
import { Gauge, HardDrive } from "lucide-react";
import { RangeSlider } from "@/components/motion/range-slider";
import { NumberTicker } from "@/components/motion/number-ticker";
import { BarChart, BarChartPlot, BarChartTooltip } from "@/components/charts/bar-chart";
import { TextCascade } from "@/components/motion/text-cascade";
import { Card, GroupLabel } from "@/lib/ui";
import { K, fmt, human } from "@/lib/knapsack";

export function CostView() {
  const [n, setN] = useState(25);
  const [e, setE] = useState(40);
  const W = Math.round(10 ** (e / 10));
  const rows: [string, number, string][] = [
    ["Exhaustive", K.exhaustive * n * 2 ** n, "#8B7BFF"], ["Gray code", K.exhaustive_gray * 2 ** n, "#C4B5FD"],
    ["DP (Python)", K.dp * (n + 1) * (W + 1), "#F87171"], ["DP (NumPy)", K.dp_numpy * (n + 1) * (W + 1), "#FB923C"],
    ["Greedy", K.greedy * n * Math.max(1, Math.log2(n)), "#34D399"]];
  const best = rows.slice(0, 4).reduce((a, r) => (r[1] < a[1] ? r : a));
  const full = (8 * (n + 1) * (W + 1)) / 1048576, slim = (8 * W + (n * W) / 8) / 1048576;
  return (
    <div className="grid gap-4 lg:grid-cols-[1.6fr_1fr]">
      <Card title="What would it cost?" icon={<Gauge className="size-3.5" />} color="#8B7BFF" sub="Predicted running time from our measured speed per unit of work. Bars use a log scale.">
        <div className="grid gap-5 sm:grid-cols-2">
          <div><div className="mb-2 flex justify-between text-[12.5px] text-muted-foreground"><span>Items n</span><NumberTicker value={n} className="font-num text-sm font-semibold text-foreground" /></div>
            <RangeSlider sound showTicks={false} min={5} max={60} step={1} value={n} onValueChange={setN} aria-label="Number of items" /></div>
          <div><div className="mb-2 flex justify-between text-[12.5px] text-muted-foreground"><span>Capacity W</span><NumberTicker value={W} locale="en-US" className="font-num text-sm font-semibold text-foreground" /></div>
            <RangeSlider sound showTicks={false} min={10} max={70} step={1} value={e} onValueChange={setE} aria-label="Capacity, log scale" formatValueText={() => fmt(W)} /></div>
        </div>
        <div className="mt-6">
          <BarChart orientation="horizontal" layout="stacked" label="Predicted running time per algorithm" categories={rows.map((r) => r[0])} max={Math.max(14, ...rows.map((r) => Math.log10(Math.max(r[1], 1))))}
            series={rows.map((r, j) => ({ id: `t${j}`, name: r[0], color: r[2], values: rows.map((_, q) => (q === j ? Math.log10(Math.max(r[1], 1)) : null)) }))}
            formatValue={(v) => human(10 ** v)} formatTick={(v) => human(10 ** v)}>
            <BarChartPlot labelWidth={100} />
            <BarChartTooltip side="right" />
          </BarChart>
        </div>
        <div className="mt-4 grid gap-2 sm:grid-cols-5">
          {rows.map(([l, ns, c]) => <div key={l} className="tile !p-2.5"><small className="flex items-center gap-1.5"><i className="size-2 rounded-full" style={{ background: c }} />{l}</small>
            <div className="mt-1 font-num text-[15px] font-semibold tabular-nums"><TextCascade text={human(ns)} /></div></div>)}
        </div>
      </Card>
      <Card title="Memory" icon={<HardDrive className="size-3.5" />} color="#FBBF24" sub="Dynamic programming is limited by memory before time.">
        <GroupLabel>Fastest exact method</GroupLabel>
        <div className="font-display text-2xl font-semibold"><TextCascade text={best[0]} /></div>
        <GroupLabel>Full DP table</GroupLabel>
        <NumberTicker value={full} decimals={full < 10 ? 2 : 1} suffix=" MiB" className="tile-v" />
        <GroupLabel>One row + bit matrix</GroupLabel>
        <NumberTicker value={slim} decimals={2} suffix=" MiB" className="tile-v" />
        <div className="callout mt-5"><span>The one-row version keeps <b>{full > 0 ? Math.max(1, Math.round(full / Math.max(slim, 1e-9))) : 1}×</b> less in memory and still recovers which items to take.</span></div>
      </Card>
    </div>
  );
}
