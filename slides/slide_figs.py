"""Clean, presentation-sized charts for the slides, drawn from the result CSVs as inline SVG.

Each chart shows one idea: few series, lines labelled directly instead of a legend, and a single callout.
"""
import io
import logging
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.ticker import FuncFormatter, LogLocator, NullLocator  # noqa: E402

logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
R = Path(__file__).resolve().parents[1] / "results"

THEME = {
    "dark": dict(ink="#E6E8F0", dim="#8E96AA", grid="#232838", a="#A99BFF", b="#F87171", c="#34D399", d="#22D3EE", e="#FBBF24",
                 box="#171A25", muted="#4A5066"),
    "light": dict(ink="#141826", dim="#6A7186", grid="#E9EBF1", a="#5B3FE0", b="#DC2626", c="#059669", d="#0891B2", e="#D97706",
                  box="#FFFFFF", muted="#C3C7D3"),
}


def _setup(theme, w, h):
    t = THEME[theme]
    plt.rcParams.update({
        "svg.fonttype": "none", "font.family": ["Inter Tight", "DejaVu Sans"], "font.size": 15,
        "axes.edgecolor": t["grid"], "axes.labelcolor": t["dim"], "xtick.color": t["dim"], "ytick.color": t["dim"],
        "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "axes.grid": True, "axes.grid.axis": "y",
        "grid.color": t["grid"], "grid.linewidth": 1, "axes.facecolor": "none", "figure.facecolor": "none",
        "xtick.major.size": 0, "ytick.major.size": 0, "axes.labelsize": 14, "xtick.labelsize": 13.5, "ytick.labelsize": 13.5,
    })
    fig, ax = plt.subplots(figsize=(w, h))
    return fig, ax, t


def callout(ax, t, text, xy, xytext, color):
    ax.annotate(text, xy=xy, xytext=xytext, textcoords="data", ha="center", va="center", fontsize=15, color=t["ink"], fontweight=600,
                bbox=dict(boxstyle="round,pad=0.55,rounding_size=0.8", fc=t["box"], ec=color, lw=1.6),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.6, shrinkA=4, shrinkB=6, connectionstyle="arc3,rad=-0.2"), zorder=10)


def dot(ax, x, y, color, s=110):
    ax.scatter([x], [y], s=s, color=color, zorder=9, edgecolor="white", linewidth=2)


def label_end(ax, x, y, text, color):
    ax.text(x, y, "  " + text, color=color, fontsize=14, fontweight=600, va="center", ha="left")


def svg(fig):
    buf = io.StringIO(); fig.savefig(buf, format="svg", bbox_inches="tight", pad_inches=0.08, transparent=True); plt.close(fig)
    s = buf.getvalue(); s = s[s.find("<svg"):]
    s = re.sub(r'<svg([^>]*?) width="[^"]*" height="[^"]*"', r'<svg\1', s, count=1)
    return s.replace("<svg", '<svg class="chart" preserveAspectRatio="xMidYMid meet"', 1)


def _ms(v, _=None):
    return f"{v * 1000:g} µs" if v < 1 else (f"{v:g} ms" if v < 1000 else f"{v / 1000:g} s")


def exhaustive(theme, w=7.6, h=4.3):
    fig, ax, t = _setup(theme, w, h)
    g = pd.read_csv(R / "e1_exhaustive.csv").groupby(["algorithm", "n"]).ms.median().unstack(0)
    ax.plot(g.index, g.exhaustive, color=t["b"], lw=3)
    ax.plot(g.index, g.exhaustive_gray, color=t["a"], lw=3)
    n = int(g.index.max())
    label_end(ax, n, g.exhaustive[n], "plain", t["b"]); label_end(ax, n, g.exhaustive_gray[n], "Gray code", t["a"])
    ax.set_yscale("log"); ax.yaxis.set_major_locator(LogLocator(base=10, numticks=6)); ax.yaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_major_formatter(FuncFormatter(_ms)); ax.set_xlabel("number of items"); ax.set_xticks([5, 10, 15, 20])
    dot(ax, n, g.exhaustive[n], t["b"])
    callout(ax, t, "20 items: 0.7 seconds", (n, g.exhaustive[n]), (10.5, g.exhaustive[n] * .9), t["b"])
    ax.set_xlim(4.5, n + 3.2)
    return svg(fig)


def dp(theme, w=7.6, h=4.3):
    fig, ax, t = _setup(theme, w, h)
    e3 = pd.read_csv(R / "e3_dp.csv"); s = e3[(e3.vary == "n") & (e3.algorithm == "dp_numpy")].groupby("n").ms.median()
    s = s[s.index >= 500]
    ax.plot(s.index, s.values, color=t["a"], lw=3, marker="o", ms=7)
    ax.set_xlabel("number of items  (capacity fixed)"); ax.yaxis.set_major_formatter(FuncFormatter(_ms))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
    x0, x1 = s.index[len(s) // 2 - 1], s.index.max()
    dot(ax, x1, s[x1], t["a"])
    callout(ax, t, "a straight line:\nmore items, proportionally more time", (x1, s[x1]), (x1 * .45, s[x1] * .82), t["a"])
    ax.set_ylim(0, s.max() * 1.15)
    return svg(fig)


FAM = {"uncorrelated": "uncorrelated", "weakly_correlated": "weakly correlated", "strongly_correlated": "strongly correlated",
       "inverse_strongly_correlated": "inverse strongly", "subset_sum": "subset sum"}


def gap(theme, w=7.6, h=4.3):
    fig, ax, t = _setup(theme, w, h)
    e5 = pd.read_csv(R / "e5_gap.csv"); d = (e5[e5.n == 20].groupby("family").gap.median() * 100).sort_values()
    y = np.arange(len(d)); worst = d.index[-1]
    ax.barh(y, d.values, height=.58, color=[t["b"] if f == worst else t["muted"] for f in d.index])
    ax.set_yticks(y, [FAM[f] for f in d.index]); ax.grid(axis="y", visible=False); ax.grid(axis="x", visible=True)
    ax.set_xlabel("how far greedy falls short of the best answer (typical run)")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}%"))
    for yi, v in zip(y, d.values):
        ax.text(v + .05, yi, f"{v:.1f}%", va="center", fontsize=13.5, color=t["ink"] if d.index[yi] == worst else t["dim"], fontweight=600)
    ax.set_xlim(0, d.max() * 1.25)
    return svg(fig)


def trap(theme, w=7.6, h=4.3):
    fig, ax, t = _setup(theme, w, h)
    e6 = pd.read_csv(R / "e6_adverse.csv"); e6 = e6[e6.case == "trap"]
    ax.plot(e6.W, e6["greedy_plus/opt"] * 100, color=t["c"], lw=3)
    ax.plot(e6.W, e6["greedy/opt"] * 100, color=t["b"], lw=3)
    ax.set_xscale("log"); ax.set_ylim(-6, 118); ax.set_xlabel("size of the crate (log scale)")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}%")); ax.set_yticks([0, 50, 100])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
    W = e6.W.iloc[-1]
    label_end(ax, W, 100, "greedy+", t["c"]); label_end(ax, W, e6["greedy/opt"].iloc[-1] * 100, "greedy", t["b"])
    dot(ax, W, e6["greedy/opt"].iloc[-1] * 100, t["b"])
    callout(ax, t, "greedy gets almost nothing", (W, 0), (e6.W.iloc[2], 45), t["b"])
    ax.set_xlim(e6.W.min() / 1.6, W * 9)
    return svg(fig)


def surprise(theme, w=7.6, h=4.3):
    fig, ax, t = _setup(theme, w, h)
    b = pd.read_csv(R / "e6_large_W.csv"); p = b.pivot_table(index="W", columns="algorithm", values="ms")
    ax.plot(p.index, p.dp_numpy, color=t["b"], lw=3, marker="o", ms=7)
    ax.plot(p.index, p.exhaustive_gray, color=t["a"], lw=3, marker="o", ms=7)
    ax.set_xscale("log"); ax.set_xlabel("truck capacity W, with only 10 items (log scale)")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}")); ax.set_xticks(list(p.index))
    ax.yaxis.set_major_formatter(FuncFormatter(_ms)); ax.set_ylim(0, p.dp_numpy.max() * 1.18)
    W = p.index.max()
    label_end(ax, W, p.dp_numpy[W], "DP", t["b"]); label_end(ax, W, p.exhaustive_gray[W], "exhaustive", t["a"])
    callout(ax, t, "exhaustive stays flat", (p.index[1], p.exhaustive_gray.iloc[1]), (p.index[1] * 1.2, p.dp_numpy.max() * .55), t["a"])
    ax.set_xlim(p.index.min() / 1.5, W * 6)
    return svg(fig)


def truck(theme, w=7.6, h=4.3):
    fig, ax, t = _setup(theme, w, h)
    s = pd.read_csv(R / "e7_truck_sweep.csv")
    ax.fill_between(s.W, s.greedy, s.opt, color=t["b"], alpha=.18, lw=0)
    ax.plot(s.W, s.opt, color=t["a"], lw=3); ax.plot(s.W, s.greedy, color=t["b"], lw=2.2, ls=(0, (5, 3)))
    ax.set_xlabel("truck capacity (kg)"); ax.set_ylabel("people helped")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}")); ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
    e = s.W.max()
    label_end(ax, e, s.opt.iloc[-1] + 70, "best load (DP)", t["a"]); label_end(ax, e, s.greedy.iloc[-1] - 120, "greedy", t["b"])
    wr = s.loc[s.lost_people.idxmax()]
    dot(ax, wr.W, wr.greedy, t["b"])
    callout(ax, t, f"{int(wr.W)} kg: {int(wr.lost_people)} people left behind", (wr.W, wr.greedy), (wr.W + 700, wr.greedy - 330), t["b"])
    ax.set_xlim(s.W.min() - 40, e * 1.28)
    return svg(fig)
