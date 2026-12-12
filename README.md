# Minimum Spanning Tree Blitz

[![make.fun bounty](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/DigitalDreams-Px/minimum-spanning-tree-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/DigitalDreams-Px/minimum-spanning-tree-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Exact minimum spanning tree weight for an undirected weighted graph,
or `-1` when the graph is not connected. Built for the make.fun
"Minimum Spanning Tree Blitz: Fastest Solver Wins" bounty: Python 3.13,
standard library only, at most 50,000 vertices and 100,000 edges,
weights from 0 to 2^62 - 1, and a total that can pass 2^63.

## How it runs

In the competition harness the program reads the single graph file in
`/input/<id>.in` and writes the answer to `/output/<id>.out`:

```
python3 main.py
```

For a local run (no `/input` directory), pass the paths explicitly:

```
python3 main.py input.in output.out
```

Input: first line `n m`, then `m` lines of `u v w` with 0-based
endpoints. Output: one line, the exact MST total weight, or `-1` if
the graph is disconnected. A single vertex answers `0`. Loops and
repeated edges are handled.

## Algorithm

Kruskal's algorithm, with the constant factors kept in C code since
parsing and sorting dominate at these sizes:

- The guaranteed input format (plain decimals, single spaces, LF
  endings) means translating spaces/newlines to commas turns the file
  into a JSON array, which the standard library's C JSON scanner
  parses into exact Python ints faster than `split()` + `map(int, ...)`.
- Edges are `(weight, u, v)` tuples built by slicing/`zip` and sorted
  by weight only, so equal weights never trigger endpoint comparisons.
- Union-find uses a single list (roots hold negated component sizes),
  with fast paths for the common cases and path halving otherwise.
  Loops are naturally rejected (both ends are the same vertex).
- Cheap exits first: one vertex, or fewer than `n - 1` edges; a
  tree-sized edge set (`m == n - 1`) skips the sort entirely.

Complexity: O(m log m) time, O(n + m) memory.

## License

MIT — see [LICENSE](LICENSE).
