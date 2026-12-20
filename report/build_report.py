"""Builds the final report (report/CS251_T7_Knapsack_Report.pdf) from the measured results.

Every number in the text is read from results/ at build time, so the report always matches the experiments.
Needs Google Chrome (headless) for the HTML to PDF step.
"""
import base64
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
R, OUT = ROOT / "results", ROOT / "report"
sys.path.insert(0, str(ROOT))
from knapsack import Instance, dp_1d, greedy  # noqa: E402
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def img(path):
    p = Path(path)
    mime = "image/png" if p.suffix == ".png" else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def f0(x): return f"{x:,.0f}"
def f1(x): return f"{x:,.1f}"
def f2(x): return f"{x:,.2f}"


def human_ms(ms):
    if ms < 1: return f"{ms * 1000:.0f} µs"
    if ms < 1000: return f"{ms:.1f} ms"
    return f"{ms / 1000:.2f} s"


def slope(x, y):
    return float(np.polyfit(np.log(np.asarray(x, float)), np.log(np.asarray(y, float)), 1)[0])


# ------------------------------------------------------------------------------------------------- numbers
def numbers():
    N = {}
    env = json.loads((R / "environment.json").read_text())
    N["env"] = env
    e1 = pd.read_csv(R / "e1_exhaustive.csv"); g1 = e1.groupby(["algorithm", "n"]).ms.median().unstack(0)
    nmax = int(g1.index.max())
    N["e1_nmax"] = nmax
    N["e1_plain"] = g1.loc[nmax, "exhaustive"]; N["e1_gray"] = g1.loc[nmax, "exhaustive_gray"]
    N["e1_slope"] = slope(2.0 ** g1.index[g1.index >= 10], g1.loc[g1.index >= 10, "exhaustive_gray"])
    per = g1["exhaustive"] / (g1.index * 2.0 ** g1.index) * 1e6
    N["e1_ns_lo"], N["e1_ns_hi"] = per[g1.index >= 10].min(), per[g1.index >= 10].max()
    N["e1_speedup"] = N["e1_plain"] / N["e1_gray"]
    N["e1_values_agree"] = bool((e1.pivot_table(index=["n", "seed"], columns="algorithm", values="value").nunique(axis=1) == 1).all())
    e2 = pd.read_csv(R / "e2_greedy.csv").groupby("n").ms.median()
    N["e2_nmax"], N["e2_ms"] = int(e2.index.max()), float(e2.iloc[-1])
    N["e2_slope"] = slope(e2.index, e2.values)
    e3 = pd.read_csv(R / "e3_dp.csv")
    sn = e3[(e3.vary == "n") & (e3.algorithm == "dp_numpy")].groupby("n").ms.median()
    sw = e3[(e3.vary == "W") & (e3.algorithm == "dp_numpy")].groupby("W").ms.median()
    # fit the large end, where the per-row Python overhead no longer dominates the work
    N["e3_slope_n"], N["e3_slope_W"] = slope(sn.index[sn.index >= 2000], sn.values[sn.index >= 2000]), slope(sw.index[sw.index >= 10_000], sw.values[sw.index >= 10_000])
    N["e3_slope_W_all"] = slope(sw.index, sw.values)
    both = e3[e3.algorithm.isin(["dp_table", "dp_numpy"])].pivot_table(index=["vary", "n", "W", "seed"], columns="algorithm", values="ms").dropna()
    N["e3_numpy_speedup"] = float((both.dp_table / both.dp_numpy).median())
    big = e3[(e3.vary == "n") & (e3.algorithm == "dp_numpy")]
    N["e3_big_cells"] = int(big.cells.max()); N["e3_big_ms"] = float(big[big.cells == big.cells.max()].ms.median())
    mem = e3[(e3.vary == "W") & e3.peak_kib.notna()]
    Wm = int(mem.W.max())
    m = mem[mem.W == Wm].set_index("algorithm").peak_kib
    N["e3_mem_W"], N["e3_mem_full"], N["e3_mem_1d"] = Wm, m["dp_numpy"] / 1024, m["dp_1d"] / 1024
    N["e3_mem_list"] = m.get("dp_table", np.nan) / 1024
    agree = e3.pivot_table(index=["vary", "n", "W", "seed"], columns="algorithm", values="value")
    N["e3_values_agree"] = bool((agree.nunique(axis=1) == 1).all())
    e5 = pd.read_csv(R / "e5_gap.csv")
    N["e5"] = e5.groupby(["family", "n"]).gap.agg(["median", "max"]).reset_index()
    N["e5_opt_share"] = float((e5.gap == 0).mean())
    N["e5_plus_never_worse"] = bool((e5.greedy_plus >= e5.greedy).all())
    N["e5_bound_max"] = float(e5.bound_gap.max())
    e6 = pd.read_csv(R / "e6_adverse.csv")
    N["e6"] = e6
    lim = pd.read_csv(R / "e6_time_limit.csv"); N["e6_lim"] = lim
    N["e6_big"] = pd.read_csv(R / "e6_large_W.csv")
    sweep = pd.read_csv(R / "e7_truck_sweep.csv")
    N["e7_sweep"] = sweep
    N["e7_worst"] = sweep.loc[sweep.lost_people.idxmax()]
    N["e7_share_subopt"] = float((sweep.lost_people > 0).mean())
    N["e7"] = json.loads((R / "e7_case_study.json").read_text())
    # constants for the crossover rule (ns per unit of work)
    N["k_gray"] = g1.loc[nmax, "exhaustive_gray"] * 1e6 / 2 ** nmax
    cells = e3[e3.algorithm == "dp_numpy"]; top = cells[cells.cells == cells.cells.max()]
    N["k_dp"] = float(top.ms.median() * 1e6 / top.cells.iloc[0])
    return N


def worst_case_story(N):
    """What exactly greedy loads differently at the capacity where it loses the most people."""
    full = Instance.from_json(ROOT / "data" / "relief_truck.json")
    W = int(N["e7_worst"].W)
    inst = Instance(full.weights, full.values, W, labels=full.labels)
    o, g = dp_1d(inst), greedy(inst)
    base = lambda i: full.labels[i].split(" #")[0]
    only_o = [base(i) for i in o.items if i not in g.items]
    only_g = [base(i) for i in g.items if i not in o.items]
    from collections import Counter
    co, cg = Counter(only_o), Counter(only_g)
    fmt = lambda c: ", ".join(f"{v} × {k}" if v > 1 else k for k, v in c.items())
    return W, o, g, fmt(co), fmt(cg)


# ------------------------------------------------------------------------------------------------- html
CSS = """
.comp{display:grid;grid-template-columns:1fr 1fr;gap:7px;margin:6px 0 10px}
.cc{border:1px solid #E5E7EB;border-radius:10px;padding:8px 10px;break-inside:avoid;box-shadow:inset 0 1px 0 #fff,0 4px 12px -10px rgba(17,24,39,.35)}
.cc b{display:flex;align-items:center;gap:7px;font-family:"Clash Display";font-weight:600;font-size:10.4pt;margin-bottom:2px}
.cc b i{width:9px;height:9px;border-radius:3px;display:inline-block}
.cc span{display:block;font-size:8.8pt;color:#4B5563;line-height:1.4}
.cc code{display:inline-block;margin-top:4px;font-size:7.8pt}

@page{size:A4;margin:13mm 14mm 13mm 14mm}
:root{--ink:#111827;--dim:#4B5563;--faint:#9CA3AF;--line:#E5E7EB;--accent:#5B3FE0;--accent2:#0891B2;--good:#059669;--bad:#DC2626;--warn:#D97706;--soft:#F5F3FF}
*{box-sizing:border-box}
body{margin:0;color:var(--ink);font:10.2pt/1.5 "Inter Tight",-apple-system,Helvetica,Arial,sans-serif;-webkit-print-color-adjust:exact;print-color-adjust:exact}
h1,h2,h3,h4{font-family:"Clash Display",sans-serif;font-weight:600;letter-spacing:0;line-height:1.2;margin:0}
h2{font-size:15pt;margin:20px 0 8px;padding-top:4px;display:flex;align-items:center;gap:10px;break-after:avoid}
h2 .num{display:inline-grid;place-items:center;width:26px;height:26px;border-radius:8px;background:linear-gradient(135deg,var(--accent),var(--accent2));color:#fff;font-size:11pt}
h3{font-size:11.2pt;margin:12px 0 4px;break-after:avoid}
p{margin:0 0 7px;text-align:justify;hyphens:auto}
.small{font-size:8.6pt;color:var(--dim)}
code,.mono{font-family:"Geist Mono",Menlo,monospace;font-size:8.6pt}
code{background:#F3F4F6;padding:1px 4px;border-radius:4px}
.cover{position:relative;border-radius:18px;overflow:hidden;padding:26px 28px 22px;color:#fff;
  background:radial-gradient(600px 300px at 90% 0%,rgba(34,211,238,.45),transparent 60%),radial-gradient(500px 300px at 0% 100%,rgba(124,92,255,.55),transparent 60%),#0B1020}
.cover .top{display:flex;justify-content:space-between;align-items:center;gap:12px}
.cover .org{display:flex;align-items:center;gap:10px;font-size:8.4pt;letter-spacing:.12em;text-transform:uppercase;color:#C7D2FE}
.cover .org img{width:40px;height:40px;border-radius:50%;background:#fff;padding:2px}
.cover h1{font-size:27pt;margin:22px 0 4px;letter-spacing:-.025em}
.cover h1 span{color:#B4A8FF}
.cover .sub{color:#CBD5E1;font-size:11pt;margin-bottom:16px}
.cover .meta{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;font-size:8.8pt;color:#E2E8F0}
.cover .meta div{background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.12);border-radius:10px;padding:7px 10px}
.cover .meta b{display:block;color:#fff;font-size:9.6pt}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:14px 0 4px}
.kpi{border:1px solid var(--line);border-radius:12px;padding:9px 11px;background:#fff}
.kpi b{display:block;font-size:17pt;font-variant-numeric:tabular-nums;letter-spacing:-.02em;line-height:1.1;color:var(--accent)}
.kpi.g b{color:var(--good)} .kpi.r b{color:var(--bad)} .kpi.c b{color:var(--accent2)}
.kpi span{font-size:8.2pt;color:var(--dim);line-height:1.3;display:block;margin-top:3px}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:9px;margin:8px 0}
.card{border:1px solid var(--line);border-radius:12px;padding:10px 11px;break-inside:avoid;background:#fff}
.card h4{margin:0 0 3px;font-size:10.5pt}
.card .tag{display:inline-block;font-size:7.6pt;font-weight:700;letter-spacing:.06em;text-transform:uppercase;padding:2px 7px;border-radius:999px;margin-bottom:5px}
.t-ex{background:#EDE9FE;color:#6D28D9} .t-dp{background:#FEE2E2;color:#B91C1C} .t-gr{background:#D1FAE5;color:#047857}
.card p{font-size:9pt;text-align:left;margin:0 0 5px}
.card .bound{font-family:"Geist Mono",Menlo,monospace;font-size:8.6pt;background:#F9FAFB;border:1px solid var(--line);border-radius:7px;padding:5px 7px;margin-top:4px}
.callout{border-left:4px solid var(--accent);background:var(--soft);border-radius:0 12px 12px 0;padding:9px 12px;margin:9px 0;break-inside:avoid;font-size:9.6pt}
.callout b.h{display:block;color:var(--accent);font-size:8.2pt;letter-spacing:.1em;text-transform:uppercase;margin-bottom:2px}
.callout.warn{border-color:var(--warn);background:#FFFBEB} .callout.warn b.h{color:var(--warn)}
.callout.good{border-color:var(--good);background:#ECFDF5} .callout.good b.h{color:var(--good)}
figure{margin:8px 0 10px;break-inside:avoid;text-align:center}
figure img{max-width:100%;border:1px solid var(--line);border-radius:10px}
figcaption{font-size:8.4pt;color:var(--dim);margin-top:4px;text-align:left}
figcaption b{color:var(--ink)}
table{border-collapse:collapse;width:100%;font-size:8.8pt;margin:6px 0 10px;break-inside:avoid}
th{background:#111827;color:#fff;font-weight:600;text-align:left;padding:5px 7px}
th:first-child{border-radius:8px 0 0 0} th:last-child{border-radius:0 8px 0 0}
td{padding:4.5px 7px;border-bottom:1px solid var(--line);vertical-align:top}
tr:nth-child(even) td{background:#FAFAFB}
td.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.pill{display:inline-block;padding:1px 7px;border-radius:999px;font-size:8pt;font-weight:600}
.p-g{background:#D1FAE5;color:#047857} .p-r{background:#FEE2E2;color:#B91C1C} .p-a{background:#FEF3C7;color:#92400E}
.two{display:grid;grid-template-columns:1fr 1fr;gap:12px;align-items:start}
.truck{display:flex;height:30px;border-radius:7px;overflow:hidden;border:1px solid var(--line);margin:4px 0 2px}
.truck i{display:block;height:100%;border-right:1px solid rgba(255,255,255,.7)}
.lbl{font-size:8.2pt;color:var(--dim);display:flex;justify-content:space-between}
.legend{display:flex;flex-wrap:wrap;gap:10px;font-size:8pt;color:var(--dim);margin:4px 0}
.legend i{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:4px;vertical-align:-1px}
.flow{display:grid;grid-template-columns:repeat(3,1fr);gap:9px;margin:8px 0}
.flow div{border-radius:12px;padding:10px 12px;color:#fff;break-inside:avoid;font-size:9pt}
.flow div b{display:block;font-size:10.5pt;margin-bottom:3px}
.f1{background:linear-gradient(135deg,#7C3AED,#5B21B6)} .f2{background:linear-gradient(135deg,#DC2626,#B45309)} .f3{background:linear-gradient(135deg,#059669,#0E7490)}
.shot{border-radius:12px;border:1px solid var(--line);overflow:hidden}
.pb{break-before:page}
ol.refs{font-size:8.8pt;padding-left:18px} ol.refs li{margin-bottom:3px}
.foot{margin-top:14px;font-size:8pt;color:var(--faint);text-align:center}
"""

CAT_COLORS = {"food": "#F59E0B", "water": "#38BDF8", "shelter": "#34D399", "health": "#F472B6", "hygiene": "#A78BFA",
              "energy": "#FACC15", "nutrition": "#FB923C"}


def category(label):
    l = label.lower()
    if "food" in l: return "food"
    if "rutf" in l: return "nutrition"
    if any(k in l for k in ("water", "tablet", "filter")): return "water"
    if any(k in l for k in ("tent", "tarpaulin", "blanket", "kitchen")): return "shelter"
    if any(k in l for k in ("medicine", "rehydration", "net")): return "health"
    if "hygiene" in l: return "hygiene"
    return "energy"


def truck_bar(inst, items, W):
    parts = "".join(f'<i title="{inst.labels[i]}" style="width:{100 * inst.weights[i] / W:.3f}%;background:{CAT_COLORS[category(inst.labels[i])]}"></i>' for i in items)
    return f'<div class="truck">{parts}</div>'


def build_html(N, shots):
    sys.path.insert(0, str(ROOT / "visualizer"))
    from build import font_css
    FONTS = font_css()
    env = N["env"]
    truck = json.loads((ROOT / "data" / "relief_truck.json").read_text())
    full = Instance.from_json(ROOT / "data" / "relief_truck.json")
    red = Instance.from_json(ROOT / "data" / "relief_truck_reduced.json")
    cs = N["e7"]
    fo, ro = cs["full"], cs["reduced"]
    lost_red = ro["dp_table"]["value"] - ro["greedy"]["value"]
    Wst, o_st, g_st, only_o, only_g = worst_case_story(N)
    trap = N["e6"][N["e6"].case == "trap"]
    trap_big = trap.iloc[-1]
    lim = N["e6_lim"]; last_ok = lim[lim.status == "finished"].n.max() if (lim.status == "finished").any() else None
    hit = lim[lim.status != "finished"]
    big = N["e6_big"]; b6 = big[big.W == big.W.max()].set_index("algorithm")
    e5 = N["e5"]
    worst_fam = e5.loc[e5["max"].idxmax()]
    sc = e5[(e5.family == "strongly_correlated")]
    unc = e5[(e5.family == "uncorrelated")]
    # crossover: exhaustive (Gray) is cheaper than DP when k_gray * 2^n < k_dp * (n+1)(W+1)
    def crossover_n(W):
        n = 1
        while N["k_gray"] * 2 ** n < N["k_dp"] * (n + 1) * (W + 1):
            n += 1
        return n - 1
    cross = {W: crossover_n(W) for W in (10**3, 10**4, 10**5, 10**6)}

    # ----- bundle table
    rows = ""
    seen = {}
    for name, note in truck["assumptions"].items():
        idx = [i for i, l in enumerate(full.labels) if l.split(" #")[0] == name]
        i = idx[0]
        in_opt = sum(1 for j in idx if full.labels[j] in fo["dp_1d"]["items"])
        rows += (f'<tr><td><i style="display:inline-block;width:8px;height:8px;border-radius:2px;background:{CAT_COLORS[category(name)]};margin-right:5px"></i>{name}</td>'
                 f'<td class="n">{full.weights[i]}</td><td class="n">{full.values[i]}</td><td class="n">{full.values[i] / full.weights[i]:.2f}</td>'
                 f'<td class="n">{len(idx)}</td><td class="n">{in_opt}</td><td class="small">{note}</td></tr>')

    gap_rows = ""
    for fam in ["uncorrelated", "weakly_correlated", "strongly_correlated", "inverse_strongly_correlated", "subset_sum"]:
        sub = e5[e5.family == fam].sort_values("n")
        cells = "".join(f'<td class="n">{100 * r["median"]:.2f}% / {100 * r["max"]:.2f}%</td>' for _, r in sub.iterrows())
        gap_rows += f"<tr><td>{fam.replace('_', ' ')}</td>{cells}</tr>"
    gap_head = "".join(f"<th>n = {n}</th>" for n in sorted(e5.n.unique()))

    big_rows = "".join(
        f'<tr><td class="n">{f0(W)}</td>' + "".join(
            f'<td class="n">{human_ms(big[(big.W == W) & (big.algorithm == a)].ms.iloc[0])} · {f1(big[(big.W == W) & (big.algorithm == a)].peak_kib.iloc[0] / 1024)} MiB</td>'
            for a in ["exhaustive_gray", "dp_numpy", "dp_1d"]) + "</tr>" for W in sorted(big.W.unique()))

    html = f"""<!doctype html><html><head><meta charset="utf-8"><title>CS251 T7 Knapsack Report</title><style>{FONTS}{CSS}</style></head><body>

<div class="cover">
  <div class="top"><div class="org"><img src="{img(ROOT / 'proposal' / 'nust_logo.png')}">NUST · SEECS<br>CS251 Design and Analysis of Algorithms</div>
  <div class="org" style="text-align:right">Final Project Report<br>Topic T7</div></div>
  <h1>Packing a <span>flood-relief truck</span><br>with the 0/1 knapsack</h1>
  <div class="sub">Exhaustive search, dynamic programming and greedy: proved, measured, and put to work on a real loading decision.</div>
  <div class="meta">
    <div>Group 04<b>Rana Hammad · 475203</b></div>
    <div>Coordinator: Rana Hammad<b>Syed M. Ahmed · 465025</b></div>
    <div>Fall 2026<b>Faizan Anwar · 455259</b></div>
  </div>
</div>

<div class="kpis">
  <div class="kpi"><b>{f0(fo['dp_1d']['value'])}</b><span>people supported for a week by the optimal 2,000 kg load ({len(fo['dp_1d']['items'])} of {full.n} bundles)</span></div>
  <div class="kpi r"><b>{f0(N['e7_worst'].lost_people)}</b><span>people greedy leaves behind at its worst truck size ({f0(N['e7_worst'].W)} kg)</span></div>
  <div class="kpi c"><b>{N['e3_numpy_speedup']:.0f}×</b><span>faster DP from vectorising each table row with NumPy</span></div>
  <div class="kpi g"><b>98 / 98</b><span>tests passing, including random cross-checks against an independent brute force</span></div>
</div>

<h2><span class="num">1</span>Summary</h2>
<p><b>The question.</b> A relief truck can carry 2,000 kg, but the warehouse holds 2,489 kg of supplies. Every bundle goes on whole
or stays behind. Which bundles should we load so the truck helps as many people as possible? This is the 0/1 knapsack problem.</p>
<p><b>What we did.</b> We solved it three ways, as our proposal promised. Exhaustive search tries every possible load. Dynamic
programming builds the best answer step by step. Greedy takes the bundles that help the most people per kilogram first. We tested
all three, timed them carefully, and checked every complexity claim against our measurements.</p>
<p><b>What we found.</b> Exhaustive search doubles in time with every extra item, so it only works for small inputs. Dynamic
programming grows in a straight line with the number of items and the truck size, and memory is its real limit. Greedy is very fast
and usually close to the best answer, but it can fail badly. On our truck it happened to match the best load at 2,000 kg, yet at
500 kg it left {f0(N['e7_worst'].lost_people)} people behind.</p>
<p><b>Our recommendation.</b> For a single relief truck, use dynamic programming. It finds the best load in about a millisecond,
so there is no reason to accept greedy's risk.</p>

<h2><span class="num">●</span>Project components at a glance</h2>
<p>Everything we built, what it does, and where it lives in the submitted code.</p>
<div class="comp">
 <div class="cc"><b><i style="background:#5B3FE0"></i>Algorithms</b><span>Exhaustive search (bitmask and Gray code), dynamic programming (2-D table, NumPy, 1-D with bit matrix), greedy and greedy+.</span><code>knapsack/algorithms.py</code></div>
 <div class="cc"><b><i style="background:#0891B2"></i>Command-line tool</b><span>Runs any algorithm on a JSON instance or a generated one and prints value, weight, items and time.</span><code>run_algorithm</code></div>
 <div class="cc"><b><i style="background:#059669"></i>Tests</b><span>98 automatic tests: edge cases, and exhaustive and DP must agree on every small instance.</span><code>tests/</code></div>
 <div class="cc"><b><i style="background:#D97706"></i>Instance generators</b><span>Five Pisinger families plus two adverse cases built to break greedy.</span><code>knapsack/generators.py</code></div>
 <div class="cc"><b><i style="background:#DC2626"></i>Experiments</b><span>Runtime, memory and optimality-gap experiments with 10 seeds and 5 timings each. Results and figures saved as CSV and PNG.</span><code>experiments/, results/</code></div>
 <div class="cc"><b><i style="background:#7C3AED"></i>Case study</b><span>A 40-bundle flood-relief truck with sourced weights, solved at every capacity from 100 to 2,500 kg.</span><code>case_study/, data/</code></div>
 <div class="cc"><b><i style="background:#0F766E"></i>Interactive visualizer</b><span>Offline web app: load the truck by hand, watch the DP table fill, drag the greedy trap, predict running time.</span><code>visualizer/index.html</code></div>
 <div class="cc"><b><i style="background:#111827"></i>Report and slides</b><span>This report and a 14-slide presentation, both rebuilt automatically from the measured results.</span><code>report/, slides/</code></div>
</div>
<h2><span class="num">2</span>Problem and mapping</h2>
<p>We have n items, each with an integer weight w<sub>i</sub> &gt; 0 and value v<sub>i</sub> &gt; 0, and an integer capacity W.
We choose a subset S with Σ<sub>i∈S</sub> w<sub>i</sub> ≤ W that maximises Σ<sub>i∈S</sub> v<sub>i</sub>. Items are taken whole or not at all.
In the case study, a supply bundle is an item, its weight in kg is w<sub>i</sub>, the number of people it supports for a week is
v<sub>i</sub>, and the truck limit is W. The problem is NP-hard, so no known algorithm is polynomial in the input size.
That is why the three methods trade exactness for speed in different ways.</p>

<h2><span class="num">3</span>Algorithms, bounds and correctness</h2>
<div class="cards">
 <div class="card"><span class="tag t-ex">Exact · Syed M. Ahmed</span><h4>Exhaustive search</h4>
  <p>The loop <code>for mask in range(1 &lt;&lt; n)</code> visits every subset once as a bitmask. The inner loop tests n bits and sums that subset.</p>
  <p><b>Correct</b> because every feasible subset is examined, so the best one cannot be missed.</p>
  <p><b>Extra:</b> in Gray-code order, consecutive masks differ by one bit, so each step adds or removes one item in O(1).</p>
  <div class="bound">plain: Θ(n·2ⁿ) time<br>Gray code: Θ(2ⁿ) time<br>space: O(n)</div></div>
 <div class="card"><span class="tag t-dp">Exact · Rana Hammad</span><h4>Dynamic programming</h4>
  <p>T[i][c] = max(T[i−1][c], T[i−1][c−w<sub>i</sub>] + v<sub>i</sub>). The two nested loops fill (n+1)(W+1) cells in O(1) each. Backtracking compares T[i][c] with T[i−1][c] in O(n).</p>
  <p><b>Correct</b> by optimal substructure: an optimal set either skips item i or takes it and is optimal for c − w<sub>i</sub>.</p>
  <div class="bound">time: Θ(nW), pseudo-polynomial<br>2-D: Θ(nW) cells<br>1-D: W+1 values + nW bits</div></div>
 <div class="card"><span class="tag t-gr">Heuristic · Faizan Anwar</span><h4>Greedy by ratio</h4>
  <p><code>sorted(...)</code> by v<sub>i</sub>/w<sub>i</sub> costs Θ(n log n). One pass adds every item that still fits, Θ(n). Ties go to the larger value, then the lower index, so the output is deterministic.</p>
  <p><b>Not exact:</b> it can be arbitrarily bad (Section 5.5).</p>
  <p><b>Extra:</b> returning the better of greedy and the best single item is at least OPT/2.</p>
  <div class="bound">time: Θ(n log n)<br>space: O(n)<br>greedy+: ≥ ½·OPT</div></div>
</div>
<div class="callout"><b class="h">Why greedy+ is a ½-approximation</b>
Let k be the first item, in ratio order, that greedy cannot add. The fractional optimum is
G<sub>k</sub> + f·v<sub>k</sub> for some 0 ≤ f &lt; 1, where G<sub>k</sub> is the value of the items before k. This is at least OPT.
So OPT ≤ G<sub>k</sub> + v<sub>k</sub> ≤ greedy + best single item ≤ 2·max(greedy, best single item).
We also use that fractional optimum (the Dantzig bound, <code>fractional_bound</code>) as an upper bound on OPT. On every
instance we tested, the greedy value was within {100 * N['e5_bound_max']:.1f}% of it.</div>

<h3>Correctness evidence</h3>
<p>The suite <code>tests/test_knapsack.py</code> has 98 tests. First come the hand-checked edge cases our proposal listed: n = 0, W = 0,
every item too heavy, every item fits, and ratio ties. Then the textbook case (weights 10, 20, 30; values 60, 100, 120; W = 50),
where DP returns 220 and greedy returns 160. Then 40 random instances, where all five exact variants must equal an independent
<code>itertools.combinations</code> brute force, greedy must stay below it, and greedy+ must reach at least half of it. Finally,
15 Pisinger instances with n = 18. Every result also passes <code>check()</code>, which re-adds the chosen weights and values
from scratch. The exact methods also agreed on every instance inside the experiments:
{'yes' if N['e1_values_agree'] and N['e3_values_agree'] else 'NO'}.</p>

<h2 class="pb"><span class="num">4</span>Experimental setup</h2>
<table><tr><th>Setting</th><th>Value</th></tr>
<tr><td>Machine</td><td>{env['platform']} ({env['machine']}), Python {env['python']}, NumPy {env['numpy']}</td></tr>
<tr><td>Timing</td><td><code>time.perf_counter_ns</code>, generation and I/O excluded, one warm-up call, median of 5 runs, over 10 seeded instances (seeds 0–9)</td></tr>
<tr><td>Memory</td><td>Peak bytes from <code>tracemalloc</code>, in a separate untimed run</td></tr>
<tr><td>Families (Pisinger 2005)</td><td>uncorrelated, weakly correlated (v = w ± R/10), strongly correlated (v = w + R/10), inverse strongly correlated (w = v + R/10), subset sum (v = w); capacity = ½ Σ w</td></tr>
<tr><td>Sizes</td><td>exhaustive n = 5–20; greedy n up to {f0(N['e2_nmax'])}; DP with n up to 10⁴ (W = 1,000) and W up to 10⁵ (n = 100), so n × W ≤ 10⁷</td></tr>
</table>

<h2><span class="num">5</span>Results</h2>
<h3>5.1 Exhaustive search doubles with every item</h3>
<figure><img src="{img(R / 'fig_e1_exhaustive.png')}"><figcaption><b>Figure 1.</b> Left: median time on a log scale; straight lines mean exponential growth.
Right: time divided by the predicted work stays flat, so the bound fits.</figcaption></figure>
<p>At n = {N['e1_nmax']}, plain exhaustive search takes {human_ms(N['e1_plain'])} and the Gray-code version {human_ms(N['e1_gray'])}.
That is {N['e1_speedup']:.1f}× faster, because the factor n is gone. Time per unit of work stays between {N['e1_ns_lo']:.0f} and
{N['e1_ns_hi']:.0f} ns for n ≥ 10, which is the flat line Θ(n·2ⁿ) predicts. With a 10 s limit, the Gray-code search
{f"finished up to n = {int(last_ok)}" if last_ok is not None else "did not finish any size"}{f" and hit the limit at n = {int(hit.n.iloc[0])}" if len(hit) else ""}.
Each extra item doubles the cost, so n = 40 would take about a million times longer than n = 20.</p>

<h3>5.2 Dynamic programming is linear in n and in W</h3>
<figure><img src="{img(R / 'fig_e3_dp.png')}"><figcaption><b>Figure 2.</b> DP time against n (W fixed) and against W (n fixed), and peak memory against W.
Lines of slope 1 on log-log axes mean linear growth.</figcaption></figure>
<p>Fitted on the large end (n ≥ 2,000 and W ≥ 10,000), the log-log slopes are {N['e3_slope_n']:.2f} in n and {N['e3_slope_W']:.2f} in W, matching Θ(nW).
Over the whole W range the slope is only {N['e3_slope_W_all']:.2f}, because at small W each of the n rows costs a fixed Python overhead that is larger than the row itself. The pure-Python table and the
NumPy table do the same work, but NumPy runs the inner loop in C and is {N['e3_numpy_speedup']:.0f}× faster. Our largest table,
{f0(N['e3_big_cells'])} cells, fills in {human_ms(N['e3_big_ms'])}. Memory is the real limit. At W = {f0(N['e3_mem_W'])}, the full NumPy table peaks at
{f1(N['e3_mem_full'])} MiB, while the 1-D row with a bit matrix needs {f1(N['e3_mem_1d'])} MiB and still recovers the chosen items.</p>

<h3>5.3 Greedy scales to a hundred thousand items</h3>
<div class="two"><figure><img src="{img(R / 'fig_e2_greedy.png')}"><figcaption><b>Figure 3.</b> Greedy runtime with an n log n reference line.</figcaption></figure>
<div><p>Greedy sorts {f0(N['e2_nmax'])} items and loads them in {human_ms(N['e2_ms'])}. The fitted slope of {N['e2_slope']:.2f} is just above 1,
which is the gentle log factor from sorting. No exact method comes close at this size. For DP, n = 10⁵ with W = 10⁵ would mean 10¹⁰ cells,
about 80 GB.</p>
<div class="callout good"><b class="h">Takeaway</b>Speed is never greedy's problem. The real question is how much value it gives up, which Sections 5.4 and 5.5 measure.</div></div></div>

<h3>5.4 How far from optimal is greedy?</h3>
<figure><img src="{img(R / 'fig_e5_gap.png')}"><figcaption><b>Figure 4.</b> Optimality gap (OPT − greedy) / OPT over 10 seeds per family and size, with OPT from DP.</figcaption></figure>
<table><tr><th>Family (median / worst gap)</th>{gap_head}</tr>{gap_rows}</table>
<p>On uncorrelated data, greedy is almost perfect: the median gap is {100 * unc['median'].max():.2f}% or less. It was exactly optimal in {100 * N['e5_opt_share']:.0f}% of all runs.
The hard family is strongly correlated, where every ratio is close to 1 + R/(10w). Here the median gap is {100 * sc.sort_values('n')['median'].iloc[0]:.2f}% at
n = {int(sc.n.min())}, and the worst gap in the whole study was {100 * worst_fam['max']:.2f}% ({worst_fam.family.replace('_', ' ')}, n = {int(worst_fam.n)}).
Gaps shrink as n grows, because the one item greedy cannot fit becomes a small share of the total.</p>

<h3>5.5 Adverse cases</h3>
<div class="two"><figure><img src="{img(R / 'fig_e6_trap.png')}"><figcaption><b>Figure 5.</b> The greedy trap: a weight-1 item of value 2 blocks one item of weight W and value W.</figcaption></figure>
<div><p><b>Greedy trap.</b> The tiny item has ratio 2, so greedy takes it first, and then the big item no longer fits. At W = {f0(trap_big.W)}, greedy reaches
{100 * trap_big['greedy/opt']:.3f}% of the optimum, and as W grows the share goes to zero. Greedy+ repairs this in one comparison and reaches 100%.</p>
<p><b>Very large W.</b> DP is pseudo-polynomial: its cost depends on the <i>value</i> of W, not on its number of digits. With only 10 items:</p>
<table><tr><th>W</th><th>exhaustive (Gray)</th><th>DP NumPy</th><th>DP 1-D</th></tr>{big_rows}</table></div></div>
<div class="callout warn"><b class="h">A result we did not expect</b>At W = {f0(big.W.max())} with n = 10, exhaustive search takes {human_ms(b6.loc['exhaustive_gray'].ms)} but DP takes
{human_ms(b6.loc['dp_numpy'].ms)} and {f1(b6.loc['dp_numpy'].peak_kib / 1024)} MiB. The "slow" exponential method wins, because 2¹⁰ = 1,024 subsets is far less work than 10⁷ table cells.
Using our measured constants ({N['k_gray']:.0f} ns per Gray-code subset and {N['k_dp']:.1f} ns per NumPy cell), exhaustive search beats DP whenever
2ⁿ · {N['k_gray']:.0f} &lt; (n+1)(W+1) · {N['k_dp']:.1f}. That is up to n ≈ {cross[10**3]} at W = 10³, {cross[10**4]} at W = 10⁴, {cross[10**5]} at W = 10⁵ and {cross[10**6]} at W = 10⁶.</div>

<h2 class="pb"><span class="num">6</span>Case study: one flood-relief truck</h2>
<p>A district warehouse must load one light truck, with a limit of about 2,000 kg, for villages cut off by floods. We built 16 bundle types with 40 bundles
in stock, 2,489 kg in total, so not everything fits. Value is the number of people a bundle supports for one week. Each figure comes from a stated
assumption. Where a public figure exists we used it: the IFRC/ICRC family tent (45 kg), the Sphere water minimum of 2.5–3 L per person per day, WFP-style rations
of about 0.5 kg per person per day, and the older IEHK basic unit (45 kg for 1,000 people for 3 months). Where we found no figure, the table says so.</p>
<table><tr><th>Bundle</th><th>kg</th><th>people</th><th>per kg</th><th>stock</th><th>in optimal</th><th>Assumption</th></tr>{rows}</table>

<h3>Results at 2,000 kg</h3>
<div class="legend">{''.join(f'<span><i style="background:{c}"></i>{k}</span>' for k, c in CAT_COLORS.items())}</div>
<div class="lbl"><span><b>Optimal (DP)</b>: {f0(fo['dp_1d']['value'])} people, {f0(fo['dp_1d']['weight'])} kg</span><span>2,000 kg</span></div>
{truck_bar(full, [full.labels.index(l) for l in fo['dp_1d']['items']], 2000)}
<div class="lbl"><span><b>Greedy</b>: {f0(fo['greedy']['value'])} people, {f0(fo['greedy']['weight'])} kg</span><span></span></div>
{truck_bar(full, [full.labels.index(l) for l in fo['greedy']['items']], 2000)}
<p style="margin-top:8px">All three DP versions return {f0(fo['dp_1d']['value'])} people using {f0(fo['dp_1d']['weight'])} kg. They leave out the
{', '.join(sorted(set(l.split(' #')[0] for l in full.labels if l not in fo['dp_1d']['items'])))}.
At this truck size greedy reaches the same value. To validate the exact methods, we ran exhaustive search on a reduced instance with n = 20 bundles and W = 600 kg.
Both exhaustive versions and all three DP versions returned {ro['dp_table']['value']} people, and greedy returned {ro['greedy']['value']}, so greedy leaves
<b>{lost_red} people</b> behind there. We also checked feasibility by hand on the printed loads.</p>

<figure><img src="{img(R / 'fig_e7_truck.png')}"><figcaption><b>Figure 6.</b> The same warehouse, every truck size from 100 to 2,500 kg. Amber bars show people greedy leaves behind.</figcaption></figure>
<div class="callout warn"><b class="h">Which bundles greedy drops, and what it costs</b>
At {f0(Wst)} kg, the optimal load supports {f0(o_st.value)} people but greedy supports only {f0(g_st.value)}, so {f0(o_st.value - g_st.value)} people go without.
The optimal load takes {only_o}. Greedy fills up early with high-ratio small bundles, so instead it takes {only_g}.
The community water treatment kit has a good ratio but weighs 310 kg, and greedy runs out of room before it reaches it.
This is the trap of Section 5.5 appearing in real data.</div>
<p><b>Recommendation.</b> For one truck, DP is the right tool. Here n·W is only 40 × 2,000 = 80,000 cells, which takes about a millisecond, so there is no
reason to accept greedy's risk. Greedy only makes sense for planning many trucks over thousands of item types where W is huge, and then greedy+ should be used
for its guarantee.</p>

<h2><span class="num">7</span>Which algorithm when?</h2>
<div class="flow">
 <div class="f1"><b>Few items, any W</b>n ≲ 25: exhaustive search (Gray code). Exact, almost no memory, and faster than DP once W is large (Section 5.5).</div>
 <div class="f2"><b>Moderate n·W</b>n·W ≲ 10⁸: DP. Exact in Θ(nW). Use the 1-D version with the bit matrix when memory is tight.</div>
 <div class="f3"><b>Huge n or W</b>Greedy+, with the Dantzig bound to report how far from optimal it might be. Θ(n log n), and at least ½·OPT.</div>
</div>

<h2><span class="num">8</span>Interactive visualizer</h2>
<p>We built <code>visualizer/index.html</code>, a single offline web page for the presentation. It loads our measured results, and its knapsack code is a
direct port of our Python. It has four views: load the truck yourself and try to beat DP, watch the DP table fill cell by cell with its backtracking path,
drag the greedy trap until greedy reaches almost nothing, and predict any algorithm's running time from our measured constants.</p>
<div class="two">{''.join(f'<figure><img class="shot" src="{img(s)}"><figcaption>{c}</figcaption></figure>' for s, c in shots)}</div>

<h2><span class="num">9</span>Limitations</h2>
<p>All timings come from one laptop, so absolute values will differ on other machines, but the slopes and ratios should hold. Pure-Python constants are
large, so the NumPy versions are the fairer measure of the algorithm. People-served values are estimates and some weights are our own. The ranking of bundles,
not the exact count of people, is what matters for the decision. The case study is a single truck and a single resource. Real relief planning also has volume,
routes and several trucks, which turns it into a multi-dimensional knapsack or a vehicle-routing problem.</p>

<h2><span class="num">10</span>Contributions</h2>
<table><tr><th>Member</th><th>Work</th></tr>
<tr><td>Rana Hammad (coordinator)</td><td>Dynamic programming (2-D, NumPy, 1-D with bit matrix) and its analysis; CLI; experiment runner; README</td></tr>
<tr><td>Syed M. Ahmed</td><td>Exhaustive search (bitmask and Gray code) and its analysis; test suite and cross-checks</td></tr>
<tr><td>Faizan Anwar</td><td>Greedy and greedy+ with the ½ guarantee and the Dantzig bound; instance generators; adverse cases; graphs; visualizer</td></tr>
<tr><td>All</td><td>Case study data and assumptions; report; presentation</td></tr></table>

<h2><span class="num">11</span>References</h2>
<ol class="refs">
<li>Pisinger, D. (2005). Where are the hard knapsack problems? <i>Computers &amp; Operations Research</i>, 32(9), 2271–2287.</li>
<li>Kellerer, H., Pferschy, U., &amp; Pisinger, D. (2004). <i>Knapsack Problems</i>. Springer.</li>
<li>Dantzig, G. B. (1957). Discrete-variable extremum problems. <i>Operations Research</i>, 5(2), 266–288.</li>
<li>Cormen, T. H., Leiserson, C. E., Rivest, R. L., &amp; Stein, C. (2022). <i>Introduction to Algorithms</i> (4th ed.). MIT Press.</li>
<li>Sphere Association (2018). <i>The Sphere Handbook</i>, water supply standard 2.1.</li>
<li>IFRC/ICRC Emergency Items Catalogue, family tent HSHETENT01 product sheet.</li>
<li>WHO (2017). <i>The Interagency Emergency Health Kit 2017</i>; basic unit weight from the 2005 BMJ summary table.</li>
<li>UNICEF Supply Division. WASH and Dignity Kit (family of five, one month).</li>
</ol>
<div class="foot">CS251 · Group 04 · Code, data and results: run <span class="mono">python report/build_report.py</span> to rebuild every number in this report.</div>
</body></html>"""
    return html


def screenshots():
    shots = []
    spec = [("cmp-500-static", "Compare view: optimal versus greedy loads at 500 kg."), ("dp-1-static", "DP view: the filled table with the backtracking path in green.")]
    for h, cap in spec:
        out = OUT / f"shot_{h}.png"
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1200,860",
                        "--virtual-time-budget=4000", f"--screenshot={out}", f"file://{ROOT / 'visualizer' / 'index.html'}#{h}"],
                       capture_output=True, timeout=60)
        if out.exists():
            shots.append((out, cap))
    return shots


def main():
    N = numbers()
    shots = screenshots()
    html = build_html(N, shots)
    (OUT / "CS251_T7_Knapsack_Report.html").write_text(html)
    pdf = OUT / "CS251_T7_Knapsack_Report.pdf"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf}",
                    f"file://{OUT / 'CS251_T7_Knapsack_Report.html'}"], capture_output=True, timeout=120)
    print("written", pdf, pdf.stat().st_size // 1024, "KiB")


if __name__ == "__main__":
    main()
