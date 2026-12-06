from collections import deque


def dinic(g, s, t):
    n = g.n
    start = g.start
    to = g.to
    rev = g.rev
    cap = g.cap[:]
    flow = 0
    while True:
        level = [-1] * n
        level[s] = 0
        q = deque([s])
        while q:
            u = q.popleft()
            for e in range(start[u], start[u + 1]):
                v = to[e]
                if cap[e] > 0 and level[v] < 0:
                    level[v] = level[u] + 1
                    q.append(v)
        if level[t] < 0:
            return flow
        it = start[:n]
        while True:
            path = []
            u = s
            while u != t:
                advanced = False
                while it[u] < start[u + 1]:
                    e = it[u]
                    v = to[e]
                    if cap[e] > 0 and level[v] == level[u] + 1:
                        path.append(e)
                        u = v
                        advanced = True
                        break
                    it[u] += 1
                if not advanced:
                    if not path:
                        break
                    level[u] = -1
                    e = path.pop()
                    u = to[rev[e]]
                    it[u] += 1
            if u != t:
                break
            d = min(cap[e] for e in path)
            for e in path:
                cap[e] -= d
                cap[rev[e]] += d
            flow += d
