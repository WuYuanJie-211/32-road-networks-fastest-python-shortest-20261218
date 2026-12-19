# 32 Road Networks: Fastest Python Shortest Paths

[![make.fun competition](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/WuYuanJie-211/32-road-networks-fastest-python-shortest-20261218/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/WuYuanJie-211/32-road-networks-fastest-python-shortest-20261218/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

`main.py` reads the test case from `/input/<id>.in` and writes one answer
line per road network to `/output/<id>.out`: the number of nodes reachable
from the nearest dispatch hub and the sum of their shortest distances.

## Approach

Each network is solved with a single multi-source Dijkstra run seeded with
all hubs at distance 0, which yields every node's distance to its nearest
hub in one pass. A node contributes to the answer when it is settled
(popped with its final distance), and the run stops as soon as every node
is settled.

Speed comes from keeping the hot loop on plain integers:

- Input is consumed as a lazy integer stream (`map(int, data.split())`
  with `islice` per network), so no full token list is materialised.
- Edges pack head and weight into one int, `(head << 20) | weight`
  (weights fit in 20 bits), stored in per-node adjacency lists, so
  building and relaxing edges never allocates tuples.
- Maps whose largest road is at most 31 run bucket Dijkstra: a small
  heap holds the distances whose bucket is non-empty, so each
  relaxation is a list append instead of a heap push and empty
  distance ranges cost nothing.
- Wider maps run a binary heap whose entries pack distance and node
  into one int, `(dist << 13) | node` (node ids fit in 13 bits), so
  heap comparisons never allocate tuples. Stale entries are skipped
  by comparing against the recorded distance; heap push/pop are
  bound to locals.

## Verification

- Public sample returns `5 11`; all three kit examples
  (`ex1-brief`, `ex2-edges`, `p1-practice`) match the reference outputs
  byte for byte through the `/input` → `/output` file interface, with
  identical bytes on repeated runs.
- 251 generated inputs (zero weights, self-loops, parallel edges,
  unreachable nodes, empty edge sets, single-node maps, and maps up to
  5,000 nodes / 25,000 edges) agree with an independent per-hub Dijkstra
  reference.
- Whole-process timing on this machine: `p1-practice` about 84 ms and a
  generated 80,000-edge case about 0.2 s under load, both well inside
  the 0.75 s cap; hidden tests hold 30,000–80,000 edges in total.
- Runs clean as uid 65534 against a read-only repo copy under
  `umask 077`, writing a 0644 output file.

## License

MIT
