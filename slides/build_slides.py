"""Builds the presentation (slides/slides.html and slides/CS251_T7_Knapsack_Slides.pdf, 16:9) from the measured results.

Slides alternate between a dark and a light theme. Every chart is redrawn from the result CSVs with callouts on the
points the speaker talks about (slide_figs.py), and each slide footer names who presents it.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "report"), str(ROOT / "visualizer"), str(ROOT / "slides")]
from build_report import numbers, img, human_ms, f0, f1, worst_case_story, CHROME  # noqa: E402
from build import font_css  # noqa: E402
import slide_figs as F  # noqa: E402

OUT = ROOT / "slides"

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
    "x": '<path d="M18 6 6 18M6 6l12 12"/>',
    "chart": '<path d="M3 3v16a2 2 0 0 0 2 2h16"/><path d="m19 9-5 5-4-4-3 3"/>',
    "cursor": '<path d="M4.04 4.66a.5.5 0 0 1 .62-.62l15.5 5.5a.5.5 0 0 1-.08.96l-6.47 1.3a2 2 0 0 0-1.57 1.57l-1.3 6.47a.5.5 0 0 1-.96.08z"/>',
    "timer": '<path d="M10 2h4M12 14l3-3"/><circle cx="12" cy="14" r="8"/>',
    "repeat": '<path d="m17 2 4 4-4 4"/><path d="M3 11v-1a4 4 0 0 1 4-4h14"/><path d="m7 22-4-4 4-4"/><path d="M21 13v1a4 4 0 0 1-4 4H3"/>',
    "flask": '<path d="M10 2v7.31M14 9.3V2M8.5 2h7M14 9.3a6.5 6.5 0 1 1-4 0"/><path d="M5.52 16h12.96"/>',
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/>',
}
# accent colours per theme: purple, red, green, cyan, amber
AC = {"dark": ["#A99BFF", "#F87171", "#34D399", "#22D3EE", "#FBBF24"], "light": ["#5B3FE0", "#DC2626", "#059669", "#0891B2", "#D97706"]}


def ic(name, color, size=34):
    return (f'<span class="chip" style="--c:{color};width:{size}px;height:{size}px"><svg viewBox="0 0 24 24" style="width:{size * .56:.0f}px;height:{size * .56:.0f}px">'
            f'{ICONS[name]}</svg></span>')


CSS = """
@page{size:1280px 720px;margin:0}
*{box-sizing:border-box}
body{margin:0;font:400 22px/1.45 "Inter Tight",sans-serif;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.s{width:1280px;height:720px;position:relative;overflow:hidden;padding:52px 68px 70px;break-after:page;color:var(--ink)}
.dark{--ink:#ECEEF4;--dim:#9AA2B6;--faint:#5B6378;--line:rgba(255,255,255,.09);--acc:#A99BFF;
  background:#0A0B10;background-image:radial-gradient(900px 460px at 8% -12%,rgba(124,108,255,.20),transparent 70%),radial-gradient(700px 420px at 108% 112%,rgba(34,211,238,.10),transparent 70%)}
.light{--ink:#101322;--dim:#545B70;--faint:#9097A8;--line:#E4E6EE;--acc:#5B3FE0;
  background:#F5F5F8;background-image:radial-gradient(900px 460px at 100% -10%,rgba(124,108,255,.10),transparent 70%),radial-gradient(700px 420px at -8% 112%,rgba(34,211,238,.08),transparent 70%)}
.k{display:flex;align-items:center;gap:10px;font:600 14px/1 "Inter Tight";letter-spacing:.14em;text-transform:uppercase;color:var(--dim)}
.k i{width:22px;height:2px;border-radius:2px;background:linear-gradient(90deg,#8B7BFF,#22D3EE)}
h1{font:600 70px/1.02 "Clash Display";letter-spacing:0;margin:22px 0 16px}
h2{font:600 40px/1.08 "Clash Display";letter-spacing:0;margin:12px 0 6px}
.sub{font-size:21px;color:var(--dim);margin:0 0 22px;max-width:1080px}
.g{color:var(--acc)}
.lead{font-size:26px;color:var(--dim);max-width:980px}
.row{display:flex;gap:16px}.col{flex:1;min-width:0}
/* cards: premium dark and premium white, used on both themes */
.card{position:relative;border-radius:20px;padding:20px 22px}
.cd{background:linear-gradient(180deg,#141724,#0F121A);border:1px solid rgba(255,255,255,.09);color:#ECEEF4;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.08),0 18px 40px -24px rgba(0,0,0,.75)}
.cw{background:#fff;border:1px solid #E4E6EE;color:#101322;
  box-shadow:inset 0 1px 0 #fff,0 1px 2px rgba(16,24,40,.05),0 16px 36px -22px rgba(16,24,40,.28)}
.cd .p,.cd p{color:#A9B0C0}.cw .p,.cw p{color:#4B5265}
.card h3{display:flex;align-items:center;gap:12px;font:600 24px/1.15 "Clash Display";margin:0 0 8px}
.card p{margin:0;font-size:20px;line-height:1.42}
.chip{display:inline-grid;place-items:center;flex:none;border-radius:10px;color:var(--c);background:color-mix(in srgb,var(--c) 15%,transparent)}
.chip svg{fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.mono{font:400 19px/1.55 "Geist Mono",monospace}
.cd .mono{color:#C4B5FD}.cw .mono{color:#4C33C9}
.bound{margin-top:12px;padding:10px 12px;border-radius:12px}
.cd .bound{background:#0A0C12;border:1px solid rgba(255,255,255,.07)}.cw .bound{background:#F4F3FF;border:1px solid #E5E1FF}
.tag{display:inline-block;padding:5px 10px;border-radius:8px;font:600 13px/1 "Inter Tight";letter-spacing:.06em;color:#fff;box-shadow:inset 0 1px 0 rgba(255,255,255,.18)}
.stat{font:650 44px/1 "Inter Tight";font-variant-numeric:tabular-nums;letter-spacing:-.02em}
.stat small{font-size:20px;font-weight:500;margin-left:4px;opacity:.6}
.lbl{font-size:16.5px;margin-top:8px;opacity:.72;line-height:1.35}
.pill{display:inline-flex;align-items:center;gap:8px;padding:8px 14px;border-radius:99px;font:500 17px "Inter Tight";border:1px solid var(--line)}
.dark .pill{background:#151822;color:#C9CED9}.light .pill{background:#fff;color:#2B3142}
.chartbox{border-radius:20px;padding:14px 18px 10px}
.chart{width:100%;height:100%;display:block}
.read{display:flex;gap:10px;align-items:flex-start;font-size:16px;line-height:1.4;margin-top:10px;color:var(--dim)}
.read b{color:var(--ink);font-weight:600}
.foot{position:absolute;left:68px;right:68px;bottom:24px;display:flex;justify-content:space-between;align-items:center;font:500 14px "Inter Tight";color:var(--faint)}
.who-tag{display:inline-flex;align-items:center;gap:8px;padding:5px 12px;border-radius:99px;font:600 13px "Inter Tight";border:1px solid var(--line);color:var(--dim)}
.who-tag i{width:7px;height:7px;border-radius:50%;background:var(--acc)}
.who{display:flex;gap:16px;margin-top:52px}
.who .card{min-width:250px;padding:16px 20px}
.who b{display:block;font:600 22px "Clash Display"}
.who span{font-size:16px;opacity:.65}
.big{font:650 92px/1 "Inter Tight";font-variant-numeric:tabular-nums;letter-spacing:-.03em}
.step{display:grid;place-items:center;width:30px;height:30px;border-radius:9px;font:650 15px "Inter Tight";flex:none}
.cd .step{background:#1F2333;color:#C4B5FD}.cw .step{background:#EEEBFF;color:#4C33C9}
ul.t{margin:0;padding:0;list-style:none;display:grid;gap:10px}
ul.t li{display:flex;gap:12px;align-items:flex-start;font-size:20px;line-height:1.4}
ul.t{gap:14px}
.load{display:flex;height:46px;border-radius:12px;overflow:hidden;gap:2px}
.load span{display:block;height:100%}
.cap{display:flex;justify-content:space-between;font-size:15px;margin-top:6px;opacity:.7}
.cmp{display:grid;grid-template-columns:1.1fr 1fr 1fr 1fr;border-radius:16px;overflow:hidden;font-size:18px}
.cmp div{padding:10px 16px;border-top:1px solid rgba(255,255,255,.07)}
.cmp .h{font-weight:600;color:#8B93A7;font-size:14px;letter-spacing:.08em;text-transform:uppercase;border-top:0}
"""


def kicker(text):
    return f'<div class="k"><i></i>{text}</div>'


def read(text):
    """An annotation line under a chart telling the audience how to read it."""
    return f'<div class="read">{ic("info", "#8B93A7", 24)}<span>{text}</span></div>'


def stat(cls, value, label, color=None):
    st = f' style="color:{color}"' if color else ""
    return f'<div class="col card {cls}"><div class="stat"{st}>{value}</div><div class="lbl">{label}</div></div>'


def main():
    N = numbers()
    cs = N["e7"]; fo, ro = cs["full"], cs["reduced"]
    Wst, o_st, g_st, only_o, only_g = worst_case_story(N)
    big = N["e6_big"]; b6 = big[big.W == big.W.max()].set_index("algorithm")
    trap_big = N["e6"][N["e6"].case == "trap"].iloc[-1]
    logo = img(ROOT / "proposal" / "nust_logo.png")
    shots = ROOT / "report"
    S = []  # (theme, presenter, body)
    from knapsack.core import Instance
    full = Instance.from_json(ROOT / "data" / "relief_truck.json")
    def bar(sol, label, col):
        segs = "".join(f'<span title="{full.labels[i]}" style="width:{100 * full.weights[i] / Wst:.2f}%;background:{"#34D399" if "water treatment" in full.labels[i].lower() else col};opacity:{1 if "water treatment" in full.labels[i].lower() else .55 + .45 * (k % 2)}"></span>'
                       for k, i in enumerate(sorted(sol.items, key=lambda i: -full.weights[i])))
        return f'<div style="display:flex;align-items:center;gap:14px;margin-top:10px"><b style="width:92px;font-size:16px;color:#C9CED9">{label}</b><div class="load" style="flex:1;background:#1A1E2B">{segs}</div></div>'
    LOADS = (f'<div class="card cd" style="margin-top:16px;padding:14px 20px">{bar(o_st, "Optimal", "#A99BFF")}{bar(g_st, "Greedy", "#F87171")}'
             f'<div class="cap" style="margin-left:106px"><span>each block is one bundle, width = its weight</span><span style="color:#34D399;opacity:1">green = water treatment kit</span><span>{f0(Wst)} kg</span></div></div>')

    # 1 Title (dark) · Faizan
    S.append(("dark", "Faizan", f"""<div class="row" style="align-items:center;gap:14px"><img src="{logo}" style="width:52px;height:52px;border-radius:50%;background:#fff;padding:3px">
      <div class="k" style="letter-spacing:.12em">NUST SEECS · CS251 Design and Analysis of Algorithms · Topic T7</div></div>
      <h1 style="margin-top:84px">How do you pack a<br><span class="g">flood-relief truck?</span></h1>
      <div class="lead">The 0/1 knapsack problem, solved three ways: exhaustive search, dynamic programming and greedy. Proved, measured and applied to a real decision.</div>
      <div class="who"><div class="card cd"><b>Rana Hammad</b><span>475203 · coordinator</span></div><div class="card cd"><b>Syed M. Ahmed</b><span>465025</span></div><div class="card cw"><b>Faizan Anwar</b><span>455259</span></div></div>"""))

    # 2 Problem (light) · Faizan
    S.append(("light", "Faizan", f"""{kicker("The problem")}<h2>2,000 kg of space, 2,489 kg of supplies</h2>
      <p class="sub">Each bundle goes on the truck whole or stays behind. We want the load that helps the most people.</p>
      <div class="row">
       <div class="col card cw"><h3>{ic("box", "#5B3FE0")}Items</h3><p>40 relief bundles of 16 types: food, water, shelter, medicine, hygiene and power.</p></div>
       <div class="col card cw"><h3>{ic("weight", "#0891B2")}Weight w<sub>i</sub></h3><p>Real kilograms from published relief-kit lists, such as the 45 kg IFRC family tent.</p></div>
       <div class="col card cw"><h3>{ic("users", "#059669")}Value v<sub>i</sub></h3><p>People one bundle supports for a week, with every assumption written down.</p></div></div>
      <div class="card cd" style="margin-top:18px;display:flex;align-items:center;gap:22px">
       <span class="mono" style="font-size:23px">maximise Σ v<sub>i</sub>x<sub>i</sub>   subject to   Σ w<sub>i</sub>x<sub>i</sub> ≤ W,   x<sub>i</sub> ∈ {{0, 1}}</span>
       <span style="flex:1"></span><span class="tag" style="background:#DC2626">NP-HARD</span></div>
      <div class="card cw" style="margin-top:18px;padding:18px 22px"><div style="display:flex;justify-content:space-between;font-size:17px;margin-bottom:8px"><b>What the warehouse holds</b><span style="color:#DC2626;font-weight:600">489 kg must stay behind</span></div>
       <div class="load" style="height:30px"><span style="width:80.35%;background:linear-gradient(90deg,#5B3FE0,#0891B2)"></span><span style="width:19.65%;background:repeating-linear-gradient(135deg,#FCA5A5 0 8px,#FEE2E2 8px 16px)"></span></div>
       <div class="cap"><span>0 kg</span><span>truck limit 2,000 kg</span><span>2,489 kg</span></div></div>
      {read("<b>Why it is hard:</b> n bundles give 2ⁿ possible loads. 40 bundles already give about a trillion.")}"""))

    # 3 Three algorithms (dark) · Faizan
    S.append(("dark", "Faizan", f"""{kicker("Our approach")}<h2>One problem, three trade-offs</h2>
      <p class="sub">Two exact methods that differ in what they pay for, and one fast method that may miss the optimum.</p>
      <div class="row">
       <div class="col card cd"><span class="tag" style="background:#6D4AFF">EXACT</span><h3 style="margin-top:12px">{ic("layers", "#A99BFF", 30)}Exhaustive search</h3><p>Try every subset as a bitmask and keep the best that fits.</p>
         <div class="bound mono">Θ(n·2ⁿ) time<br>Gray code: Θ(2ⁿ)</div><p style="margin-top:10px;font-size:16px">Presented by Syed</p></div>
       <div class="col card cd"><span class="tag" style="background:#DC2626">EXACT</span><h3 style="margin-top:12px">{ic("grid", "#F87171", 30)}Dynamic programming</h3><p>Best value for every prefix and capacity: skip the item or take it.</p>
         <div class="bound mono">Θ(nW) time<br>1-D: W + nW/8 bytes</div><p style="margin-top:10px;font-size:16px">Presented by Rana</p></div>
       <div class="col card cw"><span class="tag" style="background:#059669">HEURISTIC</span><h3 style="margin-top:12px">{ic("zap", "#059669", 30)}Greedy</h3><p>Sort by people per kg and add whatever still fits.</p>
         <div class="bound mono">Θ(n log n) time<br>greedy+ ≥ ½ · OPT</div><p style="margin-top:10px;font-size:16px">Presented by Faizan</p></div></div>
      <div class="card cd" style="margin-top:16px;padding:6px 6px"><div class="cmp">
       <div class="h"></div><div class="h">Exhaustive</div><div class="h">DP</div><div class="h">Greedy</div>
       <div>Always optimal</div><div style="color:#34D399">yes</div><div style="color:#34D399">yes</div><div style="color:#F87171">no</div>
       <div>Grows with</div><div>2ⁿ</div><div>n × W</div><div>n log n</div></div></div>
"""))

    # 4 How we tested (light) · Faizan
    S.append(("light", "Faizan", f"""{kicker("Method")}<h2>How we know the results are right</h2>
      <p class="sub">Every number in this talk comes from code we tested first, then timed the same way every time.</p>
      <div class="row">
       <div class="col card cw"><h3>{ic("shield", "#059669", 30)}Correctness</h3><ul class="t">
         <li><span class="step">1</span>98 tests, including edge cases: n = 0, W = 0, nothing fits, everything fits, ratio ties</li>
         <li><span class="step">2</span>For every n ≤ 20, exhaustive and DP must return the same optimum</li>
         <li><span class="step">3</span>Every answer is re-checked for weight and value</li></ul></div>
       <div class="col card cd"><h3>{ic("timer", "#22D3EE", 30)}Measurement</h3><ul class="t">
         <li><span class="step">1</span>10 random instances per setting, each timed 5 times, median reported</li>
         <li><span class="step">2</span>One warm-up run, generation and file I/O excluded</li>
         <li><span class="step">3</span>Peak memory with tracemalloc, seeds and machine recorded</li></ul></div></div>
      <div class="row" style="margin-top:16px">
       <span class="pill">{ic("flask", "#5B3FE0", 22)}5 Pisinger instance families</span><span class="pill">{ic("alert", "#D97706", 22)}2 adverse cases built to break greedy</span>
       <span class="pill">{ic("check", "#059669", 22)}exact methods agreed on every instance</span></div>"""))

    # 5 Exhaustive (dark) · Syed
    S.append(("dark", "Syed", f"""{kicker("Exhaustive search")}<h2>Every extra item <span class="g">doubles</span> the work</h2>
      <div class="row" style="align-items:stretch">
       <div class="card cd chartbox" style="flex:1.75;height:420px">{F.exhaustive("dark")}</div>
       <div class="col" style="display:grid;gap:14px">
        {stat("cd", human_ms(N['e1_plain']), f"plain bitmask at n = {N['e1_nmax']}")}
        {stat("cw", f"{N['e1_speedup']:.1f}×", "faster with Gray code, which flips one item per step", "#5B3FE0")}
        {stat("cd", "~10⁶×", "slower at n = 40 than at n = 20", "#F87171")}</div></div>
      {read("<b>How to read it:</b> the y-axis is logarithmic, so a straight line means exponential growth. Each step right roughly doubles the time.")}"""))

    # 6 DP (light) · Rana
    S.append(("light", "Rana", f"""{kicker("Dynamic programming")}<h2>Linear in n and W. <span class="g">Memory</span> is the limit.</h2>
      <p class="sub">T[i][c] = max(T[i−1][c], T[i−1][c−w<sub>i</sub>] + v<sub>i</sub>). One table cell per item and capacity.</p>
      <div class="card cw chartbox" style="height:300px">{F.dp("light")}</div>
      <div class="row" style="margin-top:14px">
       {stat("cw", f"{N['e3_slope_n']:.2f} · {N['e3_slope_W']:.2f}", "log-log slopes in n and W. A slope of 1 means linear.")}
       {stat("cd", f"{N['e3_numpy_speedup']:.0f}×", "faster by updating a whole row with one NumPy operation", "#A99BFF")}
       {stat("cw", f"{f1(N['e3_mem_full'] / N['e3_mem_1d'])}×", "less memory with one row plus a bit matrix to recover the items", "#0891B2")}</div>"""))

    # 7 Greedy (dark) · Faizan
    S.append(("dark", "Faizan", f"""{kicker("Greedy")}<h2>Fast, and usually close to optimal</h2>
      <div class="row" style="align-items:stretch">
       <div class="card cd chartbox" style="flex:1.7;height:430px">{F.gap("dark")}</div>
       <div class="col" style="display:grid;gap:14px">
        {stat("cw", human_ms(N['e2_ms']), f"to sort and pack {f0(N['e2_nmax'])} items", "#059669")}
        {stat("cd", f"{100 * N['e5_opt_share']:.0f}%", "of test runs were exactly optimal")}
        <div class="card cd"><p style="font-size:18px"><b style="color:#34D399">At n = 1,000</b> every gap is at most 0.21%.</p><p style="font-size:18px;margin-top:8px"><b style="color:#ECEEF4">Strongly correlated is hard</b> because value ≈ weight + constant, so every ratio looks alike.</p></div></div></div>
      {read("<b>Gap</b> = (optimal − greedy) / optimal. Light bar: worst of 10 runs. Solid bar: median. Smaller is better.")}"""))

    # 8 Trap (light) · Faizan
    S.append(("light", "Faizan", f"""{kicker("The greedy trap")}<h2>…but greedy can be <span class="g">arbitrarily bad</span></h2>
      <div class="row" style="align-items:stretch">
       <div class="card cw chartbox" style="flex:1.45;height:440px">{F.trap("light")}</div>
       <div class="col" style="display:grid;gap:14px;align-content:start">
        <div class="card cw"><h3>{ic("alert", "#DC2626", 30)}The trap</h3><p>A tiny gem (weight 1, value 2) has the best ratio, so greedy takes it first. Now the crate (weight W, value W) no longer fits.</p></div>
        <div class="card cd"><div class="big" style="color:#F87171;font-size:64px">{100 * trap_big['greedy/opt']:.3f}%</div><div class="lbl">of the optimum at W = {f0(trap_big.W)}</div></div>
        <div class="card cw"><h3>{ic("shield", "#059669", 30)}Our fix: greedy+</h3><p>Return the better of greedy and the single best item. One extra comparison, guaranteed ≥ ½ · OPT.</p></div></div></div>"""))

    # 9 Surprise (dark) · Syed
    S.append(("dark", "Syed", f"""{kicker("A result we did not expect")}<h2>When the "slow" algorithm <span class="g">wins</span></h2>
      <p class="sub">With only 10 items but a huge capacity, brute force beats DP. DP pays for every unit of W, exhaustive search does not.</p>
      <div class="row" style="align-items:stretch">
       <div class="card cd chartbox" style="flex:1.5;height:380px">{F.surprise("dark")}</div>
       <div class="col" style="display:grid;gap:14px">
        {stat("cw", human_ms(b6.loc['exhaustive_gray'].ms), "exhaustive search: 1,024 subsets", "#5B3FE0")}
        {stat("cd", human_ms(b6.loc['dp_numpy'].ms), f"DP: 10⁷ cells and {f0(b6.loc['dp_numpy'].peak_kib / 1024)} MiB, W = {f0(big.W.max())}", "#F87171")}
        <div class="card cd"><p class="mono" style="font-size:16px">exhaustive wins when<br>2ⁿ · {N['k_gray']:.0f} ns &lt; (n+1)(W+1) · {N['k_dp']:.1f} ns</p></div></div></div>"""))

    # 10 Case study (light) · Rana
    S.append(("light", "Rana", f"""{kicker("Case study")}<h2>Our 2,000 kg truck supports <span class="g">{f0(fo['dp_1d']['value'])} people</span></h2>
      <p class="sub">We solved the truck at every capacity from 100 to 2,500 kg to see where greedy's shortcut costs lives.</p>
      <div class="card cw chartbox" style="height:310px">{F.truck("light")}</div>
      <div class="row" style="margin-top:14px">
       {stat("cw", "0", "people lost at 2,000 kg. Greedy matches DP here by luck.", "#059669")}
       {stat("cd", f0(N['e7_worst'].lost_people), f"people lost at {f0(Wst)} kg, the worst capacity", "#F87171")}
       {stat("cw", f"{100 * N['e7_share_subopt']:.0f}%", "of capacities where greedy is not optimal", "#D97706")}</div>"""))

    # 11 Why greedy lost (dark) · Rana
    S.append(("dark", "Rana", f"""{kicker("Case study · 500 kg")}<h2>Why greedy left {f0(o_st.value - g_st.value)} people behind</h2>
      <p class="sub" style="margin-bottom:16px">Same truck, same bundles. One early choice decides everything that follows.</p>
      <div class="row" style="align-items:stretch">
       <div class="col card cw"><span class="tag" style="background:#5B3FE0">OPTIMAL · DP</span>
         <div class="stat" style="margin-top:10px;color:#5B3FE0">{f0(o_st.value)} <small>people</small></div><div class="lbl">{f0(o_st.weight)} kg used</div>
         <p style="margin-top:10px;font-size:18px">Takes the <b style="color:#101322">{only_o.lower()}</b> (310 kg, 400 people). It is heavy, but nothing else serves as many people per load.</p></div>
       <div class="col card cd"><span class="tag" style="background:#DC2626">GREEDY</span>
         <div class="stat" style="margin-top:10px;color:#F87171">{f0(g_st.value)} <small>people</small></div><div class="lbl">{f0(g_st.weight)} kg used</div>
         <p style="margin-top:10px;font-size:18px">Fills up first with higher-ratio small bundles: tarpaulins, medicines, blankets, food cartons and a generator. The water kit no longer fits.</p></div></div>
      {LOADS}
      {read("<b>The lesson:</b> a high ratio is not the same as a high total. DP checks the combinations greedy never looks at, for about a millisecond.")}"""))

    # 12 Demo (light) · Syed
    S.append(("light", "Syed", f"""{kicker("Live demo")}<h2>Knapsack Lab: <span class="g">try to beat DP</span></h2>
      <p class="sub">An offline web app built on our own code and measured results.</p>
      <div class="row"><div class="col card cw" style="padding:10px"><img src="{img(shots / 'shot_cmp-500-static.png')}" style="width:100%;border-radius:12px;display:block"></div>
        <div class="col card cw" style="padding:10px"><img src="{img(shots / 'shot_dp-1-static.png')}" style="width:100%;border-radius:12px;display:block"></div></div>
      <div class="row" style="margin-top:16px;flex-wrap:wrap">
       <span class="pill"><span class="step" style="background:#EEEBFF;color:#4C33C9">1</span>Compare at 500 kg</span>
       <span class="pill"><span class="step" style="background:#EEEBFF;color:#4C33C9">2</span>Load the truck by hand</span>
       <span class="pill"><span class="step" style="background:#EEEBFF;color:#4C33C9">3</span>Watch the DP table fill</span>
       <span class="pill"><span class="step" style="background:#EEEBFF;color:#4C33C9">4</span>Drag the greedy trap</span></div>"""))

    # 13 Which algorithm when (dark) · Rana
    S.append(("dark", "Rana", f"""{kicker("Takeaways")}<h2>Which algorithm, when?</h2>
      <p class="sub">Pick by input size and capacity, not by habit.</p>
      <div class="row">
       <div class="col card cd"><h3>{ic("layers", "#A99BFF", 30)}n ≲ 25</h3><p><b style="color:#ECEEF4">Exhaustive</b> with Gray code. Exact, almost no memory, and faster than DP when W is large.</p></div>
       <div class="col card cd"><h3>{ic("grid", "#F87171", 30)}n · W ≲ 10⁸</h3><p><b style="color:#ECEEF4">DP</b>. Exact in Θ(nW). Switch to the 1-D version when memory is tight.</p></div>
       <div class="col card cd"><h3>{ic("zap", "#34D399", 30)}Huge n or W</h3><p><b style="color:#ECEEF4">Greedy+</b>, with the Dantzig bound to show how far from optimal it could be.</p></div></div>
      <div class="card cw" style="margin-top:18px"><h3>{ic("truck", "#5B3FE0", 30)}For the relief truck: use DP</h3><p>40 × 2,000 = 80,000 cells, about a millisecond. Greedy can cost up to <b style="color:#101322">{f0(N['e7_worst'].lost_people)} people</b> for no real time saving.</p></div>"""))

    # 14 Thanks (light) · All
    S.append(("light", "All", f"""<h1 style="margin-top:150px">Thank you</h1><div class="lead">Questions?</div>
      <div class="row" style="margin-top:56px;flex-wrap:wrap"><span class="pill mono" style="font-size:16px">pytest</span><span class="pill mono" style="font-size:16px">run_algorithm -a all -i data/relief_truck.json</span>
       <span class="pill mono" style="font-size:16px">github.com/m-faizananwar/CS251-Knapsack</span></div>
      <p style="margin-top:28px;font-size:16px;color:var(--dim)">Pisinger (2005) · Kellerer, Pferschy &amp; Pisinger (2004) · Dantzig (1957) · Sphere Handbook (2018) · IFRC/ICRC Emergency Items Catalogue</p>"""))

    total = len(S)
    names = {"Faizan": "Faizan Anwar", "Rana": "Rana Hammad", "Syed": "Syed M. Ahmed", "All": "All members"}
    pages = "".join(
        f'<div class="s {th}">{body}<div class="foot"><span>CS251 · Group 04 · 0/1 Knapsack</span>'
        f'<span class="who-tag"><i></i>{names[who]}</span><span>{i + 1:02d} / {total:02d}</span></div></div>'
        for i, (th, who, body) in enumerate(S))
    html = f'<!doctype html><html><head><meta charset="utf-8"><title>Packing a flood-relief truck</title><style>{font_css()}{CSS}</style></head><body>{pages}</body></html>'
    (OUT / "slides.html").write_text(html)
    pdf = OUT / "CS251_T7_Knapsack_Slides.pdf"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf}",
                    f"file://{OUT / 'slides.html'}"], capture_output=True, timeout=180)
    print("written", pdf, total, "slides")


if __name__ == "__main__":
    main()
