import type { ReactNode } from "react";
import { motion } from "motion/react";
import { ChevronDown, ChevronUp, Check } from "lucide-react";
import SpotlightCard from "@/components/reactbits/SpotlightCard";
import { useTheme } from "@/lib/theme";

/** Framed premium card: React Bits spotlight + border glow, icon chip header. */
export function Card({ title, icon, color, sub, children, className = "", right }: {
  title: string; icon: ReactNode; color: string; sub?: ReactNode; children: ReactNode; className?: string; right?: ReactNode;
}) {
  const theme = useTheme();
  return (
    <SpotlightCard theme={theme} spotlightColor={color} intensity={theme === "dark" ? 0.3 : 0.22} borderGlow={0.8} softness={0.7}
      spotlightSize={420} className={`kcard rounded-2xl p-5 ${className}`}>
      <div className="relative z-[2]">
        <div className="mb-1 flex items-center gap-2.5">
          <span className="grid size-[22px] shrink-0 place-items-center rounded-[7px]"
            style={{ color, background: `color-mix(in srgb, ${color} 14%, var(--card))` }}>{icon}</span>
          <h2 className="font-display text-[16px] font-semibold leading-tight">{title}</h2>
          <span className="flex-1" />{right}
        </div>
        {sub && <p className="mb-4 text-[13.5px] text-muted-foreground">{sub}</p>}
        {children}
      </div>
    </SpotlightCard>
  );
}

/** Hard-filled change chip: dark, opaque, shine, chevron, top right. Slides down on tile hover. */
export function Delta({ tone, dir, children }: { tone: "good" | "bad"; dir: "up" | "down" | "ok"; children: ReactNode }) {
  const Icon = dir === "up" ? ChevronUp : dir === "down" ? ChevronDown : Check;
  return (
    <motion.span initial={{ opacity: 0, y: -6, filter: "blur(4px)" }} animate={{ opacity: 1, y: 0, filter: "blur(0px)" }}
      exit={{ opacity: 0, y: -6 }} transition={{ type: "spring", stiffness: 520, damping: 40, mass: 0.65 }}
      className={`delta ${tone}`}>
      <Icon className="size-3" strokeWidth={3} />{children}
    </motion.span>
  );
}

export function GroupLabel({ children }: { children: ReactNode }) {
  return <div className="mb-2 mt-5 text-[11px] font-semibold uppercase tracking-[.09em] text-muted-foreground/70">{children}</div>;
}

export const spring = { type: "spring", stiffness: 520, damping: 42, mass: 0.65 } as const;
