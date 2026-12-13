"""Builds lab8/results/report.md (+ charts, + report.pdf) from the local optima written by ./optima.

Usage: python3 report.py [--results DIR] [--no-pdf]
"""
import argparse
import shutil
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent
INSTANCES = ("TSPA", "TSPB")
N = 200
GOOD = ROOT.parent / "lab6" / "results" / "best.txt"   # best ILS solutions = best method so far
CHROME = ["google-chrome", "chromium", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
CSS = """
@page { size: A4; margin: 15mm; }
body { font-family: sans-serif; font-size: 10.5pt; line-height: 1.4; }
table { border-collapse: collapse; margin: 8px 0; font-size: 9pt; }
th, td { border: 1px solid #999; padding: 3px 8px; text-align: left; }
img { max-width: 100%; }
pre, code { font-size: 8.5pt; white-space: pre-wrap; word-break: break-all; }
h1 { font-size: 18pt; } h2 { font-size: 14pt; } h3 { font-size: 11.5pt; }
"""
def to_pdf(text, results):
    chrome = next((c for c in CHROME if shutil.which(c) or Path(c).exists()), None)
    if chrome is None:
        print("no Chrome found, PDF skipped")
        return
    body = MarkdownIt("commonmark", {"html": True}).enable("table").render(text)
    html = results / "report.html"
    html.write_text(f"<!doctype html><meta charset='utf-8'><style>{CSS}</style>{body}")
    subprocess.run([chrome, "--headless", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer",
                    f"--print-to-pdf={results / 'report.pdf'}", html.as_uri()],
                   check=True, capture_output=True)
    html.unlink()
    print("wrote", results / "report.pdf")


def load_optima(path):
    rows = [list(map(int, l.split(";"))) for l in path.read_text().split()]
    return np.array([r[0] for r in rows]), np.array([r[1:] for r in rows])


def good_solution(inst):
    for line in GOOD.read_text().splitlines():
        i, m, val, *tour = line.split(";")
        if i == inst and m == "ILS":
            return int(val), np.array(list(map(int, tour)))


def nodes_matrix(tours):   # 1 where the node is selected
    X = np.zeros((len(tours), N), dtype=np.float32)
    for r, t in enumerate(tours):
        X[r, t] = 1
    return X


def edges_matrix(tours):   # 1 where the (undirected) edge is in the cycle
    X = np.zeros((len(tours), N * N), dtype=np.float32)
    for r, t in enumerate(tours):
        a, b = t, np.roll(t, -1)
        X[r, np.minimum(a, b) * N + np.maximum(a, b)] = 1
    return X


def similarities(vals, tours, good_tour):
    """measure -> version -> (mask of solutions used, similarity)"""
    best = int(np.argmin(vals))
    res = {}
    for measure, mat in (("common edges", edges_matrix), ("common nodes", nodes_matrix)):
        X = mat(tours)
        S = X @ X.T                                    # common edges / nodes of every pair
        k = len(tours)
        assert (S.diagonal() == tours.shape[1]).all()  # every solution has K edges and K nodes
        everyone = np.ones(k, dtype=bool)
        not_best = everyone.copy(); not_best[best] = False
        g = mat([good_tour])[0]
        res[measure] = {
            "average to all other local optima": (everyone, (S.sum(1) - S.diagonal()) / (k - 1)),
            "to the best of 1000 local optima": (not_best, S[best]),
            "to the best ILS solution": (everyone, X @ g),
        }
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=str(ROOT / "results"))
    ap.add_argument("--no-pdf", action="store_true")
    args = ap.parse_args()
    results = Path(args.results)
    rows, charts = [], []
    for inst in INSTANCES:
        vals, tours = load_optima(results / f"optima_{inst}.txt")
        gval, gtour = good_solution(inst)
        sims = similarities(vals, tours, gtour)
        fig, axes = plt.subplots(2, 3, figsize=(15, 9), constrained_layout=True)
        for r, (measure, versions) in enumerate(sims.items()):
            for c, (version, (mask, y)) in enumerate(versions.items()):
                x, y = vals[mask], y[mask]
                corr = np.corrcoef(x, y)[0, 1]
                rows.append((inst, measure, version, corr))
                ax = axes[r, c]
                ax.scatter(x, y, s=6, alpha=0.5)
                ax.set_title(f"{measure}, {version}\ncorrelation = {corr:.3f}", fontsize=10)
                ax.set_xlabel("objective function")
                ax.set_ylabel(("average " if c == 0 else "") + measure)
        fig.suptitle(f"{inst} - 1000 local optima (greedy LS), best of them {vals.min()}, "
                     f"best ILS solution {gval}", fontsize=13)
        fig.savefig(results / f"{inst}_similarity.png", dpi=90)
        plt.close(fig)
        charts.append(f"### {inst}\n\n![]({inst}_similarity.png)\n")

    table = ["| Instance | Similarity measure | Similarity | Correlation |", "|---|---|---|---|"]
    table += [f"| {i} | {m} | {v} | {c:.3f} |" for i, m, v, c in rows]
    text = ((ROOT / "report_template.md").read_text()
            .replace("{{CORR_TABLE}}", "\n".join(table))
            .replace("{{CHARTS}}", "\n".join(charts)))
    (results / "report.md").write_text(text)
    print("wrote", results / "report.md")
    print("\n".join(table))
    if not args.no_pdf:
        to_pdf(text, results)


if __name__ == "__main__":
    main()
