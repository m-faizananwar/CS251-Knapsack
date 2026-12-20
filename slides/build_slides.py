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
.split{display:grid;grid-template-columns:1.55fr 1fr;gap:18px;height:470px;margin-top:20px}
.split .chartbox{display:flex;align-items:center;padding:20px 22px}
.take{display:flex;flex-direction:column;justify-content:center;padding:30px 30px}
.tall{margin-top:34px}
.tall .card{padding:34px 32px 30px}
.tall h3{flex-direction:column;align-items:flex-start;gap:18px;font-size:31px;margin-bottom:14px}
.tall p{font-size:22.5px}
.tall ul.t li{font-size:21px}
.take .big{font-size:84px;margin-bottom:14px}
.take p{font-size:23px;line-height:1.4}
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
    kit = lambda i: "water treatment" in full.labels[i].lower()

    def bar(sol, label, col):
        segs = "".join(f'<span style="width:{100 * full.weights[i] / Wst:.2f}%;background:{"#34D399" if kit(i) else col};opacity:{1 if kit(i) else .5 + .5 * (k % 2)}"></span>'
                       for k, i in enumerate(sorted(sol.items, key=lambda i: -full.weights[i])))
        return f'<div style="display:flex;align-items:center;gap:16px;margin-top:12px"><b style="width:110px;font-size:19px">{label}</b><div class="load" style="flex:1;background:#1A1E2B">{segs}</div></div>'

    def split(chart, card, theme):
        box = "cd" if theme == "dark" else "cw"
        return f'<div class="split"><div class="card {box} chartbox">{chart}</div>{card}</div>'

    def take(cls, big, color, text, extra=""):
        return f'<div class="card {cls} take"><div class="big" style="color:{color}">{big}</div><p>{text}</p>{extra}</div>'

    # 1 Title (dark) · Faizan
    S.append(("dark", "Faizan", f"""<div class="row" style="align-items:center;gap:14px"><img src="{logo}" style="width:52px;height:52px;border-radius:50%;background:#fff;padding:3px">
      <div class="k" style="letter-spacing:.12em">NUST SEECS · CS251 Design and Analysis of Algorithms</div></div>
      <h1 style="margin-top:96px">How do you pack a<br><span class="g">flood-relief truck?</span></h1>
      <div class="lead">Three ways to solve the 0/1 knapsack problem, and what each one costs.</div>
      <div class="who"><div class="card cd"><b>Rana Hammad</b><span>475203</span></div><div class="card cd"><b>Syed M. Ahmed</b><span>465025</span></div><div class="card cw"><b>Faizan Anwar</b><span>455259</span></div></div>"""))

    # 2 Problem (light) · Faizan
    S.append(("light", "Faizan", f"""{kicker("The problem")}<h2>The truck can't take <span class="g">everything</span></h2>
      <p class="sub">Each relief bundle goes on whole or stays behind. Which bundles help the most people?</p>
      <div class="card cw" style="padding:28px 32px;margin-top:26px"><div style="display:flex;justify-content:space-between;font-size:21px;margin-bottom:14px"><b>Supplies in the warehouse</b><span style="color:#DC2626;font-weight:600">some must stay behind</span></div>
       <div class="load" style="height:44px"><span style="width:80.35%;background:linear-gradient(90deg,#5B3FE0,#0891B2)"></span><span style="width:19.65%;background:repeating-linear-gradient(135deg,#FCA5A5 0 10px,#FEE2E2 10px 20px)"></span></div>
       <div class="cap" style="font-size:17px"><span></span><span style="margin-left:42%">truck limit: 2,000 kg</span><span></span></div></div>
      <div class="row tall" style="margin-top:22px">
       <div class="col card cw"><h3>{ic("box", "#5B3FE0", 48)}Items</h3><p>Food, water, shelter, medicine, hygiene and power bundles.</p></div>
       <div class="col card cw"><h3>{ic("weight", "#0891B2", 48)}Weight</h3><p>Real kilograms from published relief-kit lists.</p></div>
       <div class="col card cd"><h3>{ic("users", "#34D399", 48)}Value</h3><p>How many people a bundle supports for a week.</p></div></div>"""))

    # 3 Three algorithms (dark) · Faizan
    def algo(cls, tag, tc, icon, col, name, idea, good, bad, who):
        tick = "#34D399" if cls == "cd" else "#059669"; cross = "#F87171" if cls == "cd" else "#DC2626"
        return (f'<div class="col card {cls}"><span class="tag" style="background:{tc}">{tag}</span><h3 style="margin-top:18px">{ic(icon, col, 48)}{name}</h3>'
                f'<p>{idea}</p><ul class="t" style="margin-top:16px"><li>{ic("check", tick, 26)}{good}</li><li>{ic("x", cross, 26)}{bad}</li></ul>'
                f'<p style="margin-top:16px;font-size:16px;opacity:.7">{who}</p></div>')
    S.append(("dark", "Faizan", f"""{kicker("Our approach")}<h2>Three ways to solve it</h2>
      <p class="sub">Two always find the best load. One is much faster but can get it wrong.</p>
      <div class="row tall" style="align-items:stretch">
       {algo("cd", "EXACT", "#6D4AFF", "layers", "#A99BFF", "Exhaustive", "Try every possible load and keep the best.", "Always the best answer", "Too slow beyond ~25 items", "Syed")}
       {algo("cd", "EXACT", "#DC2626", "grid", "#F87171", "Dynamic programming", "Build up the best answer for every smaller truck.", "Always the best answer", "Needs a lot of memory", "Rana")}
       {algo("cw", "FAST", "#059669", "zap", "#059669", "Greedy", "Take the most people-per-kg bundles first.", "Fast at any size", "Can miss the best load", "Faizan")}</div>"""))

    # 4 Method (light) · Faizan
    S.append(("light", "Faizan", f"""{kicker("Method")}<h2>How we made sure it's right</h2>
      <p class="sub">We tested the code before we timed it, and timed everything the same way.</p>
      <div class="row tall" style="align-items:stretch;margin-top:50px">
       <div class="col card cw" style="min-height:330px"><h3>{ic("shield", "#059669", 56)}Tested</h3><p>98 automatic tests. The two exact methods must always agree on the best answer.</p></div>
       <div class="col card cd"><h3>{ic("repeat", "#22D3EE", 56)}Repeated</h3><p>Every timing is run many times on random inputs, and we report the typical result.</p></div>
       <div class="col card cw"><h3>{ic("alert", "#D97706", 56)}Stress-tested</h3><p>We built special cases designed to make greedy fail.</p></div></div>"""))

    # 5 Exhaustive (dark) · Syed
    S.append(("dark", "Syed", f"""{kicker("Exhaustive search")}<h2>Every extra item <span class="g">doubles</span> the time</h2>
      {split(F.exhaustive("dark"), take("cw", "2×", "#5B3FE0", "slower for every item you add. Fine for 20 items, hopeless for 40.", '<p style="margin-top:14px;font-size:17px;opacity:.75">Gray-code order makes it 6.5× faster, but it still doubles.</p>'), "dark")}"""))

    # 6 DP (light) · Rana
    S.append(("light", "Rana", f"""{kicker("Dynamic programming")}<h2>Fast and exact, until <span class="g">memory</span> runs out</h2>
      {split(F.dp("light"), take("cd", f"{N['e3_numpy_speedup']:.0f}×", "#A99BFF", "faster when NumPy fills a whole row of the table at once.", '<p style="margin-top:14px;font-size:17px;opacity:.75">Keeping only one row cuts memory about 20×.</p>'), "light")}"""))

    # 7 Greedy (dark) · Faizan
    S.append(("dark", "Faizan", f"""{kicker("Greedy")}<h2>Usually within <span class="g">a few percent</span></h2>
      {split(F.gap("dark"), take("cw", "55 ms", "#059669", "to pack 100,000 items. Often it finds the best load outright.", '<p style="margin-top:14px;font-size:17px;opacity:.75">It struggles when every bundle has a similar value per kg.</p>'), "dark")}"""))

    # 8 Trap (light) · Faizan
    S.append(("light", "Faizan", f"""{kicker("The greedy trap")}<h2>…but greedy can fail <span class="g">badly</span></h2>
      {split(F.trap("light"), take("cd", "greedy+", "#34D399", "Also try the single best item and keep whichever is better. Always at least half the best answer.", '<p style="margin-top:14px;font-size:17px;opacity:.75">The trap: a tiny gem with a great ratio fills the space a huge crate needed.</p>'), "light")}"""))

    # 9 Surprise (dark) · Syed
    S.append(("dark", "Syed", f"""{kicker("A result we didn't expect")}<h2>Sometimes the "slow" method <span class="g">wins</span></h2>
      {split(F.surprise("dark"), take("cw", "55×", "#DC2626", "DP is slower than brute force with 10 items and a huge capacity.", '<p style="margin-top:14px;font-size:17px;opacity:.75">DP pays for every kilogram of capacity. Exhaustive search only pays for items.</p>'), "dark")}"""))

    # 10 Case study (light) · Rana
    S.append(("light", "Rana", f"""{kicker("Case study")}<h2>On our truck, greedy <span class="g">costs lives</span></h2>
      {split(F.truck("light"), take("cd", f0(N['e7_worst'].lost_people), "#F87171", f"people left behind at {f0(Wst)} kg, compared with the best load.", '<p style="margin-top:14px;font-size:17px;opacity:.75">At our real 2,000 kg limit greedy happens to match the best load: 1,914 people.</p>'), "light")}"""))

    # 11 Why greedy lost (dark) · Rana
    S.append(("dark", "Rana", f"""{kicker("Case study · 500 kg")}<h2>One early choice made the difference</h2>
      <p class="sub">Each block is one bundle. Its width is its weight.</p>
      <div class="card cd" style="padding:26px 30px;margin-top:10px">{bar(o_st, "Best load", "#A99BFF")}{bar(g_st, "Greedy", "#F87171")}
       <div class="cap" style="margin-left:126px;font-size:16px"><span style="color:#34D399;opacity:1;font-weight:600">green = water treatment kit</span></div></div>
      <div class="row" style="margin-top:22px;align-items:stretch">
       <div class="col card cw" style="padding:28px 30px"><h3>{ic("check", "#059669", 34)}Best load</h3><p>Takes the heavy water treatment kit, which serves 400 people on its own.</p></div>
       <div class="col card cd" style="padding:28px 30px"><h3>{ic("x", "#F87171", 34)}Greedy</h3><p>Grabs small high-ratio bundles first, so the kit no longer fits.</p></div></div>"""))

    # 12 Demo (light) · Syed
    S.append(("light", "Syed", f"""{kicker("Live demo")}<h2>Try to beat <span class="g">the algorithm</span></h2>
      <p class="sub">An interactive app built on our code. Load the truck yourself and watch DP solve it.</p>
      <div class="row"><div class="col card cw" style="padding:10px"><img src="{img(shots / 'shot_cmp-500-static.png')}" style="width:100%;border-radius:12px;display:block"></div>
        <div class="col card cw" style="padding:10px"><img src="{img(shots / 'shot_dp-1-static.png')}" style="width:100%;border-radius:12px;display:block"></div></div>"""))

    # 13 Takeaways (dark) · Rana
    S.append(("dark", "Rana", f"""{kicker("Takeaways")}<h2>Which one should you use?</h2>
      <p class="sub">It depends on how many items and how big the truck is.</p>
      <div class="row tall" style="align-items:stretch">
       <div class="col card cd"><h3>{ic("layers", "#A99BFF", 48)}Few items</h3><p>Exhaustive search. Simple, exact and tiny on memory.</p></div>
       <div class="col card cd"><h3>{ic("grid", "#F87171", 48)}Normal size</h3><p>Dynamic programming. Exact and fast enough.</p></div>
       <div class="col card cd"><h3>{ic("zap", "#34D399", 48)}Huge inputs</h3><p>Greedy+, when an exact answer is too expensive.</p></div></div>
      <div class="card cw" style="margin-top:22px;display:flex;align-items:center;gap:18px;padding:26px 30px">{ic("truck", "#5B3FE0", 48)}<p style="font-size:24px"><b style="color:#101322">For the relief truck, use DP.</b> It takes about a millisecond, and greedy can leave people behind.</p></div>"""))

    # 14 Thanks (light) · All
    S.append(("light", "All", f"""<h1 style="margin-top:170px">Thank you</h1><div class="lead">Questions?</div>
      <div class="row" style="margin-top:56px"><span class="pill">{ic("chart", "#5B3FE0", 22)}github.com/m-faizananwar/CS251-Knapsack</span></div>"""))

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
