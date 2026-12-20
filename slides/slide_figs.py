"""Annotated charts for the slides, drawn from the result CSVs as inline SVG in a light or dark theme."""
import io
import logging
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
R = Path(__file__).resolve().parents[1] / "results"

THEME = {
    "dark": dict(ink="#E6E8F0", dim="#9AA2B6", grid="#262B3A", a="#A99BFF", b="#F87171", c="#34D399", d="#22D3EE", e="#FBBF24",
                 box="#171A25", boxline="#3A3F52"),
    "light": dict(ink="#141826", dim="#5A6176", grid="#E7E9F0", a="#5B3FE0", b="#DC2626", c="#059669", d="#0891B2", e="#D97706",
                  box="#FFFFFF", boxline="#D9DCE6"),
}


def _setup(theme, w, h):
    t = THEME[theme]
    plt.rcParams.update({
        "svg.fonttype": "none", "font.family": ["Inter Tight", "DejaVu Sans"], "font.size": 13,
        "axes.edgecolor": t["grid"], "axes.labelcolor": t["dim"], "xtick.color": t["dim"], "ytick.color": t["dim"],
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": t["grid"], "grid.linewidth": 0.8,
        "axes.facecolor": "none", "figure.facecolor": "none", "legend.frameon": False, "legend.labelcolor": t["ink"],
        "axes.titlesize": 14, "axes.titlecolor": t["ink"], "axes.titleweight": 600, "axes.titlelocation": "left",
    })
    fig, ax = plt.subplots(figsize=(w, h))
    return fig, ax, t


def note(ax, t, text, xy, xytext, color=None, ha="left"):
    """A labelled callout with an arrow, the annotation style used on every chart."""
    col = color or t["a"]
    ax.annotate(text, xy=xy, xytext=xytext, textcoords="data", ha=ha, va="center", fontsize=12.5, color=t["ink"], fontweight=500,
                bbox=dict(boxstyle="round,pad=0.45,rounding_size=0.6", fc=t["box"], ec=col, lw=1.2),
                arrowprops=dict(arrowstyle="-|>", color=col, lw=1.4, shrinkA=2, shrinkB=4, connectionstyle="arc3,rad=0.15"), zorder=10)


def dot(ax, x, y, color, s=70):
    ax.scatter([x], [y], s=s, color=color, zorder=9, edgecolor="white", linewidth=1.5)


def svg(fig):
    buf = io.StringIO(); fig.savefig(buf, format="svg", bbox_inches="tight", pad_inches=0.05, transparent=True); plt.close(fig)
    s = buf.getvalue()
    s = s[s.find("<svg"):]
    s = re.sub(r'<svg([^>]*?) width="[^"]*" height="[^"]*"', r'<svg\1', s, count=1)
    return s.replace("<svg", '<svg class="chart" preserveAspectRatio="xMidYMid meet"', 1)


def exhaustive(theme, w=7.6, h=3.6):
    fig, ax, t = _setup(theme, w, h)
    g = pd.read_csv(R / "e1_exhaustive.csv").groupby(["algorithm", "n"]).ms.median().unstack(0)
    ax.plot(g.index, g.exhaustive, "-o", ms=4, color=t["b"], lw=2.2, label="plain bitmask  Θ(n·2ⁿ)")
    ax.plot(g.index, g.exhaustive_gray, "-o", ms=4, color=t["a"], lw=2.2, label="Gray code  Θ(2ⁿ)")
    ax.set_yscale("log"); ax.set_xlabel("items n"); ax.set_ylabel("median time (ms, log)")
    n = int(g.index.max()); p, q = g.exhaustive[n], g.exhaustive_gray[n]
    dot(ax, n, p, t["b"]); dot(ax, n, q, t["a"])
    note(ax, t, f"n = {n}: {p:,.0f} ms", (n, p), (n - 7.2, p * 1.4), t["b"])
    note(ax, t, f"Gray code: {q:,.0f} ms ({p / q:.1f}× faster)", (n, q), (n - 6.8, q / 25), t["a"])
    m = 9; note(ax, t, "+1 item ≈ 2× the time", (m, g.exhaustive_gray[m]), (m + 1.2, g.exhaustive_gray[m] / 12), t["d"])
    ax.legend(loc="upper left", fontsize=12)
    return svg(fig)


def dp(theme, w=11.2, h=3.4):
    t = THEME[theme]; _setup(theme, 1, 1); plt.close("all")
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(w, h))
    e3 = pd.read_csv(R / "e3_dp.csv")
    sn = e3[(e3.vary == "n")].groupby(["algorithm", "n"]).ms.median().unstack(0)
    for col, c, lab in [("dp_table", t["b"], "pure-Python table"), ("dp_numpy", t["a"], "NumPy row update"), ("dp_1d", t["d"], "1-D + bit matrix")]:
        s = sn[col].dropna(); a1.plot(s.index, s.values, "-o", ms=4, lw=2.2, color=c, label=lab)
    a1.set_xscale("log"); a1.set_yscale("log"); a1.set_xlabel("items n  (W = 1,000)"); a1.set_ylabel("median time (ms, log)")
    a1.set_title("Time grows linearly with n")
    both = e3[e3.algorithm.isin(["dp_table", "dp_numpy"])].pivot_table(index=["vary", "n", "W", "seed"], columns="algorithm", values="ms").dropna()
    sp = float((both.dp_table / both.dp_numpy).median())
    x = sn.dp_table.dropna().index.max()
    note(a1, t, f"NumPy ≈ {sp:.0f}× faster", (x, sn.dp_numpy[x]), (x * 1.6, sn.dp_numpy[x] / 6), t["a"])
    a1.legend(loc="upper left", fontsize=11)
    mem = e3[(e3.vary == "W") & e3.peak_kib.notna()].groupby(["algorithm", "W"]).peak_kib.median().unstack(0) / 1024
    a2.plot(mem.index, mem.dp_numpy, "-o", ms=4, lw=2.2, color=t["a"], label="full table")
    a2.plot(mem.index, mem.dp_1d, "-o", ms=4, lw=2.2, color=t["d"], label="1-D + bit matrix")
    a2.set_xscale("log"); a2.set_yscale("log"); a2.set_xlabel("capacity W  (n = 100)"); a2.set_ylabel("peak memory (MiB, log)")
    a2.set_title("Memory is the real limit")
    W = mem.index.max(); f, o = mem.dp_numpy[W], mem.dp_1d[W]
    dot(a2, W, f, t["a"]); dot(a2, W, o, t["d"])
    note(a2, t, f"{f:.0f} MiB → {o:.1f} MiB  ({f / o:.0f}× less)", (W, o), (mem.index.min() * 1.5, o * 0.25), t["d"])
    a2.legend(loc="upper left", fontsize=11)
    for a in (a1, a2):
        for k in ("top", "right"): a.spines[k].set_visible(False)
    fig.tight_layout(w_pad=3)
    return svg(fig)


FAM = {"uncorrelated": "uncorrelated", "weakly_correlated": "weakly correlated", "strongly_correlated": "strongly correlated",
       "inverse_strongly_correlated": "inverse strongly corr.", "subset_sum": "subset sum"}


def gap(theme, w=7.2, h=3.7):
    fig, ax, t = _setup(theme, w, h)
    e5 = pd.read_csv(R / "e5_gap.csv"); d = e5[e5.n == 20].groupby("family").gap.agg(["median", "max"]) * 100
    d = d.sort_values("max"); y = np.arange(len(d))
    worst = d.index[-1]
    cols = [t["b"] if f == worst else t["a"] for f in d.index]
    ax.barh(y, d["max"], color=cols, alpha=.28, height=.62, label="worst run")
    ax.barh(y, d["median"], color=cols, height=.62, label="median run")
    ax.set_yticks(y, [FAM[f] for f in d.index]); ax.grid(axis="y", visible=False)
    ax.set_xlabel("greedy optimality gap at n = 20 (%)")
    note(ax, t, f"hardest family: worst {d['max'][worst]:.1f}%", (d["max"][worst], y[-1]), (d["max"][worst] * .45, y[-1] - 1.5), t["b"])
    ax.set_ylim(-.6, len(d) - .4); ax.legend(loc="lower right", fontsize=11)
    return svg(fig)


def trap(theme, w=6.6, h=3.7):
    fig, ax, t = _setup(theme, w, h)
    e6 = pd.read_csv(R / "e6_adverse.csv"); e6 = e6[e6.case == "trap"]
    ax.plot(e6.W, e6["greedy/opt"] * 100, "-o", lw=2.4, ms=5, color=t["b"], label="greedy")
    ax.plot(e6.W, e6["greedy_plus/opt"] * 100, "-o", lw=2.4, ms=5, color=t["c"], label="greedy+ (best single item)")
    ax.set_xscale("log"); ax.set_ylim(-8, 112); ax.set_xlabel("capacity W (log)"); ax.set_ylabel("% of the optimum")
    last = e6.iloc[-1]
    dot(ax, last.W, last["greedy/opt"] * 100, t["b"])
    note(ax, t, f"{100 * last['greedy/opt']:.3f}% of optimal", (last.W, last["greedy/opt"] * 100), (e6.W.iloc[1], 38), t["b"])
    note(ax, t, "greedy+ always 100% here", (e6.W.iloc[2], 100), (e6.W.iloc[1] * 1.3, 75), t["c"])
    ax.legend(loc="center right", fontsize=11, bbox_to_anchor=(1, .52))
    return svg(fig)


def surprise(theme, w=6.8, h=3.7):
    fig, ax, t = _setup(theme, w, h)
    b = pd.read_csv(R / "e6_large_W.csv"); p = b.pivot_table(index="W", columns="algorithm", values="ms")
    x = np.arange(len(p)); bw = .36
    ax.bar(x - bw / 2, p.exhaustive_gray, bw, color=t["a"], label="exhaustive (Gray)")
    ax.bar(x + bw / 2, p.dp_numpy, bw, color=t["b"], label="DP (NumPy)")
    ax.set_yscale("log"); ax.set_xticks(x, [f"W = {w:,}" for w in p.index]); ax.grid(axis="x", visible=False)
    ax.set_ylabel("time for n = 10 (ms, log)")
    i = len(p) - 1
    note(ax, t, f"DP {p.dp_numpy.iloc[i] / p.exhaustive_gray.iloc[i]:.0f}× slower", (i + bw / 2, p.dp_numpy.iloc[i]), (i - 1.05, p.dp_numpy.iloc[i] * .9), t["b"])
    note(ax, t, "exhaustive stays flat", (i - bw / 2, p.exhaustive_gray.iloc[i]), (i - 1.9, p.exhaustive_gray.iloc[i] * 6), t["a"])
    ax.legend(loc="upper left", fontsize=11)
    return svg(fig)


def truck(theme, w=11.4, h=3.5):
    fig, ax, t = _setup(theme, w, h)
    s = pd.read_csv(R / "e7_truck_sweep.csv")
    ax2 = ax.twinx(); ax2.grid(False)
    ax2.bar(s.W, s.lost_people, width=32, color=t["e"], alpha=.55, label="people lost by greedy")
    ax2.set_ylabel("people lost", color=t["e"]); ax2.tick_params(axis="y", colors=t["e"]); ax2.spines["right"].set_visible(True)
    ax2.spines["right"].set_color(t["grid"]); ax2.spines["top"].set_visible(False); ax2.set_ylim(0, s.lost_people.max() * 2.6)
    ax.plot(s.W, s.opt, lw=2.6, color=t["a"], label="optimal (DP)")
    ax.plot(s.W, s.greedy, lw=2, ls="--", color=t["b"], label="greedy")
    ax.set_zorder(ax2.get_zorder() + 1); ax.patch.set_visible(False)
    ax.set_xlabel("truck capacity W (kg)"); ax.set_ylabel("people supported")
    wr = s.loc[s.lost_people.idxmax()]
    dot(ax, wr.W, wr.greedy, t["b"])
    note(ax, t, f"{int(wr.W)} kg: greedy leaves {int(wr.lost_people)} people behind", (wr.W, wr.greedy), (wr.W + 250, wr.greedy - 380), t["b"])
    r = s[s.W == 2000].iloc[0]; dot(ax, 2000, r.opt, t["a"])
    note(ax, t, f"our truck, 2,000 kg: both {int(r.opt):,}", (2000, r.opt), (1250, r.opt + 120), t["a"])
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="lower right", fontsize=11)
    return svg(fig)
