import { useState } from "react";
import { TriangleAlert, ShieldCheck } from "lucide-react";
import { RangeSlider } from "@/components/motion/range-slider";
import { NumberTicker } from "@/components/motion/number-ticker";
import { BarChart, BarChartPlot, BarChartTooltip } from "@/components/charts/bar-chart";
import { Card, Delta } from "@/lib/ui";
import { fmt } from "@/lib/knapsack";

export function TrapView() {
  const [e, setE] = useState(30); // log10(W) × 10
  const W = Math.round(10 ** (e / 10)), opt = Math.max(W, 2), g = Math.min(2, opt), pct = (100 * g) / opt;
  return (
    <div className="mx-auto grid w-full max-w-3xl gap-4">
      <Card title="How bad can greedy get?" icon={<TriangleAlert className="size-3.5" />} color="#F87171"
        sub="Two items: weight 1 value 2, and weight W value W. Greedy grabs the small one by ratio and the big one no longer fits.">
        <div className="mb-2 flex justify-between text-[12.5px] text-muted-foreground"><span>Capacity W</span><NumberTicker value={W} locale="en-US" className="font-num text-sm font-semibold text-foreground" /></div>
        <RangeSlider sound showTicks={false} min={10} max={50} step={1} value={e} onValueChange={setE} aria-label="Capacity, log scale" formatValueText={() => fmt(W)} />
        <div className="relative mt-6 flex items-end gap-4">
          <div className="tile flex-1">
            <small>Greedy reaches</small>
            <NumberTicker value={pct} decimals={W > 2000 ? 3 : 1} suffix="%" className="text-[46px] font-semibold leading-none tracking-tight tabular-nums" />
            <small className="mt-1 block">of the optimum</small>
            <Delta tone="bad" dir="down">{fmt(opt - g)} lost</Delta>
          </div>
        </div>
        <div className="mt-5">
          <BarChart orientation="horizontal" label="Optimal, greedy and greedy+ on the trap" categories={["Optimal (DP)", "Greedy", "Greedy+"]} max={opt}
            series={[{ id: "v", name: "Value", color: "#8B7BFF", values: [opt, g, opt] }]} formatValue={fmt}>
            <BarChartPlot labelWidth={104} />
            <BarChartTooltip side="right" />
          </BarChart>
        </div>
        <div className="callout mt-4"><ShieldCheck className="size-4 shrink-0 text-emerald-400" /><span><b>Greedy+</b> also checks the single most valuable item, so it never falls below half the optimum.</span></div>
      </Card>
    </div>
  );
}
