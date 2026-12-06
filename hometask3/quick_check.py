import random
from maxflow import build_graph, run_config, CONFIGS
from reference_dinic import dinic


def random_graph(n, m, rng, cmax):
    seen = set()
    edges = []
    while len(edges) < m:
        u = rng.randrange(n)
        v = rng.randrange(n)
        if u != v and (u, v) not in seen:
            seen.add((u, v))
            edges.append((u, v, rng.randint(1, cmax)))
    return edges


def main():
    rng = random.Random(1)
    bad = 0
    for trial in range(300):
        n = rng.randint(2, 30)
        m = rng.randint(1, min(n * (n - 1), 90))
        edges = random_graph(n, m, rng, rng.choice([1, 5, 1000]))
        g = build_graph(n, edges)
        s, t = rng.sample(range(n), 2)
        want = dinic(g, s, t)
        for name in CONFIGS:
            got = run_config(g, s, t, name)["flow"]
            if got != want:
                bad += 1
                print("MISMATCH", trial, name, got, want)
    print("done, mismatches:", bad)


if __name__ == "__main__":
    main()
