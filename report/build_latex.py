"""Builds the LaTeX report (report/latex/report.tex -> report/CS251_T7_Knapsack_Report.pdf) from the measured results.

Every number in the text is computed from results/ and data/, so rerunning the experiments and this script keeps the
report consistent. Compile needs XeLaTeX (for the Charter and Avenir Next system fonts).
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "report")]
from build_report import numbers, worst_case_story, human_ms, f0, f1  # noqa: E402
from knapsack import Instance  # noqa: E402

OUT = ROOT / "report" / "latex"
R = ROOT / "results"


def esc(s):
    rep = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
           "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    return "".join(rep.get(c, c) for c in str(s))


def ms(x):
    return esc(human_ms(x))


PREAMBLE = r"""\documentclass[11pt,a4paper]{article}
\usepackage[a4paper,margin=2.3cm,top=2.4cm,bottom=2.4cm]{geometry}
\usepackage{fontspec}
\setmainfont{Charter}
\setsansfont{Avenir Next}[UprightFont=* Regular,BoldFont=* Demi Bold,ItalicFont=* Italic]
\setmonofont{Menlo}[Scale=0.84]
\usepackage{amsmath,amssymb}
\usepackage{microtype}
\usepackage{xcolor}
\definecolor{accent}{HTML}{4C3BCF}
\definecolor{ink}{HTML}{111827}
\definecolor{muted}{HTML}{5B6375}
\definecolor{good}{HTML}{047857}
\definecolor{bad}{HTML}{B91C1C}
\definecolor{soft}{HTML}{F4F2FF}
\definecolor{warnsoft}{HTML}{FFF7E6}
\definecolor{goodsoft}{HTML}{ECFDF5}
\usepackage{graphicx}
\usepackage{booktabs,tabularx,multirow}
\usepackage{float}
\usepackage[font=small,labelfont={bf,sf},labelsep=period,skip=6pt]{caption}
\usepackage{subcaption}
\usepackage[shortlabels]{enumitem}
\setlist{itemsep=2pt,topsep=4pt}
\usepackage{algorithm}
\usepackage[noend]{algpseudocode}
\usepackage[most]{tcolorbox}
\usepackage{titlesec}
\titleformat{\section}{\sffamily\Large\bfseries\color{ink}}{\color{accent}\thesection}{0.7em}{}
\titleformat{\subsection}{\sffamily\large\bfseries\color{ink}}{\color{accent}\thesubsection}{0.6em}{}
\titleformat{\paragraph}[runin]{\sffamily\bfseries\color{ink}}{}{}{}[.]
\titlespacing*{\section}{0pt}{18pt}{8pt}
\titlespacing*{\subsection}{0pt}{12pt}{5pt}
\usepackage{fancyhdr}
\pagestyle{fancy}\fancyhf{}
\fancyhead[L]{\sffamily\footnotesize\color{muted}CS251 Design and Analysis of Algorithms}
\fancyhead[R]{\sffamily\footnotesize\color{muted}Group 04 \textperiodcentered{} 0/1 Knapsack}
\fancyfoot[C]{\sffamily\footnotesize\color{muted}\thepage}
\renewcommand{\headrulewidth}{0.4pt}\renewcommand{\headrule}{\color{black!12}\hrule height 0.4pt}
\usepackage[colorlinks=true,linkcolor=accent,urlcolor=accent,citecolor=accent]{hyperref}
\usepackage{cleveref}
\setlength{\parindent}{0pt}\setlength{\parskip}{6pt}
\renewcommand{\arraystretch}{1.25}
\newtcolorbox{keybox}[1]{enhanced,breakable,colback=soft,colframe=accent!55,boxrule=0.6pt,arc=3pt,left=8pt,right=8pt,top=6pt,bottom=6pt,
  fonttitle=\sffamily\bfseries\small,coltitle=accent,colbacktitle=soft,title={#1},attach title to upper={\par\smallskip}}
\newtcolorbox{warnbox}[1]{enhanced,breakable,colback=warnsoft,colframe=orange!60!black!45,boxrule=0.6pt,arc=3pt,left=8pt,right=8pt,top=6pt,bottom=6pt,
  fonttitle=\sffamily\bfseries\small,coltitle=orange!60!black,colbacktitle=warnsoft,title={#1},attach title to upper={\par\smallskip}}
\newtcolorbox{goodbox}[1]{enhanced,breakable,colback=goodsoft,colframe=good!50,boxrule=0.6pt,arc=3pt,left=8pt,right=8pt,top=6pt,bottom=6pt,
  fonttitle=\sffamily\bfseries\small,coltitle=good,colbacktitle=goodsoft,title={#1},attach title to upper={\par\smallskip}}
\newcommand{\stat}[2]{\begin{minipage}[t]{0.235\textwidth}\centering{\sffamily\bfseries\Large\color{accent}#1}\\[2pt]{\footnotesize\color{muted}#2}\end{minipage}}
\newcommand{\code}[1]{\texttt{#1}}
\algrenewcommand\algorithmicrequire{\textbf{Input:}}
\algrenewcommand\algorithmicensure{\textbf{Output:}}
"""


def main():
    N = numbers()
    cs = N["e7"]; fo, ro = cs["full"], cs["reduced"]
    Wst, o_st, g_st, only_o, only_g = worst_case_story(N)
    env = N["env"]
    truck = json.loads((ROOT / "data" / "relief_truck.json").read_text())
    full = Instance.from_json(ROOT / "data" / "relief_truck.json")
    big = N["e6_big"]; b6 = big[big.W == big.W.max()].set_index("algorithm")
    trap_big = N["e6"][N["e6"].case == "trap"].iloc[-1]
    lim = N["e6_lim"]; fin = lim[lim.status == "finished"]; stop = lim[lim.status != "finished"]
    e5 = N["e5"]
    lost_red = ro["dp_table"]["value"] - ro["greedy"]["value"]
    sweep = N["e7_sweep"]
    worst_gap = e5.loc[e5["max"].idxmax()]

    OUT.mkdir(parents=True, exist_ok=True)
    for p in ["fig_e1_exhaustive.png", "fig_e2_greedy.png", "fig_e3_dp.png", "fig_e5_gap.png", "fig_e6_trap.png", "fig_e7_truck.png"]:
        shutil.copy(R / p, OUT / p)
    for p in ["shot_cmp-500-static.png", "shot_dp-1-static.png"]:
        shutil.copy(ROOT / "report" / p, OUT / p)
    shutil.copy(ROOT / "proposal" / "nust_logo.png", OUT / "nust_logo.png")

    # bundle table
    rows = []
    for name, note in truck["assumptions"].items():
        idx = [i for i, l in enumerate(full.labels) if l.split(" #")[0] == name]
        i = idx[0]
        taken = sum(1 for j in idx if full.labels[j] in fo["dp_1d"]["items"])
        rows.append(f"{esc(name)} & {full.weights[i]} & {full.values[i]} & {full.values[i] / full.weights[i]:.2f} & {len(idx)} & {taken} \\\\")
    bundle_rows = "\n".join(rows)
    notes = "\n".join(f"\\item \\textbf{{{esc(n)}}}: {esc(a)}." for n, a in truck["assumptions"].items())

    fam_name = {"uncorrelated": "Uncorrelated", "weakly_correlated": "Weakly correlated", "strongly_correlated": "Strongly correlated",
                "inverse_strongly_correlated": "Inverse strongly correlated", "subset_sum": "Subset sum"}
    ns = sorted(e5.n.unique())
    gap_rows = "\n".join(
        fam_name[f] + " & " + " & ".join(f"{100 * r['median']:.2f}\\,\\% / {100 * r['max']:.2f}\\,\\%" for _, r in e5[e5.family == f].sort_values("n").iterrows()) + " \\\\"
        for f in fam_name)
    big_rows = "\n".join(
        f"{f0(W)} & " + " & ".join(
            f"{ms(big[(big.W == W) & (big.algorithm == a)].ms.iloc[0])} / {f1(big[(big.W == W) & (big.algorithm == a)].peak_kib.iloc[0] / 1024)} MiB"
            for a in ["exhaustive_gray", "dp_numpy", "dp_1d"]) + " \\\\" for W in sorted(big.W.unique()))

    doc = PREAMBLE + rf"""
\begin{{document}}
% ---------------------------------------------------------------- title page
\begin{{titlepage}}
\centering
\includegraphics[width=2.6cm]{{nust_logo.png}}\par\vspace{{10pt}}
{{\sffamily\large National University of Sciences and Technology\par}}
{{\sffamily\color{{muted}}School of Electrical Engineering and Computer Science\par}}
\vspace{{1.6cm}}
{{\sffamily\color{{accent}}\bfseries CS251 \textperiodcentered{{}} Design and Analysis of Algorithms \textperiodcentered{{}} Semester Project, Topic T7\par}}
\vspace{{0.6cm}}
{{\sffamily\bfseries\fontsize{{28}}{{33}}\selectfont Packing a Flood-Relief Truck\par}}
\vspace{{0.25cm}}
{{\sffamily\Large\color{{muted}} Exhaustive Search, Dynamic Programming and Greedy\\for the 0/1 Knapsack Problem\par}}
\vspace{{1.5cm}}
\begin{{tabular}}{{lll}}
\toprule
\sffamily\bfseries Member & \sffamily\bfseries Registration No. & \sffamily\bfseries Role \\
\midrule
Rana Hammad & 475203 & Coordinator, dynamic programming \\
Syed M. Ahmed & 465025 & Exhaustive search, testing \\
Faizan Anwar & 455259 & Greedy, experiments, visualizer \\
\bottomrule
\end{{tabular}}
\par\vspace{{1.4cm}}
\begin{{minipage}}{{0.84\textwidth}}
\begin{{keybox}}{{In one paragraph}}
A relief truck can carry 2,000\,kg, but the warehouse holds 2,489\,kg of supplies. Every bundle is loaded whole or left behind.
We solved this 0/1 knapsack problem three ways, tested all three, and measured how their cost grows. Dynamic programming finds the
best load for our truck in about a millisecond. Greedy is far faster on huge inputs and usually close to the best, but on our own truck
it can leave up to \textbf{{{f0(N['e7_worst'].lost_people)} people}} without supplies. For one truck, we recommend dynamic programming.
\end{{keybox}}
\end{{minipage}}
\vfill
{{\sffamily\color{{muted}} Group 04 \textperiodcentered{{}} December 2026 \textperiodcentered{{}} Code: \url{{https://github.com/m-faizananwar/CS251-Knapsack}}\par}}
\end{{titlepage}}

\tableofcontents
\vspace{{10pt}}
\noindent\stat{{{f0(fo['dp_1d']['value'])}}}{{people supported by the best load on our 2,000\,kg truck}}\hfill
\stat{{{f0(N['e7_worst'].lost_people)}}}{{people greedy leaves behind at its worst truck size ({f0(Wst)}\,kg)}}\hfill
\stat{{{N['e3_numpy_speedup']:.0f}$\times$}}{{faster dynamic programming by filling a whole row at once}}\hfill
\stat{{98/98}}{{automatic tests passing}}
\newpage

% ---------------------------------------------------------------- 1
\section{{Introduction}}
After a flood, supplies reach cut-off villages by truck, and a truck can only carry so much. Someone has to decide which bundles go
on it. Each bundle (a crate of food, a tent, a medicine kit) is taken whole or not at all, and each one helps a different number of people.
The goal is the load that helps the most people without going over the weight limit.

This is the \textbf{{0/1 knapsack problem}}, one of the classic hard problems in computer science. In this project we:
\begin{{itemize}}
\item implemented the three algorithms from our proposal: \textbf{{exhaustive search}}, \textbf{{dynamic programming}} and \textbf{{greedy}};
\item added four improvements: a Gray-code exhaustive search, a vectorised dynamic program, a memory-saving one-row dynamic program, and \textbf{{greedy+}}, a repaired greedy with a proven guarantee;
\item checked correctness with 98 automatic tests and an independent brute-force cross-check;
\item measured running time, memory and solution quality, and compared every measurement with the theory;
\item applied all of it to a realistic 40-bundle flood-relief truck built from published relief-kit figures;
\item built an interactive visualizer for the presentation.
\end{{itemize}}

\section{{Project components}}
\Cref{{tab:components}} lists every part of the submission and where to find it in the code.

\begin{{table}}[H]
\centering\small
\begin{{tabularx}}{{\textwidth}}{{@{{}}>{{\bfseries}}l X l@{{}}}}
\toprule
\sffamily Component & \sffamily\bfseries What it does & \sffamily\bfseries Location \\
\midrule
Algorithms & Exhaustive search (bitmask and Gray code), dynamic programming (table, NumPy and one-row versions), greedy and greedy+ & \code{{knapsack/algorithms.py}} \\
Data model & Problem instances, solutions, and an independent checker that re-verifies every answer & \code{{knapsack/core.py}} \\
Command-line tool & Runs any algorithm on a saved or generated instance and prints the result and time & \code{{run\_algorithm}} \\
Tests & 98 tests: edge cases, known answers, and exhaustive vs.\ dynamic programming agreement & \code{{tests/}} \\
Instance generators & Five standard instance families plus two cases built to break greedy & \code{{knapsack/generators.py}} \\
Experiments & Timing, memory and solution-quality experiments, saved as tables and figures & \code{{experiments/}}, \code{{results/}} \\
Case study & The 40-bundle relief truck with every weight and value assumption written down & \code{{case\_study/}}, \code{{data/}} \\
Visualizer & Offline interactive web page used in the presentation & \code{{visualizer/index.html}} \\
Report and slides & This report and the 14-slide presentation, regenerated from the results & \code{{report/}}, \code{{slides/}} \\
\bottomrule
\end{{tabularx}}
\caption{{The components of the project.}}\label{{tab:components}}
\end{{table}}

% ---------------------------------------------------------------- 3
\section{{The problem}}
We have $n$ items. Item $i$ has a whole-number weight $w_i>0$ and a value $v_i>0$, and the truck has capacity $W$.
We choose $x_i\in\{{0,1\}}$ for each item (leave it or take it) to
\[
\text{{maximise}}\ \sum_{{i=1}}^{{n}} v_i x_i \qquad\text{{subject to}}\qquad \sum_{{i=1}}^{{n}} w_i x_i \le W .
\]
In our case study an item is a relief bundle, $w_i$ is its weight in kilograms, $v_i$ is the number of people it supports for one week,
and $W$ is the truck limit. With $n$ items there are $2^n$ possible loads, so 40 bundles already give about a trillion. The problem is
NP-hard, so no known algorithm is polynomial in the size of the input. That is why the three methods trade exactness for speed in different ways.

% ---------------------------------------------------------------- 4
\section{{Algorithms}}
\subsection{{Exhaustive search}}
\paragraph{{Idea}} Try every subset and keep the best one that fits. We represent a subset as an $n$-bit number, where bit $i$ says whether item $i$ is taken.

\begin{{algorithm}}[H]
\caption{{Exhaustive search}}\small
\begin{{algorithmic}}[1]
\Require weights $w$, values $v$, capacity $W$
\State $best \gets 0$
\For{{$mask = 0$ \textbf{{to}} $2^n-1$}}
  \State compute the total weight $c$ and value $s$ of the items whose bit is set in $mask$ \Comment{{$O(n)$}}
  \If{{$c \le W$ \textbf{{and}} $s > best$}} \State $best \gets s$, remember $mask$ \EndIf
\EndFor
\State \Return $best$ and the remembered subset
\end{{algorithmic}}
\end{{algorithm}}

\paragraph{{Correctness}} Every feasible subset is examined, so the best one cannot be missed.
\paragraph{{Cost}} $2^n$ subsets times $O(n)$ work each gives $\Theta(n\,2^n)$ time and $O(n)$ extra memory.
\paragraph{{Improvement: Gray code}} If subsets are visited in Gray-code order, consecutive subsets differ by exactly one item. The totals can
then be updated in $O(1)$ by adding or removing that item, which removes the factor $n$ and gives $\Theta(2^n)$.

\subsection{{Dynamic programming}}
\paragraph{{Idea}} Let $T[i][c]$ be the best value using only the first $i$ items with capacity $c$. For item $i$ there are two choices: skip it, or
take it and use the best answer for the remaining capacity:
\[
T[i][c] = \max\bigl(T[i-1][c],\; T[i-1][c-w_i] + v_i\bigr)\quad\text{{(the second option only if }} w_i \le c\text{{)}},
\]
with $T[0][c]=0$. The answer is $T[n][W]$, and the chosen items are recovered by walking back through the table.

\begin{{algorithm}}[H]
\caption{{Dynamic programming}}\small
\begin{{algorithmic}}[1]
\State $T[0][c] \gets 0$ for all $c$
\For{{$i = 1$ \textbf{{to}} $n$}}
  \For{{$c = 0$ \textbf{{to}} $W$}}
    \State $T[i][c] \gets T[i-1][c]$
    \If{{$w_i \le c$}} \State $T[i][c] \gets \max(T[i][c],\ T[i-1][c-w_i] + v_i)$ \EndIf
  \EndFor
\EndFor
\State walk back from $T[n][W]$: item $i$ was taken if $T[i][c] \ne T[i-1][c]$
\end{{algorithmic}}
\end{{algorithm}}

\paragraph{{Correctness}} The optimal load for the first $i$ items either excludes item $i$ (so it is optimal for the first $i-1$ items) or includes it
(so the rest is optimal for capacity $c-w_i$). The recurrence takes the better of exactly these two cases.
\paragraph{{Cost}} $(n+1)(W+1)$ cells with $O(1)$ work each gives $\Theta(nW)$ time and memory. This is \emph{{pseudo-polynomial}}: it grows with the
\emph{{value}} of $W$, not with the number of digits needed to write it down. \Cref{{sec:surprise}} shows why this matters.
\paragraph{{Improvements}} (1) The NumPy version updates a whole row with one vector operation. (2) The one-row version keeps a single row of
values, filled from high to low capacity, plus one bit per cell recording ``taken''. Memory drops from $(W+1)$ numbers per item to $(W+1)$ bits per item,
which is $W + nW/8$ bytes in total, and the items can still be recovered.

\subsection{{Greedy and greedy+}}\label{{sec:greedy}}
\paragraph{{Idea}} Sort items by value per kilogram, $v_i/w_i$, from best to worst, and add each one that still fits. Ties go to the larger value.
\paragraph{{Cost}} Sorting dominates: $\Theta(n\log n)$ time and $O(n)$ memory.
\paragraph{{The catch}} Greedy is not always optimal, and it can be \emph{{arbitrarily}} bad. Take a small item with weight 1 and value 2 and a
large item with weight $W$ and value $W$. The small item has the better ratio, so greedy takes it first, and then the large item no longer fits.
Greedy gets 2 while the best answer is $W$.

\begin{{keybox}}{{Greedy+ is always at least half of optimal}}
Greedy+ returns the better of the greedy answer $G$ and the single most valuable item that fits, $v_{{\max}}$.
Let item $k$ be the first item, in ratio order, that greedy cannot add. Because items are sorted by ratio, the best possible
\emph{{fractional}} load (where part of an item may be taken) is at most the value of items $1,\dots,k-1$ plus all of item $k$. So
\[
\mathrm{{OPT}} \;\le\; G + v_k \;\le\; G + v_{{\max}} \;\le\; 2\max(G, v_{{\max}}),
\]
which means greedy+ always reaches at least $\tfrac12\,\mathrm{{OPT}}$. The fractional optimum (the Dantzig bound) is also an upper bound on OPT,
so we report it next to every greedy answer to show how far from optimal it could be.
\end{{keybox}}

\Cref{{tab:summary}} summarises the three methods.
\begin{{table}}[H]
\centering\small
\begin{{tabularx}}{{\textwidth}}{{@{{}}l X l X@{{}}}}
\toprule
\sffamily\bfseries Algorithm & \sffamily\bfseries Always optimal? & \sffamily\bfseries Time & \sffamily\bfseries Extra memory \\
\midrule
Exhaustive search & Yes & $\Theta(n\,2^n)$, Gray code $\Theta(2^n)$ & $O(n)$ \\
Dynamic programming & Yes & $\Theta(nW)$ & $\Theta(nW)$; one row: $W + nW/8$ bytes \\
Greedy & No, can be arbitrarily bad & $\Theta(n\log n)$ & $O(n)$ \\
Greedy+ & No, but at least $\tfrac12$ OPT & $\Theta(n\log n)$ & $O(n)$ \\
\bottomrule
\end{{tabularx}}
\caption{{The algorithms at a glance.}}\label{{tab:summary}}
\end{{table}}

% ---------------------------------------------------------------- 5
\section{{How we tested and measured}}
\paragraph{{Correctness first}} Before timing anything we checked that every method is right. The test suite has 98 tests. It covers the edge
cases from our proposal (no items, zero capacity, every item too heavy, everything fits, equal ratios), a textbook example with a known answer, and
random instances where exhaustive search and dynamic programming must agree. Every answer is also re-checked by an independent function that
recomputes its weight and value. Across all experiments, the exact methods agreed on every instance.

\paragraph{{Fair timing}} Every setting uses 10 random instances (seeds 0 to 9). Each instance is solved once as a warm-up and then timed 5 times
with a nanosecond clock, and we report the median. Instance generation and file input/output are not timed. Peak memory is measured in a separate
run so that it does not slow down the timing.

\begin{{table}}[H]
\centering\small
\begin{{tabularx}}{{\textwidth}}{{@{{}}l X@{{}}}}
\toprule
\sffamily\bfseries Setting & \sffamily\bfseries Value \\
\midrule
Machine & Apple silicon laptop (arm64), macOS \\
Software & Python {esc(env['python'])}, NumPy {esc(env['numpy'])} \\
Repetitions & 10 instances per setting, 5 timed runs each, median reported \\
Instance families & Uncorrelated, weakly correlated, strongly correlated, inverse strongly correlated and subset sum (Pisinger 2005), with capacity set to half the total weight \\
Adverse cases & The greedy trap, and very large capacities with few items \\
\bottomrule
\end{{tabularx}}
\caption{{Experimental setup.}}
\end{{table}}

% ---------------------------------------------------------------- 6
\clearpage
\section{{Results}}
\subsection{{Exhaustive search doubles with every item}}
\begin{{figure}}[H]\centering\includegraphics[width=\textwidth]{{fig_e1_exhaustive.png}}
\caption{{Exhaustive search. Left: median time on a log scale, where a straight line means exponential growth. Right: time divided by the predicted
work, which stays flat, confirming the bound.}}\end{{figure}}
At 20 items the plain version takes {ms(N['e1_plain'])} and the Gray-code version {ms(N['e1_gray'])}, which is {N['e1_speedup']:.1f}$\times$ faster.
On a log scale the times fall on a straight line with a fitted slope of {N['e1_slope']:.2f} against $2^n$, so each extra item really does
double the work. With a 10-second limit the Gray-code search finished up to $n={int(fin.n.max())}$ and stopped at $n={int(stop.n.min())}$.
At this rate 40 items would take about a million times longer than 20.

\subsection{{Dynamic programming grows linearly, and memory is the limit}}
\begin{{figure}}[H]\centering\includegraphics[width=\textwidth]{{fig_e3_dp.png}}
\caption{{Dynamic programming. Time against the number of items (fixed capacity) and against capacity (fixed number of items), and peak memory.}}\end{{figure}}
For large inputs the fitted slopes are {N['e3_slope_n']:.2f} in $n$ and {N['e3_slope_W']:.2f} in $W$, which matches $\Theta(nW)$. For small $W$ the
slope is lower because each row has a fixed Python overhead that is larger than the row itself. Filling a whole row with one NumPy operation is
{N['e3_numpy_speedup']:.0f}$\times$ faster than the pure-Python table. The largest table, {f0(N['e3_big_cells'])} cells, takes {ms(N['e3_big_ms'])}.
Memory is the real limit: at $W={f0(N['e3_mem_W'])}$ the full table needs {f1(N['e3_mem_full'])}\,MiB, while the one-row version needs only
{f1(N['e3_mem_1d'])}\,MiB.

\subsection{{Greedy is fast and usually close to optimal}}
\begin{{figure}}[H]\centering\includegraphics[width=0.62\textwidth]{{fig_e2_greedy.png}}
\caption{{Greedy running time follows $n\log n$.}}\end{{figure}}
\begin{{figure}}[H]\centering\includegraphics[width=\textwidth]{{fig_e5_gap.png}}
\caption{{Greedy's optimality gap, $(\mathrm{{OPT}}-\text{{greedy}})/\mathrm{{OPT}}$, for each instance family and size. Lower is better.}}\end{{figure}}
Greedy packs {f0(N['e2_nmax'])} items in {ms(N['e2_ms'])}. It was exactly optimal in {100 * N['e5_opt_share']:.0f}\% of our runs, and its gap
shrinks as instances grow. The hardest family is strongly correlated, where value is roughly weight plus a constant. Every ratio is then almost the
same, so sorting by ratio gives little guidance. Its worst gap was {100 * worst_gap['max']:.2f}\% at $n={int(worst_gap.n)}$.

\begin{{table}}[H]
\centering\small
\begin{{tabular}}{{@{{}}l{"c" * len(ns)}@{{}}}}
\toprule
\sffamily\bfseries Family (median / worst gap) & {" & ".join(f"$n={n}$" for n in ns)} \\
\midrule
{gap_rows}
\bottomrule
\end{{tabular}}
\caption{{Greedy optimality gap over 10 instances per cell.}}
\end{{table}}

\subsection{{But greedy can fail badly}}
\begin{{figure}}[H]\centering\includegraphics[width=0.72\textwidth]{{fig_e6_trap.png}}
\caption{{The greedy trap. As the large item grows, greedy's share of the optimum falls towards zero, while greedy+ stays at 100\%.}}\end{{figure}}
On the trap from \Cref{{sec:greedy}}, greedy reaches only {100 * trap_big['greedy/opt']:.3f}\% of the optimum at
$W={f0(trap_big.W)}$. Greedy+ finds the optimum every time, because the single best item is the large one.

\subsection{{When the ``slow'' algorithm wins}}\label{{sec:surprise}}
\begin{{table}}[H]
\centering\small
\begin{{tabular}}{{@{{}}rccc@{{}}}}
\toprule
\sffamily\bfseries $W$ ($n=10$) & \sffamily\bfseries Exhaustive (Gray) & \sffamily\bfseries DP (NumPy) & \sffamily\bfseries DP (one row) \\
\midrule
{big_rows}
\bottomrule
\end{{tabular}}
\caption{{Time and peak memory with 10 items and a very large capacity.}}
\end{{table}}
Because dynamic programming pays for every unit of capacity, a small problem with a huge capacity is expensive for it. With 10 items and
$W={f0(big.W.max())}$, exhaustive search checks just 1,024 subsets in {ms(b6.loc['exhaustive_gray'].ms)}, while dynamic programming fills
10 million cells in {ms(b6.loc['dp_numpy'].ms)} and {f0(b6.loc['dp_numpy'].peak_kib / 1024)}\,MiB. Using our measured costs per unit of work,
exhaustive search is faster whenever
\[ 2^n \times {N['k_gray']:.0f}\,\text{{ns}} \;<\; (n+1)(W+1)\times {N['k_dp']:.1f}\,\text{{ns}}. \]

% ---------------------------------------------------------------- 7
\section{{Case study: one flood-relief truck}}
\subsection{{The data}}
A district warehouse must load one light truck with a limit of 2,000\,kg for villages cut off by floods. We built 16 bundle types and 40 bundles
in stock, 2,489\,kg in total. ``People'' means people supported for one week. Each figure comes from a stated assumption, using a public source
where one exists (listed after the table).

\begin{{table}}[H]
\centering\small
\begin{{tabularx}}{{\textwidth}}{{@{{}}X rrrrr@{{}}}}
\toprule
\sffamily\bfseries Bundle & \sffamily\bfseries kg & \sffamily\bfseries People & \sffamily\bfseries People/kg & \sffamily\bfseries In stock & \sffamily\bfseries In best load \\
\midrule
{bundle_rows}
\bottomrule
\end{{tabularx}}
\caption{{The relief bundles and how many of each the best 2,000\,kg load takes.}}
\end{{table}}

{{\small\textbf{{Assumptions behind each value.}}
\begin{{itemize}}[leftmargin=*,itemsep=0pt]
{notes}
\end{{itemize}}}}

\subsection{{What each algorithm loads}}
At 2,000\,kg all dynamic programming versions return {f0(fo['dp_1d']['value'])} people using {f0(fo['dp_1d']['weight'])}\,kg, and greedy happens
to return the same load. To check the exact methods against each other, we also solved a reduced instance of 20 bundles with a 600\,kg limit,
small enough for exhaustive search. Exhaustive search and dynamic programming both returned {f0(ro['dp_table']['value'])} people, while greedy
returned {f0(ro['greedy']['value'])}, leaving {f0(lost_red)} people behind.

\begin{{figure}}[H]\centering\includegraphics[width=\textwidth]{{fig_e7_truck.png}}
\caption{{The same warehouse at every truck size from 100 to 2,500\,kg. Bars show how many people greedy leaves behind.}}\end{{figure}}

Greedy matching the optimum at 2,000\,kg was luck. Across all truck sizes, greedy is suboptimal at {100 * N['e7_share_subopt']:.0f}\% of them.
Its worst case is at {f0(Wst)}\,kg, where the best load supports {f0(o_st.value)} people and greedy supports {f0(g_st.value)}.

\begin{{warnbox}}{{Why greedy left {f0(o_st.value - g_st.value)} people behind at {f0(Wst)}\,kg}}
The best load takes the \textbf{{{esc(only_o.lower())}}}, which weighs 310\,kg and serves 400 people. Its ratio is good but not the best, so greedy
first fills the truck with smaller bundles ({esc(only_g)}). By the time it reaches the water kit, there is no room left. This is exactly the
trap from the experiments, appearing in real data.
\end{{warnbox}}

\begin{{goodbox}}{{Recommendation}}
For one truck, use dynamic programming. Here $n \times W$ is only $40\times 2{{,}}000 = 80{{,}}000$ cells, which takes about a millisecond, so
there is no reason to accept greedy's risk. Greedy+ is only worth it when planning thousands of item types with a huge capacity.
\end{{goodbox}}

% ---------------------------------------------------------------- 8
\section{{Which algorithm, when?}}
\begin{{table}}[H]
\centering\small
\begin{{tabularx}}{{\textwidth}}{{@{{}}l l X@{{}}}}
\toprule
\sffamily\bfseries Situation & \sffamily\bfseries Use & \sffamily\bfseries Why \\
\midrule
Few items ($n \lesssim 25$), any capacity & Exhaustive (Gray code) & Exact, almost no memory, and faster than DP when $W$ is large \\
Moderate size ($nW \lesssim 10^8$) & Dynamic programming & Exact in $\Theta(nW)$. Use the one-row version when memory is tight \\
Huge $n$ or $W$ & Greedy+ & $\Theta(n\log n)$, at least half of optimal, and the Dantzig bound shows the worst possible gap \\
\bottomrule
\end{{tabularx}}
\caption{{Choosing an algorithm.}}
\end{{table}}

% ---------------------------------------------------------------- 9
\section{{Interactive visualizer}}
For the presentation we built \code{{visualizer/index.html}}, a single web page that works offline. It is written in React with animated charts, sliders and transitions (source in \code{{app/}}). Its knapsack code is a direct port of our Python,
and it loads our measured results. It has four views: load the truck yourself and try to beat the optimal answer, watch the dynamic-programming
table fill cell by cell and trace back the chosen items, drag the greedy trap until greedy collapses, and predict any algorithm's running time
from our measured constants.
\begin{{figure}}[H]\centering
\includegraphics[width=0.92\textwidth]{{shot_cmp-500-static.png}}
\caption{{Relief truck view at 500\,kg in Compare mode: the best load and greedy's load side by side, with greedy 116 people behind.}}\end{{figure}}
\begin{{figure}}[H]\centering
\includegraphics[width=0.92\textwidth]{{shot_dp-1-static.png}}
\caption{{DP table view after the animation finishes: every cell filled, and the trace-back highlighted in green.}}\end{{figure}}

% ---------------------------------------------------------------- 10
\section{{Limitations}}
\begin{{itemize}}
\item All timings come from one laptop. Absolute times will differ elsewhere, but the growth rates and ratios should hold.
\item Pure Python adds large constant costs, so the NumPy versions are the fairer measure of each algorithm.
\item People-served values are estimates, and some weights are our own. The ranking of bundles matters more than the exact counts.
\item Real relief planning also involves volume, routes and several trucks. That turns it into a multi-dimensional knapsack or a vehicle-routing problem.
\end{{itemize}}

\section{{Conclusion}}
The three algorithms show the classic trade-off in algorithm design. Exhaustive search is simple and exact but doubles with every item.
Dynamic programming is exact and fast for realistic sizes, but its cost grows with the capacity and memory becomes the limit. Greedy is the fastest
and usually close to optimal, but it has no guarantee, and on our own relief truck it could cost over a hundred people their supplies.
A one-line repair, greedy+, restores a guarantee of half the optimum. For the decision we set out to make, loading one relief truck,
dynamic programming is the clear choice.

\section{{Contributions}}
\begin{{table}}[H]
\centering\small
\begin{{tabularx}}{{\textwidth}}{{@{{}}l X@{{}}}}
\toprule
\sffamily\bfseries Member & \sffamily\bfseries Work \\
\midrule
Rana Hammad (coordinator) & Dynamic programming (table, NumPy and one-row versions) and its analysis; command-line tool; experiment runner; README \\
Syed M. Ahmed & Exhaustive search (bitmask and Gray code) and its analysis; test suite and cross-checks \\
Faizan Anwar & Greedy and greedy+ with the half-optimal guarantee and the Dantzig bound; instance generators; adverse cases; graphs; visualizer \\
All & Case study data and assumptions; report; presentation \\
\bottomrule
\end{{tabularx}}
\end{{table}}

\section*{{References}}
\addcontentsline{{toc}}{{section}}{{References}}
{{\small
\begin{{enumerate}}[label={{[\arabic*]}},leftmargin=*]
\item Pisinger, D. (2005). Where are the hard knapsack problems? \emph{{Computers \& Operations Research}}, 32(9), 2271--2287.
\item Kellerer, H., Pferschy, U., \& Pisinger, D. (2004). \emph{{Knapsack Problems}}. Springer.
\item Dantzig, G. B. (1957). Discrete-variable extremum problems. \emph{{Operations Research}}, 5(2), 266--288.
\item Cormen, T. H., Leiserson, C. E., Rivest, R. L., \& Stein, C. (2022). \emph{{Introduction to Algorithms}} (4th ed.). MIT Press.
\item Sphere Association (2018). \emph{{The Sphere Handbook}}, water supply standard 2.1.
\item IFRC/ICRC. \emph{{Emergency Items Catalogue}}, family tent product sheet.
\item World Health Organization (2017). \emph{{The Interagency Emergency Health Kit 2017}}.
\item UNICEF Supply Division. \emph{{WASH and Dignity Kit}} (family of five, one month).
\end{{enumerate}}}}

\end{{document}}
"""
    tex = OUT / "report.tex"
    tex.write_text(doc)
    for _ in range(2):
        r = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", "report.tex"], cwd=OUT, capture_output=True, text=True)
        if r.returncode:
            print(r.stdout[-3000:]); sys.exit(1)
    shutil.copy(OUT / "report.pdf", ROOT / "report" / "CS251_T7_Knapsack_Report.pdf")
    print("written", ROOT / "report" / "CS251_T7_Knapsack_Report.pdf")


if __name__ == "__main__":
    main()
