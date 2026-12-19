import os
import sys
from _heapq import heappop, heappush, heapify
from itertools import islice

INF = 1 << 62


def solve(data):
    # One C-level token stream: map(int, split) feeds zip(it, it, it)
    # triples straight into adjacency, so no intermediate int list
    # or strided slices are built. Edges pack as (head << 20) | w
    # (w <= 10^6 < 2^20) and heap entries as (dist << 13) | node
    # (N <= 5000 < 8192), so the hot loops compare and shift single
    # ints instead of allocating tuples. _heapq is imported
    # directly: compiling heapq.py each run costs milliseconds
    # that count against the timed CPU.
    it = map(int, data.split())
    try:
        total_maps = next(it)
    except StopIteration:
        return b""
    push = heappush
    pop = heappop
    lines = []
    for _ in range(total_maps):
        n = next(it)
        m = next(it)
        s = next(it)
        hubs = list(islice(it, s))
        if m == 0:
            lines.append(f"{s} 0")
            continue
        if s == n:
            for _ in islice(it, 3 * m):
                pass
            lines.append(f"{n} 0")
            continue
        adj = [[] for _ in range(n)]
        mw = 0
        for u, v, w in islice(zip(it, it, it), m):
            adj[u].append((v << 20) | w)
            if w > mw:
                mw = w
        dist = [INF] * n
        for h in hubs:
            dist[h] = 0
        if mw <= 31:
            # Bucket Dijkstra for narrow roads: a small heap holds
            # the distances whose bucket is non-empty, so each
            # relaxation is a list append instead of a heap push
            # and empty distance ranges cost nothing (no Dial scan
            # over cur). A stale bucket entry is one whose node
            # settled via a shorter push first, so the done flag
            # alone filters it. mw == 0 degenerates to a flood
            # fill in bucket 0. Wider maps keep the heap below.
            done = bytearray(n)
            buckets = {0: list(hubs)}
            bget = buckets.get
            heap = [0]
            reachable = 0
            dist_sum = 0
            while heap:
                cur = pop(heap)
                bucket = buckets.pop(cur)
                while bucket:
                    u = bucket.pop()
                    if done[u]:
                        continue
                    done[u] = 1
                    reachable += 1
                    dist_sum += cur
                    if reachable == n:
                        break
                    for e in adj[u]:
                        v = e >> 20
                        nd = cur + (e & 1048575)
                        if nd < dist[v]:
                            dist[v] = nd
                            if nd == cur:
                                bucket.append(v)
                            else:
                                b = bget(nd)
                                if b is None:
                                    buckets[nd] = [v]
                                    push(heap, nd)
                                else:
                                    b.append(v)
                if reachable == n:
                    break
            lines.append(f"{reachable} {dist_sum}")
            continue
        heap = list(hubs)
        heapify(heap)
        reachable = 0
        dist_sum = 0
        while heap:
            entry = pop(heap)
            u = entry & 8191
            d = entry >> 13
            if d != dist[u]:
                continue
            reachable += 1
            dist_sum += d
            if reachable == n:
                break
            for e in adj[u]:
                v = e >> 20
                nd = d + (e & 1048575)
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << 13) | v)
        lines.append(f"{reachable} {dist_sum}")
    return ("\n".join(lines) + "\n").encode()


def main():
    in_dir = "/input"
    try:
        names = [name for name in os.listdir(in_dir) if name.endswith(".in")]
    except OSError:
        names = []
    if names:
        if len(names) > 1:
            names.sort()
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as f:
            data = f.read()
        result = solve(data)
        out_path = os.path.join("/output", name[:-3] + ".out")
        with open(out_path, "wb") as f:
            f.write(result)
        try:
            os.chmod(out_path, 0o644)
        except OSError:
            pass
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
