import argparse
import json
import os
import sys
import time

from maxflow import read_graph, run_config, CONFIGS


def load_done(path):
    done = {}
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                line = line.strip()
                if line:
                    r = json.loads(line)
                    done[(r["file"], r["config"])] = r
    return done


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tests", default="hometask3/tests")
    ap.add_argument("--out", default="results/results.jsonl")
    ap.add_argument("--timeout", type=float, default=60.0)
    ap.add_argument("--family", nargs="*", default=None)
    ap.add_argument("--configs", nargs="*", default=list(CONFIGS))
    ap.add_argument("--max-wall", type=float, default=None)
    args = ap.parse_args()

    with open(os.path.join(args.tests, "answers.json")) as f:
        answers = json.load(f)
    answers.sort(key=lambda a: (a["family"], a["n"]))
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    done = load_done(args.out)
    wall0 = time.time()
    failed = []
    finished_all = True

    families = []
    for a in answers:
        if a["family"] not in families:
            families.append(a["family"])
    if args.family:
        families = [x for x in families if x in args.family]

    with open(args.out, "a") as out:
        for fam in families:
            rows = [a for a in answers if a["family"] == fam]
            dead = {}
            for a in rows:
                path = os.path.join(args.tests, a["path"])
                graph = None
                for name in args.configs:
                    key = (a["path"], name)
                    if key in done:
                        if done[key]["timeout"]:
                            dead[name] = True
                        continue
                    if args.max_wall is not None and time.time() - wall0 > args.max_wall:
                        finished_all = False
                        continue
                    rec = {
                        "family": fam,
                        "file": a["path"],
                        "config": name,
                        "n": None,
                        "m": a["m"],
                        "expected": a["max_flow"],
                    }
                    if dead.get(name):
                        rec.update(timeout=True, skipped=True, flow=None, ok=None, time_ms=None,
                                   pushes=None, relabels=None, global_relabels=None, gap_events=None)
                    else:
                        if graph is None:
                            graph, s, t = read_graph(path)
                        res = run_config(graph, s, t, name, time_limit=args.timeout)
                        rec.update(res)
                        rec["skipped"] = False
                        rec["ok"] = None if res["timeout"] else res["flow"] == a["max_flow"]
                        if res["timeout"]:
                            dead[name] = True
                        if rec["ok"] is False:
                            failed.append(key)
                    rec["n"] = a["n"]
                    out.write(json.dumps(rec) + "\n")
                    out.flush()
                    done[key] = rec
                    print(fam, a["path"], name,
                          "TIMEOUT" if rec["timeout"] else "%.1f ms" % rec["time_ms"],
                          "ok" if rec["ok"] else ("-" if rec["ok"] is None else "WRONG"), flush=True)
    if failed:
        print("WRONG ANSWERS:", failed)
        sys.exit(1)
    print("COMPLETE" if finished_all else "PARTIAL")


if __name__ == "__main__":
    main()
