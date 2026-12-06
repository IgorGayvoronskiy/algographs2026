import time


class Graph:
    __slots__ = ("n", "start", "to", "rev", "cap")

    def __init__(self, n, start, to, rev, cap):
        self.n = n
        self.start = start
        self.to = to
        self.rev = rev
        self.cap = cap


def build_graph(n, edges):
    deg = [0] * (n + 1)
    for u, v, c in edges:
        deg[u + 1] += 1
        deg[v + 1] += 1
    for i in range(n):
        deg[i + 1] += deg[i]
    start = deg
    pos = start[:n]
    total = start[n]
    to = [0] * total
    rev = [0] * total
    cap = [0] * total
    for u, v, c in edges:
        a = pos[u]
        pos[u] = a + 1
        b = pos[v]
        pos[v] = b + 1
        to[a] = v
        cap[a] = c
        to[b] = u
        rev[a] = b
        rev[b] = a
    return Graph(n, start, to, rev, cap)


def read_graph(path):
    with open(path) as f:
        n, m, s, t = map(int, f.readline().split())
        edges = []
        for line in f:
            parts = line.split()
            if len(parts) == 3:
                edges.append((int(parts[0]), int(parts[1]), int(parts[2])))
    return build_graph(n, edges), s, t


def max_flow(g, s, t, gap=False, glob=False, highest=False, time_limit=None):
    t_begin = time.perf_counter()
    deadline = None if time_limit is None else t_begin + time_limit
    n = g.n
    start = g.start
    to = g.to
    rev = g.rev
    cap = g.cap[:]
    h = [0] * n
    ex = [0] * n
    cur = start[:n]
    cnt = [0] * (n + 1) if gap else None
    members = [set() for _ in range(n + 1)] if gap else None
    act = [[] for _ in range(n + 1)] if highest else None
    stack = []
    pushes = 0
    relabels = 0
    n_global = 0
    n_gap = 0

    def global_relabel():
        h[:] = [n] * n
        h[t] = 0
        q = [t]
        qi = 0
        while qi < len(q):
            v = q[qi]
            qi += 1
            hv = h[v] + 1
            for e in range(start[v], start[v + 1]):
                u = to[e]
                if h[u] == n and u != s and cap[rev[e]] > 0:
                    h[u] = hv
                    q.append(u)
        cur[:] = start[:n]
        top_all = 0
        if gap:
            cnt[:] = [0] * (n + 1)
            for bucket in members:
                if bucket:
                    bucket.clear()
            for v in q:
                hv = h[v]
                cnt[hv] += 1
                members[hv].add(v)
            top_all = h[q[-1]]
        top_active = -1
        if highest:
            for bucket in act:
                if bucket:
                    bucket.clear()
            for v in q:
                if v != t and ex[v] > 0:
                    hv = h[v]
                    act[hv].append(v)
                    if hv > top_active:
                        top_active = hv
        else:
            stack[:] = [v for v in q if v != t and ex[v] > 0]
        return top_all, top_active

    h[s] = n
    for e in range(start[s], start[s + 1]):
        c = cap[e]
        if c > 0:
            cap[e] = 0
            cap[rev[e]] += c
            ex[to[e]] += c
            ex[s] -= c
            pushes += 1

    hi = -1
    mh = 0
    if glob:
        mh, hi = global_relabel()
    else:
        if gap:
            for v in range(n):
                if v != s:
                    members[0].add(v)
            cnt[0] = n - 1
        for v in range(n):
            if v != s and v != t and ex[v] > 0:
                if highest:
                    act[0].append(v)
                    hi = 0
                else:
                    stack.append(v)

    it = 0
    since = 0
    while True:
        if glob and since >= n:
            since = 0
            n_global += 1
            mh, top = global_relabel()
            if highest:
                hi = top
        if highest:
            while hi >= 0 and not act[hi]:
                hi -= 1
            if hi < 0:
                break
            u = act[hi].pop()
            if h[u] != hi:
                continue
        else:
            if not stack:
                break
            u = stack.pop()
        hu = h[u]
        if hu >= n:
            continue
        it += 1
        if deadline is not None and (it & 255) == 0 and time.perf_counter() > deadline:
            return {
                "flow": None,
                "timeout": True,
                "time_ms": (time.perf_counter() - t_begin) * 1000.0,
                "pushes": pushes,
                "relabels": relabels,
                "global_relabels": n_global,
                "gap_events": n_gap,
            }
        eu = ex[u]
        e = cur[u]
        end = start[u + 1]
        while True:
            if e == end:
                relabels += 1
                since += 1
                mn = n
                for k in range(start[u], end):
                    if cap[k] > 0:
                        hv = h[to[k]]
                        if hv < mn:
                            mn = hv
                new = mn + 1
                if new > n:
                    new = n
                old = hu
                h[u] = new
                hu = new
                e = start[u]
                if gap:
                    cnt[old] -= 1
                    members[old].discard(u)
                    if new < n:
                        cnt[new] += 1
                        members[new].add(u)
                        if new > mh:
                            mh = new
                    if cnt[old] == 0:
                        n_gap += 1
                        for k in range(old + 1, mh + 1):
                            mk = members[k]
                            if mk:
                                for w in mk:
                                    h[w] = n
                                mk.clear()
                            cnt[k] = 0
                        mh = old - 1
                        hu = h[u]
                if hu >= n:
                    break
            else:
                if cap[e] > 0:
                    v = to[e]
                    if h[v] == hu - 1:
                        c = cap[e]
                        d = eu if eu < c else c
                        cap[e] = c - d
                        cap[rev[e]] += d
                        eu -= d
                        if ex[v] == 0 and v != t:
                            if highest:
                                act[hu - 1].append(v)
                                if hu - 1 > hi:
                                    hi = hu - 1
                            else:
                                stack.append(v)
                        ex[v] += d
                        pushes += 1
                        if eu == 0:
                            break
                e += 1
        ex[u] = eu
        cur[u] = e if e < end else start[u]
    return {
        "flow": ex[t],
        "timeout": False,
        "time_ms": (time.perf_counter() - t_begin) * 1000.0,
        "pushes": pushes,
        "relabels": relabels,
        "global_relabels": n_global,
        "gap_events": n_gap,
    }


CONFIGS = {
    "none": (False, False, False),
    "gap": (True, False, False),
    "global": (False, True, False),
    "gap+global": (True, True, False),
    "hl": (False, False, True),
    "hl+gap": (True, False, True),
    "hl+global": (False, True, True),
    "hl+gap+global": (True, True, True),
}


def run_config(g, s, t, name, time_limit=None):
    gap, glob, highest = CONFIGS[name]
    return max_flow(g, s, t, gap=gap, glob=glob, highest=highest, time_limit=time_limit)
