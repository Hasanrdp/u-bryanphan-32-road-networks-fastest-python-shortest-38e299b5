# 32 Road Networks: Fastest Python Shortest Paths

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/Hasanrdp/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/Hasanrdp/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Entry for the [make.fun](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
bounty "32 Road Networks: Fastest Python Shortest Paths". `main.py` (Python
3.13, standard library only) reads the single `/input/<id>.in` file and writes
`/output/<id>.out` with one `<reachable> <distance sum>` line per map.

How it stays fast:

- Parsing uses the C JSON scanner (`_json.make_scanner`) over the input with
  spaces and newlines translated to commas — about twice as fast as
  `map(int, data.split())`, and only C cores are imported (`_json`, `_heapq`),
  so no pure-Python module is compiled at startup.
- Multi-source Dijkstra from all hubs at once, with edges packed as
  `(w << 13) | v` and heap entries packed as `(distance << 13) | node`, so
  the relaxation loop does plain integer arithmetic instead of tuple work.
- Dense maps (`M > N^2`, many parallel roads) collapse to the cheapest road
  per ordered pair through a flat matrix before Dijkstra runs.
- Small-weight maps (`wmax <= 128`, bounded scan) use Dial's algorithm with
  a circular bucket array instead of a heap.

Verified against the kit's three public examples and against a brute-force
solver on hundreds of random small maps (dense, zero-weight, parallel roads,
self-loops, unreachable parts, empty road sets).
