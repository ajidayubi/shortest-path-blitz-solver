"""Exact shortest-path solver for Shortest Path Blitz (make.fun).

Reads one case from /input/<id>.in and writes answers to /output/<id>.out
(stdin/stdout fallback for local runs). Input: N M Q, then M directed edges
u v w (0 <= w <= 10^12), then Q queries s t. Output: exact least total
weight per query, or -1 when unreachable; integer arithmetic throughout.

Method: C-scanner integer parsing for large inputs, edges packed into
single ints (weight in the high bits, target node in the low 15 bits),
queries grouped by source, one Dijkstra per distinct source with packed
heap keys and early stop once every owed target is settled, a circular
Dial bucket queue when every weight is tiny, and distance arrays either
fresh per source or reset through a touched list when there are many
sources on a large graph.
"""

from heapq import heappop, heappush
from os import listdir
from sys import stdin, stdout

_TAB = bytes.maketrans(b" \n\t\r", b",,,,")


def _parse(data):
    if len(data) > 8192:
        # The stdlib JSON C scanner turns the whole case into a list of
        # ints faster than split+map; spaces/newlines become commas.
        import _json

        class _Ctx:
            pass

        ctx = _Ctx()
        ctx.object_hook = None
        ctx.object_pairs_hook = None
        ctx.parse_int = int
        ctx.parse_float = float
        ctx.parse_constant = lambda x: 0
        ctx.strict = True
        ctx.memo = {}
        scan = _json.make_scanner(ctx)
        tail = "0]" if data[-1:] in b" \n\t\r" else ",0]"
        return scan("[" + data.translate(_TAB).decode() + tail, 0)[0]
    return list(map(int, data.split()))


def solve(data):
    nums = _parse(data)
    n, m, q = nums[0], nums[1], nums[2]
    e = 3 + 3 * m
    us = nums[3:e:3]
    vs = nums[4:e:3]
    ws = nums[5:e:3]
    adj = [[] for _ in range(n)]
    # Self-loops need no filter: with w >= 0 they never improve a distance.
    [adj[u].append((w << 15) | v) for u, v, w in zip(us, vs, ws)]
    # Exact max weight only matters for the Dial decision; sample first.
    max_w = max(ws) if ws and max(ws[::64]) <= 128 else 129
    groups = {}
    for i, (s, t) in enumerate(zip(nums[e:e + 2 * q:2], nums[e + 1:e + 2 * q:2])):
        g = groups.get(s)
        if g is None:
            groups[s] = g = ([], [])
        g[0].append(t)
        g[1].append(i)
    ans = [0] * q
    inf = 1 << 62
    dial = 0 < max_w <= 128 and n * max_w <= 2000000
    fresh = n * len(groups) <= 250000
    dist = [inf] * n
    for s, (ts, idxs) in groups.items():
        if fresh:
            dist = [inf] * n
            touched = None
        else:
            touched = [s]
        dist[s] = 0
        state = bytearray(n)  # 0 unseen, 1 owed target, +2 once settled
        need = 0
        for t in ts:
            if not state[t]:
                state[t] = 1
                need += 1
        if dial:
            width = max_w + 1
            buckets = [[] for _ in range(width)]
            buckets[0].append(s)
            queued = 1
            cur = 0
            while queued:
                bucket = buckets[cur % width]
                if not bucket:
                    cur += 1
                    continue
                u = bucket.pop()
                queued -= 1
                x = state[u]
                if x >= 2 or dist[u] != cur:
                    continue
                state[u] = x + 2
                if x:
                    need -= 1
                    if need == 0:
                        break
                for ed in adj[u]:
                    v = ed & 32767
                    nd = cur + (ed >> 15)
                    if nd < dist[v]:
                        if touched is not None and dist[v] == inf:
                            touched.append(v)
                        dist[v] = nd
                        buckets[nd % width].append(v)
                        queued += 1
        else:
            heap = [s]
            try:
                while True:
                    key = heappop(heap)
                    u = key & 32767
                    x = state[u]
                    if x >= 2:
                        continue
                    state[u] = x + 2
                    if x:
                        need -= 1
                        if need == 0:
                            break
                    d = key >> 15
                    for ed in adj[u]:
                        v = ed & 32767
                        nd = d + (ed >> 15)
                        if nd < dist[v]:
                            if touched is not None and dist[v] == inf:
                                touched.append(v)
                            dist[v] = nd
                            heappush(heap, (nd << 15) | v)
            except IndexError:
                pass
        for t, i in zip(ts, idxs):
            dv = dist[t]
            ans[i] = dv if dv != inf else -1
        if touched is not None:
            for x in touched:
                dist[x] = inf
    return "\n".join(map(str, ans)) + "\n"


def main():
    try:
        names = listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        out = solve(data)
        stem = name[:-3] if name.endswith(".in") else name
        with open("/output/" + stem + ".out", "w") as f:
            f.write(out)
    else:
        stdout.write(solve(stdin.buffer.read()))


if __name__ == "__main__":
    main()
