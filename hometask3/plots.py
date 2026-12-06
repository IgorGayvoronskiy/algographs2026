import json
import os
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ORDER = ["none", "gap", "global", "gap+global", "hl", "hl+gap", "hl+global", "hl+gap+global"]
LABELS = {
    "none": "без эвристик",
    "gap": "gap",
    "global": "global",
    "gap+global": "gap + global",
    "hl": "highest-label",
    "hl+gap": "highest-label + gap",
    "hl+global": "highest-label + global",
    "hl+gap+global": "highest-label + gap + global",
}
STYLE = {
    "none": ("#444444", "o", "-"),
    "gap": ("#1f77b4", "s", "-"),
    "global": ("#d62728", "^", "-"),
    "gap+global": ("#9467bd", "D", "-"),
    "hl": ("#7f7f7f", "v", "--"),
    "hl+gap": ("#17becf", "s", "--"),
    "hl+global": ("#ff7f0e", "^", "--"),
    "hl+gap+global": ("#2ca02c", "D", "--"),
}


def load(path):
    data = defaultdict(lambda: defaultdict(dict))
    with open(path) as f:
        for line in f:
            r = json.loads(line)
            data[r["family"]][r["config"]][r["n"]] = r
    return data


def draw_family(family, by_cfg, out_path, timeout_ms=60000.0):
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.3))
    titles = [("time_ms", "время работы, мс"), ("pushes", "число push"), ("relabels", "число relabel")]
    for ax, (key, title) in zip(axes, titles):
        for cfg in ORDER:
            pts = by_cfg.get(cfg, {})
            xs = sorted(pts)
            color, marker, ls = STYLE[cfg]
            fx = [x for x in xs if not pts[x]["timeout"]]
            fy = [max(pts[x][key], 0.01) if key == "time_ms" else pts[x][key] for x in fx]
            ax.plot(fx, fy, color=color, marker=marker, linestyle=ls, linewidth=1.5, markersize=5,
                    label=LABELS[cfg])
            if key == "time_ms":
                tx = [x for x in xs if pts[x]["timeout"]]
                if tx:
                    ax.plot(tx, [timeout_ms] * len(tx), color=color, marker="x", linestyle="none",
                            markersize=9, markeredgewidth=2)
        ax.set_xscale("log", base=2)
        ax.set_yscale("log")
        ax.set_xlabel("число вершин |V|")
        ax.set_title(title)
        ax.grid(True, which="both", alpha=0.3)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=4, fontsize=9, frameon=False)
    fig.suptitle(family + "  (крестик - запуск прерван по лимиту 1 мин)", fontsize=11)
    fig.tight_layout(rect=(0, 0.14, 1, 0.95))
    fig.savefig(out_path, dpi=130)
    plt.close(fig)


def draw_all(results_path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    data = load(results_path)
    paths = {}
    for family, by_cfg in data.items():
        p = os.path.join(out_dir, family + ".png")
        draw_family(family, by_cfg, p)
        paths[family] = p
    return paths


if __name__ == "__main__":
    import sys

    res = sys.argv[1] if len(sys.argv) > 1 else "results/results.jsonl"
    out = sys.argv[2] if len(sys.argv) > 2 else "plots"
    print(draw_all(res, out))
