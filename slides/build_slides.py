"""Builds the presentation (slides/CS251_T7_Knapsack_Slides.pdf, 16:9) from the measured results."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "report")); sys.path.insert(0, str(ROOT / "visualizer"))
from build_report import numbers, img, human_ms, f0, f1, worst_case_story, CHROME  # noqa: E402
from build import font_css  # noqa: E402

R, OUT = ROOT / "results", ROOT / "slides"

ICONS = {
    "truck": '<path d="M14 18V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v11a1 1 0 0 0 1 1h2"/><path d="M15 18H9"/><path d="M19 18h2a1 1 0 0 0 1-1v-3.65a1 1 0 0 0-.22-.624l-3.48-4.35A1 1 0 0 0 17.52 8H14"/><circle cx="17" cy="18" r="2"/><circle cx="7" cy="18" r="2"/>',
    "grid": '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M3 15h18M9 3v18M15 3v18"/>',
    "alert": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4M12 17h.01"/>',
    "gauge": '<path d="m12 14 4-4"/><path d="M3.34 19a10 10 0 1 1 17.32 0"/>',
    "box": '<path d="M11 21.73a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73z"/><path d="M12 22V12"/><path d="m3.3 7 7.7 4.73a2 2 0 0 0 2 0L20.7 7"/>',
    "layers": '<path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/><path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/>',
    "zap": '<path d="M4 14a1 1 0 0 1-.78-1.63l9.9-10.2a.5.5 0 0 1 .86.46l-1.92 6.02A1 1 0 0 0 13 10h7a1 1 0 0 1 .78 1.63l-9.9 10.2a.5.5 0 0 1-.86-.46l1.92-6.02A1 1 0 0 0 11 14z"/>',
    "shield": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>',
    "weight": '<circle cx="12" cy="5" r="3"/><path d="M6.5 8a2 2 0 0 0-1.9 1.46L2.1 18.5A2 2 0 0 0 4 21h16a2 2 0 0 0 1.93-2.54L19.4 9.5A2 2 0 0 0 17.48 8Z"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "chart": '<path d="M3 3v16a2 2 0 0 0 2 2h16"/><path d="m19 9-5 5-4-4-3 3"/>',
    "cursor": '<path d="M4.04 4.66a.5.5 0 0 1 .62-.62l15.5 5.5a.5.5 0 0 1-.08.96l-6.47 1.3a2 2 0 0 0-1.57 1.57l-1.3 6.47a.5.5 0 0 1-.96.08z"/>',
    "memory": '<path d="M6 19v-3M10 19v-3M14 19v-3M18 19v-3M8 11V9M16 11V9M12 11V9"/><path d="M2 15h20"/><path d="M2 7a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v1.1a2 2 0 0 0 0 3.84V17a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2v-5.1a2 2 0 0 0 0-3.84Z"/>',
}


def ic(name, color, size=34):
    return (f'<span class="chip" style="--c:{color};width:{size}px;height:{size}px"><svg viewBox="0 0 24 24" style="width:{size * .56:.0f}px;height:{size * .56:.0f}px">'
            f'{ICONS[name]}</svg></span>')


CSS = """
@page{size:1280px 720px;margin:0}
*{box-sizing:border-box}
body{margin:0;font:400 22px/1.45 "Inter Tight",sans-serif;color:#ECEEF4;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.s{width:1280px;height:720px;position:relative;overflow:hidden;padding:58px 72px;break-after:page;background:#0A0B10;
   background-image:radial-gradient(900px 460px at 8% -12%,rgba(124,108,255,.20),transparent 70%),radial-gradient(700px 420px at 108% 112%,rgba(34,211,238,.10),transparent 70%)}
.k{display:flex;align-items:center;gap:10px;font:600 14px/1 "Inter Tight";letter-spacing:.14em;text-transform:uppercase;color:#8B93A7}
.k i{width:22px;height:2px;border-radius:2px;background:linear-gradient(90deg,#8B7BFF,#22D3EE)}
h1{font:600 70px/1.02 "Clash Display";letter-spacing:0;margin:22px 0 16px}
h2{font:600 42px/1.08 "Clash Display";letter-spacing:0;margin:14px 0 26px}
.g{color:#A99BFF}
.lead{font-size:26px;color:#B7BDCC;max-width:980px}
.row{display:flex;gap:18px}
.col{flex:1;min-width:0}
.card{position:relative;background:linear-gradient(180deg,#121520,#0F121A);border:1px solid rgba(255,255,255,.08);border-radius:20px;padding:22px 24px;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.07),0 18px 40px -26px rgba(0,0,0,.8)}
.card h3{display:flex;align-items:center;gap:12px;font:600 25px/1.15 "Clash Display";margin:0 0 10px}
.card p{margin:0;color:#A9B0C0;font-size:20px}
.chip{display:inline-grid;place-items:center;flex:none;border-radius:10px;color:var(--c);background:color-mix(in srgb,var(--c) 15%,#121520)}
.chip svg{fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.mono{font:400 19px/1.55 "Geist Mono",monospace;color:#C4B5FD}
.bound{margin-top:14px;padding:10px 12px;border-radius:12px;background:#0B0D13;border:1px solid rgba(255,255,255,.07)}
.fig{width:100%;border-radius:16px;background:#fff;display:block;border:1px solid rgba(255,255,255,.08)}
.foot{position:absolute;left:72px;right:72px;bottom:26px;display:flex;justify-content:space-between;font:500 14px "Inter Tight";color:#535B6E}
.tag{display:inline-block;padding:5px 11px;border-radius:8px;font:600 13px/1 "Inter Tight";letter-spacing:.06em;color:#fff;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.18)}
.stat{font:650 50px/1 "Inter Tight";font-variant-numeric:tabular-nums;letter-spacing:-.02em}
.stat small{font-size:22px;color:#8B93A7;font-weight:500;margin-left:4px}
.lbl{font-size:17px;color:#8B93A7;margin-top:8px}
.note{font-size:18px;color:#8B93A7}
.pill{display:inline-flex;align-items:center;gap:8px;padding:8px 14px;border-radius:99px;background:#151822;border:1px solid rgba(255,255,255,.08);font:500 17px "Inter Tight";color:#C9CED9}
.who{display:flex;gap:44px;margin-top:64px}
.who b{display:block;font:600 24px "Clash Display"}
.who span{color:#8B93A7;font-size:17px}
.big{font:650 104px/1 "Inter Tight";font-variant-numeric:tabular-nums;letter-spacing:-.03em}
"""


def slide(body, n, total):
    return f'<div class="s">{body}<div class="foot"><span>CS251 · Group 04 · 0/1 Knapsack</span><span>{n:02d} / {total:02d}</span></div></div>'


def kicker(text):
    return f'<div class="k"><i></i>{text}</div>'


def main():
    N = numbers()
    cs = N["e7"]; fo, ro = cs["full"], cs["reduced"]
    Wst, o_st, g_st, only_o, only_g = worst_case_story(N)
    big = N["e6_big"]; b6 = big[big.W == big.W.max()].set_index("algorithm")
    trap_big = N["e6"][N["e6"].case == "trap"].iloc[-1]
    logo = img(ROOT / "proposal" / "nust_logo.png")
    shots = ROOT / "report"
    B = []
    B.append(f"""<div class="row" style="align-items:center;gap:14px"><img src="{logo}" style="width:52px;height:52px;border-radius:50%;background:#fff;padding:3px">
      <div class="k" style="letter-spacing:.12em">NUST SEECS · CS251 Design and Analysis of Algorithms · Topic T7</div></div>
      <h1 style="margin-top:96px">How do you pack a<br><span class="g">flood-relief truck?</span></h1>
      <div class="lead">The 0/1 knapsack problem: exhaustive search, dynamic programming and greedy, proved, measured and put to work.</div>
      <div class="who"><div><b>Rana Hammad</b><span>475203 · coordinator</span></div><div><b>Syed M. Ahmed</b><span>465025</span></div><div><b>Faizan Anwar</b><span>455259</span></div></div>""")
    B.append(f"""{kicker("The decision")}<h2>2,000 kg of space. 2,489 kg of supplies.<br><span class="g">What goes on the truck?</span></h2>
      <div class="row">
       <div class="col card"><h3>{ic("box", "#8B7BFF")}Items</h3><p>40 bundles of 16 types: food, water, shelter, medicine, hygiene, power.</p></div>
       <div class="col card"><h3>{ic("weight", "#22D3EE")}Weight</h3><p>Kilograms from published relief-kit lists, such as the IFRC family tent at 45 kg.</p></div>
       <div class="col card"><h3>{ic("users", "#34D399")}Value</h3><p>People a bundle supports for one week, with every assumption written down.</p></div></div>
      <div class="card" style="margin-top:22px;display:flex;align-items:center;gap:18px"><span class="mono" style="font-size:22px">max Σ v<sub>i</sub>  subject to  Σ w<sub>i</sub> ≤ W,  x<sub>i</sub> ∈ {{0, 1}}</span>
      <span class="spacer" style="flex:1"></span><span class="pill">NP-hard</span></div>""")
    B.append(f"""{kicker("Three algorithms")}<h2>One problem, three trade-offs</h2>
      <div class="row">
       <div class="col card"><span class="tag" style="background:#6D4AFF">EXACT</span><h3 style="margin-top:14px">{ic("layers", "#8B7BFF", 30)}Exhaustive</h3><p>Every subset as a bitmask. Gray-code order makes each step O(1).</p>
         <div class="bound mono">Θ(n·2ⁿ)<br>Gray code: Θ(2ⁿ)</div><div class="note" style="margin-top:12px">Syed M. Ahmed</div></div>
       <div class="col card"><span class="tag" style="background:#DC2626">EXACT</span><h3 style="margin-top:14px">{ic("grid", "#F87171", 30)}Dynamic programming</h3><p>T[i][c] = max(skip, take), then backtrack to recover the items.</p>
         <div class="bound mono">Θ(nW)<br>1-D: W + nW/8 bytes</div><div class="note" style="margin-top:12px">Rana Hammad</div></div>
       <div class="col card"><span class="tag" style="background:#059669">HEURISTIC</span><h3 style="margin-top:14px">{ic("zap", "#34D399", 30)}Greedy</h3><p>Sort by value per kg and add whatever still fits.</p>
         <div class="bound mono">Θ(n log n)<br>greedy+ ≥ ½·OPT</div><div class="note" style="margin-top:12px">Faizan Anwar</div></div></div>
      <div class="row" style="margin-top:22px"><span class="pill">{ic("check", "#34D399", 22)}98 tests passing</span><span class="pill">{ic("check", "#34D399", 22)}all exact methods agree on every instance</span><span class="pill">{ic("check", "#34D399", 22)}seeds and machine recorded</span></div>""")
    B.append(f"""{kicker("Exhaustive search · Syed")}<h2>Every extra item <span class="g">doubles</span> the work</h2>
      <img class="fig" src="{img(R / 'fig_e1_exhaustive.png')}" style="height:360px;object-fit:contain">
      <div class="row" style="margin-top:20px">
       <div class="col card"><div class="stat">{human_ms(N['e1_plain'])}</div><div class="lbl">plain bitmask, n = {N['e1_nmax']}</div></div>
       <div class="col card"><div class="stat">{human_ms(N['e1_gray'])}</div><div class="lbl">Gray code, {N['e1_speedup']:.1f}× faster</div></div>
       <div class="col card"><div class="stat">~1,000,000×</div><div class="lbl">slower at n = 40 than at n = 20</div></div></div>""")
    B.append(f"""{kicker("Dynamic programming · Rana")}<h2>Linear in n, linear in W. Memory is the limit.</h2>
      <img class="fig" src="{img(R / 'fig_e3_dp.png')}" style="height:300px;object-fit:contain">
      <div class="row" style="margin-top:20px">
       <div class="col card"><div class="stat">{N['e3_slope_n']:.2f} · {N['e3_slope_W']:.2f}</div><div class="lbl">log-log slopes in n and W (1 = linear)</div></div>
       <div class="col card"><div class="stat">{N['e3_numpy_speedup']:.0f}×</div><div class="lbl">faster with one NumPy operation per row</div></div>
       <div class="col card"><div class="stat">{f1(N['e3_mem_full'])}<small>→ {f1(N['e3_mem_1d'])} MiB</small></div><div class="lbl">full table vs 1-D + bit matrix, W = {f0(N['e3_mem_W'])}</div></div></div>""")
    B.append(f"""{kicker("Greedy · Faizan")}<h2>Fast, and usually close to optimal</h2>
      <div class="row" style="align-items:stretch"><div style="flex:1.7"><img class="fig" src="{img(R / 'fig_e5_gap.png')}"></div>
      <div class="col" style="display:grid;gap:14px">
       <div class="card"><div class="stat">{human_ms(N['e2_ms'])}</div><div class="lbl">for {f0(N['e2_nmax'])} items</div></div>
       <div class="card"><div class="stat">{100 * N['e5_opt_share']:.0f}%</div><div class="lbl">of runs exactly optimal</div></div>
       <div class="card"><p>Hardest: <b style="color:#ECEEF4">strongly correlated</b>, where every ratio is almost the same.</p></div></div></div>""")
    B.append(f"""{kicker("The greedy trap")}<h2>…but it can be <span class="g">arbitrarily bad</span></h2>
      <div class="row" style="align-items:center"><div class="col"><img class="fig" src="{img(R / 'fig_e6_trap.png')}"></div>
      <div class="col"><p style="font-size:23px;color:#B7BDCC;margin:0">A weight-1 gem with value 2 blocks a crate with weight W and value W.</p>
      <div class="big" style="margin:24px 0 6px;color:#F87171">{100 * trap_big['greedy/opt']:.3f}%</div><div class="note">of optimal at W = {f0(trap_big.W)}</div>
      <div class="card" style="margin-top:24px"><h3>{ic("shield", "#34D399", 30)}Our fix: greedy+</h3><p>Keep the better of greedy and the best single item. One comparison, always ≥ ½·OPT.</p></div></div></div>""")
    B.append(f"""{kicker("A result we did not expect")}<h2>When the "slow" algorithm wins</h2>
      <div class="row" style="align-items:center"><div class="col"><p style="font-size:25px;color:#B7BDCC;margin:0">DP is <b style="color:#ECEEF4">pseudo-polynomial</b>. Its cost grows with the <i>value</i> of W, not the input size.</p>
      <p style="font-size:25px;color:#B7BDCC;margin-top:24px">With 10 items and W = {f0(big.W.max())}:</p></div>
      <div class="col" style="display:grid;gap:16px">
       <div class="card"><div class="stat" style="color:#A99BFF">{human_ms(b6.loc['exhaustive_gray'].ms)}</div><div class="lbl">exhaustive search, 1,024 subsets</div></div>
       <div class="card"><div class="stat" style="color:#F87171">{human_ms(b6.loc['dp_numpy'].ms)}</div><div class="lbl">DP, 10⁷ cells and {f1(b6.loc['dp_numpy'].peak_kib / 1024)} MiB</div></div></div></div>
      <div class="card" style="margin-top:24px"><span class="mono">exhaustive wins when 2ⁿ · {N['k_gray']:.0f} ns  &lt;  (n+1)(W+1) · {N['k_dp']:.1f} ns</span></div>""")
    B.append(f"""{kicker("Case study")}<h2>The 2,000 kg truck supports <span class="g">{f0(fo['dp_1d']['value'])} people</span></h2>
      <img class="fig" src="{img(R / 'fig_e7_truck.png')}" style="height:300px;object-fit:contain">
      <div class="row" style="margin-top:20px">
       <div class="col card"><h3>{ic("check", "#34D399", 28)}At 2,000 kg</h3><p>Greedy happens to match DP.</p></div>
       <div class="col card"><h3>{ic("alert", "#F87171", 28)}At {f0(Wst)} kg</h3><p>Greedy leaves <b style="color:#F87171">{f0(o_st.value - g_st.value)} people</b> behind.</p></div>
       <div class="col card"><h3>{ic("layers", "#8B7BFF", 28)}Reduced, n = 20</h3><p>Exhaustive = DP = {ro['dp_table']['value']}. Greedy: {ro['greedy']['value']}.</p></div></div>""")
    B.append(f"""{kicker("Live demo")}<h2>Knapsack Lab: <span class="g">try to beat DP</span></h2>
      <div class="row"><div class="col"><img class="fig" src="{img(shots / 'shot_cmp-500-static.png')}"></div><div class="col"><img class="fig" src="{img(shots / 'shot_dp-1-static.png')}"></div></div>
      <div class="row" style="margin-top:22px"><span class="pill">{ic("cursor", "#8B7BFF", 22)}load the truck by hand</span><span class="pill">{ic("grid", "#F87171", 22)}watch the table fill</span><span class="pill">{ic("alert", "#FBBF24", 22)}drag the trap</span><span class="pill">{ic("gauge", "#22D3EE", 22)}predict running time</span></div>""")
    B.append(f"""{kicker("Takeaways")}<h2>Which algorithm when?</h2>
      <div class="row">
       <div class="col card"><h3>{ic("layers", "#8B7BFF", 30)}n ≲ 25</h3><p>Exhaustive with Gray code. Exact, tiny memory, and faster than DP when W is large.</p></div>
       <div class="col card"><h3>{ic("grid", "#F87171", 30)}n·W ≲ 10⁸</h3><p>DP. Exact in Θ(nW). Use the 1-D version when memory is tight.</p></div>
       <div class="col card"><h3>{ic("zap", "#34D399", 30)}Huge n or W</h3><p>Greedy+, with the Dantzig bound to show how far from optimal it might be.</p></div></div>
      <div class="card" style="margin-top:24px;border-color:rgba(139,123,255,.35)"><h3>{ic("truck", "#A99BFF", 30)}For the relief truck, use DP</h3><p>80,000 cells, about a millisecond. Greedy can cost up to <b style="color:#ECEEF4">{f0(N['e7_worst'].lost_people)} people</b>.</p></div>""")
    B.append(f"""<h1 style="margin-top:170px">Thank you</h1><div class="lead">Questions?</div>
      <div class="row" style="margin-top:70px"><span class="pill mono" style="color:#C4B5FD">pytest</span><span class="pill mono" style="color:#C4B5FD">run_algorithm -a all -i data/relief_truck.json</span><span class="pill mono" style="color:#C4B5FD">open visualizer/index.html</span></div>
      <div class="note" style="margin-top:28px">Pisinger (2005) · Kellerer, Pferschy &amp; Pisinger (2004) · Dantzig (1957) · Sphere Handbook (2018) · IFRC/ICRC Emergency Items Catalogue</div>""")
    total = len(B)
    html = f'<!doctype html><html><head><meta charset="utf-8"><style>{font_css()}{CSS}</style></head><body>{"".join(slide(b, i + 1, total) for i, b in enumerate(B))}</body></html>'
    (OUT / "slides.html").write_text(html)
    pdf = OUT / "CS251_T7_Knapsack_Slides.pdf"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf}",
                    f"file://{OUT / 'slides.html'}"], capture_output=True, timeout=120)
    print("written", pdf)


if __name__ == "__main__":
    main()
