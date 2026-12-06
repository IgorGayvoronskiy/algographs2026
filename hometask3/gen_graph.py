import argparse
import json
import os
import random

from maxflow import build_graph
from reference_dinic import dinic


def generate_trap(n, seed=0, cmax=10**6):
    rng = random.Random(seed)
    s, t = 0, n - 1
    good_n = max(6, n // 10)
    good = list(range(1, good_n + 1))
    trap = list(range(good_n + 1, n - 1))
    edges = {}

    def add(u, v):
        if u != v and (u, v) not in edges:
            edges[(u, v)] = rng.randint(1, cmax)

    width = 4
    layers = [good[i:i + width] for i in range(0, len(good), width)]
    for v in layers[0]:
        add(s, v)
    for a, b in zip(layers, layers[1:]):
        for u in a:
            for v in rng.sample(b, min(2, len(b))):
                add(u, v)
    for u in layers[-1]:
        add(u, t)

    for v in trap:
        for w in rng.sample(trap, 4):
            add(v, w)
    for v in rng.sample(trap, max(4, len(trap) // 50)):
        edges[(s, v)] = cmax
    for u in good:
        for w in rng.sample(trap, 2):
            add(u, w)
    return [(u, v, c) for (u, v), c in edges.items()], s, t


def write_graph(path, n, edges, s, t):
    with open(path, "w") as f:
        f.write("%d %d %d %d\n" % (n, len(edges), s, t))
        for u, v, c in edges:
            f.write("%d %d %d\n" % (u, v, c))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="custom_tests")
    ap.add_argument("--sizes", type=int, nargs="+", default=[128, 256, 512, 1024, 2048, 4096, 8192])
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    folder = os.path.join(args.out, "trap")
    os.makedirs(folder, exist_ok=True)
    answers = []
    for n in args.sizes:
        edges, s, t = generate_trap(n, args.seed)
        rel = "trap/n%d.txt" % n
        write_graph(os.path.join(args.out, rel), n, edges, s, t)
        value = dinic(build_graph(n, edges), s, t)
        answers.append({"path": rel, "family": "trap", "n": n, "m": len(edges), "seed": args.seed, "max_flow": value})
        print(rel, n, len(edges), value)
    with open(os.path.join(args.out, "answers.json"), "w") as f:
        json.dump(answers, f, indent=2)


if __name__ == "__main__":
    main()
