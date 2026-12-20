import { useState } from "react";
import { AnimatePresence, motion } from "motion/react";
import { Truck, Grid3x3, TriangleAlert, Gauge, Sun, Moon, Package } from "lucide-react";
import { Tabs, TabsList, TabsTrigger } from "@/components/motion/tabs";
import { Toaster } from "@/components/motion/animated-toast-stack";
import BlurText from "@/components/reactbits/BlurText";
import ShinyText from "@/components/reactbits/ShinyText";
import { setTheme, useTheme } from "@/lib/theme";
import { TruckView } from "@/views/TruckView";
import { DPView } from "@/views/DPView";
import { TrapView } from "@/views/TrapView";
import { CostView } from "@/views/CostView";

const VIEWS = {
  truck: { label: "Relief truck", icon: Truck, el: TruckView },
  dp: { label: "DP table", icon: Grid3x3, el: DPView },
  trap: { label: "Greedy trap", icon: TriangleAlert, el: TrapView },
  cx: { label: "Cost", icon: Gauge, el: CostView },
} as const;
type View = keyof typeof VIEWS;

export default function App() {
  const initial = (location.hash.slice(1).split("-")[0] as View) in VIEWS ? (location.hash.slice(1).split("-")[0] as View) : "truck";
  const [tab, setTab] = useState<View>(initial);
  const [shown, setShown] = useState<View>(initial);
  const theme = useTheme();
  const El = VIEWS[shown].el;
  const pick = (v: string) => { setTab(v as View); window.setTimeout(() => setShown(v as View), 300); }; // slide first, then build
  return (
    <div className="app-bg min-h-screen">
      <div className="mx-auto max-w-[1240px] px-[clamp(14px,3vw,28px)] pb-14 pt-6">
        <header className="mb-6 flex flex-wrap items-center gap-4">
          <div className="mr-auto flex min-w-0 items-center gap-3">
            <motion.div initial={{ scale: .6, rotate: -20, opacity: 0 }} animate={{ scale: 1, rotate: 0, opacity: 1 }} transition={{ type: "spring", stiffness: 420, damping: 18 }}
              className="brand-mark grid size-10 place-items-center rounded-xl text-white"><Package className="size-5" /></motion.div>
            <div>
              <BlurText text="Knapsack Lab" animateBy="letters" direction="top" delay={40} className="font-display text-[22px] font-semibold leading-tight" />
              <div className="text-[12px]"><ShinyText text="CS251 · Group 04 · the 0/1 knapsack, three ways" color={theme === "dark" ? "#9AA1B2" : "#5A6173"} shineColor={theme === "dark" ? "#ffffff" : "#111111"} speed={3} /></div>
            </div>
          </div>
          <Tabs sound variant="pill" icons="selected" value={tab} onValueChange={pick}>
            <TabsList>
              {(Object.keys(VIEWS) as View[]).map((k) => { const I = VIEWS[k].icon; return <TabsTrigger key={k} value={k} icon={<I className="size-3.5" />}>{VIEWS[k].label}</TabsTrigger>; })}
            </TabsList>
          </Tabs>
          <motion.button whileTap={{ scale: .9, rotate: 30 }} aria-label="Switch theme" className="iconbtn" onClick={() => setTheme(theme === "dark" ? "light" : "dark")}>
            <AnimatePresence mode="wait" initial={false}>
              <motion.span key={theme} initial={{ opacity: 0, rotate: -90, scale: .5 }} animate={{ opacity: 1, rotate: 0, scale: 1 }} exit={{ opacity: 0, rotate: 90, scale: .5 }} transition={{ type: "spring", stiffness: 500, damping: 30 }}>
                {theme === "dark" ? <Sun className="size-4" /> : <Moon className="size-4" />}
              </motion.span>
            </AnimatePresence>
          </motion.button>
        </header>
        <AnimatePresence mode="wait">
          <motion.main key={shown} initial="hidden" animate="show" exit={{ opacity: 0, y: -6, filter: "blur(4px)", transition: { duration: .18 } }}
            variants={{ hidden: {}, show: { transition: { staggerChildren: .034 } } }}>
            <motion.div variants={{ hidden: { opacity: 0, y: 8, filter: "blur(4px)" }, show: { opacity: 1, y: 0, filter: "blur(0px)", transition: { type: "spring", stiffness: 440, damping: 40, mass: .65 } } }}>
              <El />
            </motion.div>
          </motion.main>
        </AnimatePresence>
        <footer className="mt-8 text-center text-xs text-muted-foreground/70">Data from our own experiments · Rana Hammad, Syed M. Ahmed, Faizan Anwar</footer>
      </div>
      <Toaster sound />
    </div>
  );
}
