import re, base64, subprocess, sys
TPL = "/Users/nexxus/Projects/Documents/Zune/Templates/Zune-Document-Template.html"
style = re.findall(r"<style[^>]*>(.*?)</style>", open(TPL).read(), re.S)[0]
b64 = lambda p: base64.b64encode(open(p, "rb").read()).decode()
LOGO, WM = b64("nust_logo.png"), b64("nust_watermark.png")
FS = sys.argv[1] if len(sys.argv) > 1 else "8.7pt"

extra = f"""
@media print{{
  @page{{ size:A4; margin:11mm 14mm 10mm; }}
  body{{font-size:{FS};line-height:1.4;}}
  .watermark img{{width:95mm;opacity:.07;transform:none;}}
}}
.letterhead{{align-items:center;}}
.lh-left img{{width:40px;height:40px;border-radius:0;}}
.lh-org{{font-family:var(--rm);font-weight:700;font-size:.82rem;letter-spacing:.12em;text-transform:uppercase;line-height:1.25;}}
.lh-org span{{display:block;font-weight:400;letter-spacing:.06em;font-size:.72rem;color:var(--dim);text-transform:none;}}
.lh-right{{font-family:var(--tt);font-size:.66rem;letter-spacing:.12em;text-transform:uppercase;color:var(--faint);text-align:right;line-height:1.5;}}
.doctitle{{font-size:1.06rem;margin:.85rem 0 .25rem;max-width:none;}}
.subtitle{{font-family:var(--rm);font-size:.86rem;color:var(--dim);margin:0 0 .35rem;text-indent:0;text-align:left;font-style:italic;}}
hr.rule{{margin:.6rem 0 .55rem;}}
table.prop{{font-size:1em;}}
table.prop td{{padding:.27rem .5rem .27rem 0;border-bottom:.5px solid var(--hair);text-align:justify;hyphens:auto;}}
table.prop td.f{{width:21mm;font-weight:700;text-transform:uppercase;letter-spacing:.04em;font-size:.82em;padding-top:.36rem;text-align:left;hyphens:none;}}
table.prop tr:first-child td{{border-top:1.1px solid var(--rule);}}
table.prop tbody tr:last-child td{{border-bottom:1.1px solid var(--rule);}}
table.prop td p{{margin:0;text-indent:0;}}
table.prop td p + p{{margin-top:.18rem;text-indent:0;}}
table.prop b{{font-weight:700;}}
.k{{font-family:var(--tt);font-size:.9em;letter-spacing:.01em;white-space:nowrap;hyphens:none;display:block;margin-top:.1rem;}}
@media print{{ table.prop{{break-inside:auto;}} table.prop tr{{break-inside:avoid;}} }}
.colophon{{margin-top:.45rem;padding-top:.3rem;}}
.colophon p{{font-size:.62rem;line-height:1.45;}}
"""

body = f"""
<div class="watermark" aria-hidden="true"><img src="data:image/png;base64,{WM}" alt=""></div>
<main class="sheet">
<div class="letterhead">
  <div class="lh-left"><img src="data:image/png;base64,{LOGO}" alt="NUST">
    <div class="lh-org">NUST · SEECS<span>CS-251 Design and Analysis of Algorithms · BSCS-13C</span></div></div>
  <div class="lh-right">Semester Project Proposal<br>Topic T7 · Fall 2026</div>
</div>

<h1 class="doctitle">Filling the Relief Truck with 0/1 Knapsack</h1>
<p class="subtitle">Exhaustive search, dynamic programming and greedy, and when a fast answer is good enough</p>
<p class="docmeta">Week 11 proposal · Group __ · Topic T7 · Python 3.12</p>
<hr class="rule">

<table class="prop"><tbody>
<tr><td class="f">Group</td><td><b>Group __</b> · Muhammad Faizan Anwar (455259, coordinator) · Rana&nbsp;Hammad (475203) · Syed&nbsp;M.&nbsp;Ahmed (465025)</td></tr>
<tr><td class="f">Preferences</td><td>1st T__ · 2nd T__ · 3rd T__ (Week 10 form) &nbsp;&nbsp;<b>Allocated topic</b>&nbsp; T7 · 0/1 Knapsack</td></tr>

<tr><td class="f">Problem</td><td><b>Input</b> n items with integer weight w<sub>i</sub> &gt; 0 and value v<sub>i</sub> ≥ 0, and an integer capacity W. <b>Output</b> the subset S with the largest total value whose total weight stays within W, reported with its value and weight. Each item is taken whole or not at all. A result is <b>correct</b> if it is feasible and, for the exact methods, matches the true optimum. <b>Intended use</b> is to show when an exact answer is affordable and when a quick heuristic loses too much value to be trusted.</td></tr>

<tr><td class="f">Case study</td><td><b>Loading a flood-relief truck.</b> Inspired by the 2022 Sindh floods, one 2,000 kg truck chooses from about 30 relief items (ration packs, water-purification tablets, tents, hygiene kits, mosquito nets, first-aid kits, solar lanterns). Weights are based on typical relief-kit specifications and each value is a priority score, families served × urgency (1 to 3). The data is realistically constructed, not official NDMA data, and the scoring rule is written down so the CSV can be rebuilt. We <b>validate</b> by hand on a 6-item version and against exhaustive search on a 20-item subset, then interpret the chosen load, the priority greedy leaves behind, and how the plan changes at 1,500 kg.</td></tr>

<tr><td class="f">Algorithms</td><td><b>Exhaustive search</b> checks all 2<sup>n</sup> subsets with a bitmask, O(n·2<sup>n</sup>) time and O(n) space, only up to n ≈ 25. <b>Dynamic programming</b> fills K[i][c] = max(K[i−1][c], v<sub>i</sub> + K[i−1][c−w<sub>i</sub>]) in a 2-D list and traces back the items, O(nW) time and space, which is <i>pseudo-polynomial</i> since it grows with the value of W, not the input length. <b>Greedy</b> sorts by value density v<sub>i</sub>/w<sub>i</sub> in O(n log n) and takes each item that fits, and we also report its best-single-item check, which guarantees at least half the optimum.</td></tr>

<tr><td class="f">Correctness plan</td><td>Exhaustive search is correct by definition, so it is our <b>reference oracle</b> for n ≤ 20. DP is proved by induction on i with the invariant that K[i][c] is the best value from the first i items at capacity c. For greedy we prove feasibility, show the counterexample where a small high-density item blocks a valuable large one, and prove the half-optimum bound. <b>Tests</b> cover hand-checkable cases, boundaries (W = 0, nothing fits, all fit, equal densities, zero values) and 500 random instances where DP must equal exhaustive search. Each bound is tied to our code, the n × (W+1) loop, the 2<sup>n</sup> × n bitmask loop, and one sort plus one pass.</td></tr>

<tr><td class="f">Experiment plan</td><td><b>Families</b> from Pisinger (2005), uncorrelated, weakly, strongly and inverse strongly correlated, and subset-sum, with W at half the total weight. <b>Sizes</b> n = 5 to 24 for exhaustive search and 10 to 5,000 for DP and greedy, plus a sweep with n = 200 where W grows 10× per step up to 10<sup>6</sup> to expose the pseudo-polynomial cost. <b>Adverse cases</b> are the greedy trap, very large W for DP, and the point where exhaustive search hits its time limit. <b>Metrics</b> are the median of 7 timed repeats (generation excluded), peak memory, optimality gap (OPT − greedy) / OPT, and how often greedy is exactly optimal, all with seed 42.</td></tr>

<tr><td class="f">Tools</td><td>Python 3.12 with hand-written algorithms (no solver libraries), NumPy for instance generation only, pandas, Matplotlib and pytest, kept in a shared Git repository and run on a MacBook, then rechecked on Colab. Every run uses one command line, for example<span class="k">python run_algorithm.py --algorithm dp --input relief.csv</span></td></tr>

<tr><td class="f">Responsibilities</td><td><b>Muhammad Faizan Anwar</b> leads DP with traceback, correctness proofs, timing harness and README. <b>Rana&nbsp;Hammad</b> leads exhaustive search, the five instance generators and the pytest cross-checks. <b>Syed&nbsp;M.&nbsp;Ahmed</b> leads greedy and its checked version, the relief-truck data and validation, and the plots. All three write the report and presentation, and each can explain every algorithm in the viva.</td></tr>

<tr><td class="f">Risks</td><td><b>DP memory</b> when n·W is huge, so we cap the table near 5×10<sup>7</sup> cells and use a one-row value-only pass for the large-W sweep. <b>Exhaustive time</b> doubles per item, so runs stop at 60 s and we report where. <b>Timing noise</b> is handled with warm-up runs, medians and one quiet machine. <b>Subjective scores</b> are handled by stating the scoring rule and testing the plan's sensitivity to it.</td></tr>
</tbody></table>

<div class="colophon">
<p>Sources · Cormen et al., Introduction to Algorithms, 4th ed. (DP and greedy chapters) · Kleinberg and Tardos, Algorithm Design, §6.4 Subset Sums and Knapsack · D. Pisinger, "Where are the hard knapsack problems?", Computers &amp; Operations Research 32 (2005) · C. Jin, "0-1 Knapsack in Nearly Quadratic Time", STOC 2024 (background on current bounds) · CS-251 Semester Project Brief, Fall 2026</p>
</div>
</main>
"""

html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>CS-251 T7 Proposal</title><style>{style}{extra}</style></head><body>{body}</body></html>"""
open("CS251_T7_Knapsack_Proposal.html", "w").write(html)
subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu",
                "--no-pdf-header-footer", "--print-to-pdf=CS251_T7_Knapsack_Proposal.pdf",
                "CS251_T7_Knapsack_Proposal.html"], check=True, capture_output=True)
print(subprocess.run(["pdfinfo", "CS251_T7_Knapsack_Proposal.pdf"], capture_output=True, text=True).stdout.split("Pages:")[1].split("\n")[0].strip(), "page(s) at", FS)
