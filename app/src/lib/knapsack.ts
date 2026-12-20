import DATA from "@/data.json";

export type Truck = { weights: number[]; values: number[]; labels: string[]; capacity: number };
export const TRUCK = DATA.truck as Truck;
export const SWEEP = DATA.sweep as { W: number; opt: number; greedy: number; lost: number }[];
export const GAPS = DATA.gaps as { family: string; n: number; median: number; max: number }[];
export const K = DATA.constants as Record<"exhaustive" | "exhaustive_gray" | "dp" | "dp_numpy" | "greedy", number>;

export const fmt = (n: number) => Math.round(n).toLocaleString("en-US");
export const sum = (ix: number[], arr: number[]) => ix.reduce((s, i) => s + arr[i], 0);

/** Same logic as the Python package: bottom-up table, then walk back. */
export function solveDP(w: number[], v: number[], W: number): number[] {
  const n = w.length, T = Array.from({ length: n + 1 }, () => new Int32Array(W + 1));
  for (let i = 1; i <= n; i++)
    for (let c = 0; c <= W; c++) {
      T[i][c] = T[i - 1][c];
      if (w[i - 1] <= c && T[i - 1][c - w[i - 1]] + v[i - 1] > T[i][c]) T[i][c] = T[i - 1][c - w[i - 1]] + v[i - 1];
    }
  const items: number[] = []; let c = W;
  for (let i = n; i > 0; i--) if (T[i][c] !== T[i - 1][c]) { items.push(i - 1); c -= w[i - 1]; }
  return items.reverse();
}

/** Best value per kg first; ties by larger value, then input order. */
export function solveGreedy(w: number[], v: number[], W: number): number[] {
  const order = w.map((_, i) => i).sort((a, b) => (v[b] / w[b] - v[a] / w[a]) || (v[b] - v[a]) || (a - b));
  let room = W; const items: number[] = [];
  for (const i of order) if (w[i] <= room) { items.push(i); room -= w[i]; }
  return items;
}

export const CATS = {
  food: { label: "Food", color: "#F59E0B" },
  water: { label: "Water", color: "#38BDF8" },
  shelter: { label: "Shelter", color: "#34D399" },
  health: { label: "Health", color: "#F472B6" },
  hygiene: { label: "Hygiene", color: "#A78BFA" },
  nutrition: { label: "Nutrition", color: "#FB923C" },
  energy: { label: "Energy", color: "#FACC15" },
} as const;
export type Cat = keyof typeof CATS;

export function category(label: string): Cat {
  const l = label.toLowerCase();
  if (/food/.test(l)) return "food"; if (/rutf/.test(l)) return "nutrition";
  if (/water|tablet|filter/.test(l)) return "water"; if (/tent|tarpaulin|blanket|kitchen/.test(l)) return "shelter";
  if (/medicine|rehydration|net/.test(l)) return "health"; if (/hygiene/.test(l)) return "hygiene"; return "energy";
}
export const CAT_OF = TRUCK.labels.map(category);
export const short = (i: number) => TRUCK.labels[i].split(" #")[0];
export function names(list: number[]) {
  const c: Record<string, number> = {};
  list.forEach((i) => (c[short(i)] = (c[short(i)] || 0) + 1));
  return Object.entries(c).map(([k, n]) => (n > 1 ? `${n} × ${k}` : k)).join(", ");
}

export function human(ns: number) {
  const s = ns / 1e9;
  if (ns < 1e3) return Math.round(ns) + " ns";
  if (s < 1e-3) return (ns / 1e3).toFixed(1) + " µs";
  if (s < 1) return (s * 1e3).toFixed(1) + " ms";
  if (s < 120) return s.toFixed(1) + " s";
  if (s < 7200) return (s / 60).toFixed(1) + " min";
  if (s < 172800) return (s / 3600).toFixed(1) + " h";
  if (s < 6.3e7) return (s / 86400).toFixed(1) + " days";
  const y = s / 3.15e7;
  if (y < 1e6) return fmt(y) + " years";
  if (y < 1.38e10) return (y / 1e6).toFixed(1) + "M years";
  return (y / 1.38e10).toFixed(1) + "× universe age";
}
