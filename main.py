"""32 road networks: multi-source Dijkstra, packed edges and heap entries.

Reads the single /input/<id>.in file, writes /output/<id>.out with one
"<reachable> <distance sum>" line per map. Parsing uses the C JSON scanner
(_json.make_scanner) over the input with spaces/newlines turned into commas,
which is roughly twice as fast as map(int, data.split()) and avoids importing
the pure-Python json/heapq modules (only their C cores are loaded).
"""

import os
from _heapq import heappop, heappush
from _json import make_scanner


class _ScannerContext:
    # Attributes the C scanner reads; mirrors json.JSONDecoder defaults.
    object_hook = None
    parse_float = float
    parse_int = int
    parse_constant = None
    strict = True
    object_pairs_hook = None
    memo = {}


_SCAN = make_scanner(_ScannerContext())
_TO_COMMA = bytes.maketrans(b" \n", b",,")


def solve(data):
    a = _SCAN("[" + data.translate(_TO_COMMA).decode()[:-1] + "]", 0)[0]
    out = []
    p = 1
    push = heappush
    pop = heappop
    inf = 1 << 62
    for _ in range(a[0]):
        n, m, s = a[p], a[p + 1], a[p + 2]
        p += 3
        hubs = a[p:p + s]
        p += s
        end = p + 3 * m
        us = a[p:end:3]
        vs = a[p + 1:end:3]
        ws = a[p + 2:end:3]
        p = end
        # Edge packed as (w << 13) | v; v < 5000 < 8192. Benchmarked faster
        # than (v << 20) | w on chains/grids/zero-weight maps.
        if m > n * n:
            # Dense map: many parallel roads. Collapse to the cheapest road
            # per ordered pair through a flat matrix (n < 159 here because
            # m <= 25000), so Dijkstra relaxes each pair once.
            mat = [inf] * (n * n)
            for u, v, w in zip(us, vs, ws):
                idx = u * n + v
                if w < mat[idx]:
                    mat[idx] = w
            adj = [[(w << 13) | v for v, w in enumerate(mat[u * n:(u + 1) * n])
                    if w < inf] for u in range(n)]
        else:
            adj = [[] for _ in range(n)]
            for u, v, w in zip(us, vs, ws):
                adj[u].append((w << 13) | v)
        dist = [inf] * n
        count = 0
        total = 0
        wmax = max(ws) if m else 0
        if wmax <= 128 and wmax * n <= 30000:
            # Dial's algorithm with a circular bucket array: pending
            # distances span at most wmax, so wmax + 1 buckets suffice.
            # The wmax*n bound caps the empty-bucket scan on long chains.
            mod = wmax + 1
            buckets = [[] for _ in range(mod)]
            for h in hubs:
                dist[h] = 0
                buckets[0].append(h)
            cur = 0
            pending = len(hubs)
            while pending:
                bucket = buckets[cur % mod]
                while bucket:
                    u = bucket.pop()
                    pending -= 1
                    if dist[u] != cur:
                        continue
                    count += 1
                    total += cur
                    if count == n:
                        pending = 0
                        bucket.clear()
                        break
                    for e2 in adj[u]:
                        nd = cur + (e2 >> 13)
                        v = e2 & 8191
                        if nd < dist[v]:
                            dist[v] = nd
                            buckets[nd % mod].append(v)
                            pending += 1
                cur += 1
        else:
            heap = []
            for h in hubs:
                dist[h] = 0
                heap.append(h)  # packed heap entry: (distance << 13) | node
            while heap:
                e = pop(heap)
                u = e & 8191
                d = e >> 13
                if d != dist[u]:
                    continue
                count += 1
                total += d
                if count == n:
                    break
                for e2 in adj[u]:
                    nd = d + (e2 >> 13)
                    v = e2 & 8191
                    if nd < dist[v]:
                        dist[v] = nd
                        push(heap, (nd << 13) | v)
        out.append(f"{count} {total}")
    return "\n".join(out) + "\n"


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    result = solve(data)
    with open("/output/" + name[:-3] + ".out", "w") as f:
        f.write(result)


main()
