import os
import sys
from heapq import heappop, heappush, heapify
from itertools import islice

INF = 1 << 62


def solve(data):
    # Node ids fit in 13 bits (N <= 5000) and weights in 20 bits
    # (w <= 10^6), so heap entries pack as (dist << 13) | node and
    # edges pack as (head << 20) | weight: single-int heap compares
    # and no per-edge tuple allocation.
    stream = map(int, data.split())
    try:
        total_maps = next(stream)
    except StopIteration:
        return b""
    push = heappush
    pop = heappop
    lines = []
    for _ in range(total_maps):
        n = next(stream)
        m = next(stream)
        s = next(stream)
        hubs = list(islice(stream, s))
        adj = [[] for _ in range(n)]
        raw = list(islice(stream, 3 * m))
        for u, v, w in zip(raw[0::3], raw[1::3], raw[2::3]):
            adj[u].append((v << 20) | w)
        dist = [INF] * n
        heap = []
        for h in hubs:
            dist[h] = 0
            heap.append(h)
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
            for packed in adj[u]:
                v = packed >> 20
                nd = d + (packed & 1048575)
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
