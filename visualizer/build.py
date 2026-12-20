"""Bakes the measured results into the visualizer: visualizer/index.html (one self-contained file)."""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "results"


def constants():
    """Nanoseconds per unit of work, from the medians measured by the experiment runner."""
    e1 = pd.read_csv(R / "e1_exhaustive.csv").groupby(["algorithm", "n"]).ms.median().unstack(0)
    big = e1.index.max()
    k = {"exhaustive": e1.loc[big, "exhaustive"] * 1e6 / (big * 2 ** big),
         "exhaustive_gray": e1.loc[big, "exhaustive_gray"] * 1e6 / (2 ** big)}
    e3 = pd.read_csv(R / "e3_dp.csv")
    for a in ["dp_table", "dp_numpy"]:
        sub = e3[e3.algorithm == a]
        row = sub.loc[sub.cells.idxmax()]
        k["dp" if a == "dp_table" else a] = float(sub[sub.cells == row.cells].ms.median() * 1e6 / row.cells)
    e2 = pd.read_csv(R / "e2_greedy.csv").groupby("n").ms.median()
    n = e2.index.max()
    import math
    k["greedy"] = float(e2.loc[n] * 1e6 / (n * math.log2(n)))
    return k


def font_css():
    """The three free fonts, embedded so the page works offline."""
    import base64
    F = ROOT / "assets" / "fonts"
    b = lambda f: base64.b64encode((F / f).read_bytes()).decode()
    css = "".join(f'@font-face{{font-family:"Clash Display";font-weight:{w};font-display:swap;src:url(data:font/woff2;base64,{b(f"ClashDisplay-{w}.woff2")}) format("woff2")}}' for w in (400, 500, 600))
    css += f'@font-face{{font-family:"Inter Tight";font-weight:100 900;font-display:swap;src:url(data:font/woff2;base64,{b("InterTight-var.woff2")}) format("woff2")}}'
    css += f'@font-face{{font-family:"Geist Mono";font-weight:100 900;font-display:swap;src:url(data:font/woff2;base64,{b("GeistMono-var.woff2")}) format("woff2")}}'
    return css


def main():
    truck = json.loads((ROOT / "data" / "relief_truck.json").read_text())
    sweep = pd.read_csv(R / "e7_truck_sweep.csv").rename(columns={"lost_people": "lost"})
    gap = pd.read_csv(R / "e5_gap.csv").groupby(["family", "n"]).gap.agg(["median", "max"]).reset_index()
    data = {"truck": {k: truck[k] for k in ["weights", "values", "labels", "capacity"]},
            "sweep": sweep[["W", "opt", "greedy", "lost"]].to_dict("records"),
            "gaps": gap.to_dict("records"), "constants": constants()}
    (ROOT / "app" / "src" / "data.json").write_text(json.dumps(data))
    html = (ROOT / "visualizer" / "template.html").read_text().replace("/*__DATA__*/", json.dumps(data)).replace("/*__FONTS__*/", font_css())
    (ROOT / "visualizer" / "legacy.html").write_text(html)
    print("app/src/data.json and visualizer/legacy.html written", {k: round(v, 3) for k, v in data["constants"].items()})


if __name__ == "__main__":
    main()
