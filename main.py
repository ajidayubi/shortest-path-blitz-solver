#!/usr/bin/env python3
"""Exact single-source shortest paths for large sparse directed graphs.

Grading contract (make.fun rules): the case is the only file in /input,
named <id>.in, and answers go to /output/<id>.out; stdin is closed and
stdout is not read. A stdin/stdout fallback remains for local runs.

Input: "N M Q", then M lines "u v w" (directed edge, 0 <= w <= 10**12),
then Q lines "s t". Output: Q lines, the exact least total weight from
s to t, or -1 when t is unreachable. Path totals can pass 2**53, so all
arithmetic stays in exact Python integers.

Method, chosen for least CPU time at the stated bounds (N <= 25,000,
M <= 60,000, Q <= 50,000, total reach over distinct sources <= 160,000):

* Parse every integer in C with map(int, data.split()).
* Store each edge packed into one int, (w << 15) | v, in a per-node
  list; node ids fit in 15 bits because N <= 25,000 < 32,768.
* Group queries by source, then by target with their output indexes,
  so repeated pairs share one search and one rendered answer string.
* Run one Dijkstra per distinct source (never per query), with heap
  keys packed as (dist << 15) | node so the C heap compares plain
  ints. A search stops as soon as every distinct target it owes has
  been settled, and a touched list resets the shared distance array
  in time proportional to the reach instead of N per source.
* When every edge weight is at most 64 and the graph is dense enough
  that distances stay short (M >= 2N, the many-ties shape), a
  circular-bucket Dial search replaces the heap: bucket (dist mod
  (max_w + 1)) is a plain list used as a stack, which is exact
  because queued distances always lie within [cur, cur + max_w].
  A cheap sample of the weights decides whether the full max scan
  is worth running at all.
"""

import os
import sys
from heapq import heappop, heappush

INF = 1 << 62


def solve(data):
    nums = list(map(int, data.split()))
    n, m, q = nums[0], nums[1], nums[2]
    adj = [[] for _ in range(n)]
    end = 3 + 3 * m
    i = 3
    while i < end:
        adj[nums[i]].append((nums[i + 2] << 15) | nums[i + 1])
        i += 3

    groups = {}
    for idx in range(q):
        s = nums[end + 2 * idx]
        t = nums[end + 2 * idx + 1]
        g = groups.get(s)
        if g is None:
            groups[s] = g = {}
        lst = g.get(t)
        if lst is None:
            g[t] = [idx]
        else:
            lst.append(idx)

    # Dial is only a win for tiny weights on a dense-enough graph;
    # sample first so large-weight cases skip the full scan.
    dial_size = 0
    if m >= 2 * n and m:
        if max(nums[5:min(end, 6005):3]) <= 64:
            max_w = max(nums[5:end:3])
            if max_w <= 64:
                dial_size = max_w + 1

    ans = [""] * q
    dist = [INF] * n
    pop, push = heappop, heappush
    for s, targets in groups.items():
        remaining = set(targets)
        touched = [s]
        dist[s] = 0
        if dial_size:
            buckets = [[] for _ in range(dial_size)]
            buckets[0].append(s)
            cur = 0
            bi = 0  # cur % dial_size, advanced incrementally
            pending = 1
            while pending:
                bucket = buckets[bi]
                if not bucket:
                    cur += 1
                    bi += 1
                    if bi == dial_size:
                        bi = 0
                    continue
                u = bucket.pop()
                pending -= 1
                if dist[u] != cur:
                    continue
                if u in remaining:
                    remaining.discard(u)
                    if not remaining:
                        break
                for e in adj[u]:
                    v = e & 32767
                    nd = cur + (e >> 15)
                    if nd < dist[v]:
                        if dist[v] == INF:
                            touched.append(v)
                        dist[v] = nd
                        buckets[nd % dial_size].append(v)
                        pending += 1
        else:
            heap = [s]
            while heap:
                key = pop(heap)
                u = key & 32767
                d = key >> 15
                if d != dist[u]:
                    continue
                if u in remaining:
                    remaining.discard(u)
                    if not remaining:
                        break
                for e in adj[u]:
                    v = e & 32767
                    nd = d + (e >> 15)
                    if nd < dist[v]:
                        if dist[v] == INF:
                            touched.append(v)
                        dist[v] = nd
                        push(heap, (nd << 15) | v)
        for t, idxs in targets.items():
            a = dist[t]
            txt = "-1" if a == INF else str(a)
            for idx in idxs:
                ans[idx] = txt
        for v in touched:
            dist[v] = INF
    return ("\n".join(ans) + "\n").encode()


def main():
    argv = sys.argv
    if len(argv) == 3 and argv[1].endswith(".in"):
        with open(argv[1], "rb") as fh:
            out = solve(fh.read())
        with open(argv[2], "wb") as fh:
            fh.write(out)
        return
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    case = None
    for name in names:
        if name.endswith(".in"):
            case = name
            break
    if case is None:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))
        return
    with open("/input/" + case, "rb") as fh:
        out = solve(fh.read())
    os.makedirs("/output", exist_ok=True)
    fd = os.open("/output/" + case[:-3] + ".out",
                 os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        view = memoryview(out)
        while view:
            view = view[os.write(fd, view):]
    finally:
        os.close(fd)
    os._exit(0)


if __name__ == "__main__":
    main()
