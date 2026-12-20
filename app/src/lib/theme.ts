import { useSyncExternalStore } from "react";
const read = () => (document.documentElement.classList.contains("dark") ? "dark" : "light") as "dark" | "light";
const subs = new Set<() => void>();
export function setTheme(t: "dark" | "light") {
  document.documentElement.classList.toggle("dark", t === "dark");
  try { localStorage.kt = t; } catch { /* private mode */ }
  subs.forEach((f) => f());
}
export function initTheme() {
  let t: string | undefined; try { t = localStorage.kt; } catch { /* */ }
  setTheme((t as "dark" | "light") || (matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark"));
}
export const useTheme = () => useSyncExternalStore((f) => (subs.add(f), () => subs.delete(f)), read);
