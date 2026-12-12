"""Minimum spanning tree weight (exact), or -1 if disconnected.

Competition harness: read the single graph file in /input, write the
answer to the matching file in /output.  For local runs (no /input
directory) the input and output paths are taken from the command line.

Algorithm: Kruskal.  With at most 50,000 vertices and 100,000 edges
the constant factors dominate, so the hot path is kept in C code:

* Parsing.  The input format is guaranteed plain decimal integers
  separated by single spaces, one edge per line, LF line endings.
  Translating spaces and newlines to commas therefore turns the
  whole file into a JSON array of integers (plus a dummy trailing
  0 for the final newline), and the standard library's C JSON
  scanner parses it into a list of exact Python ints -- measurably
  faster than split() + map(int, ...) on these inputs, and exact
  for weights up to 2**62 - 1 and totals past 2**63.
* Edges are (weight, u, v) tuples built by C-level slicing/zip and
  sorted by weight only (itemgetter key), so equal weights never
  trigger endpoint comparisons.
* Union-find uses one list: a root stores its negated component
  size, other vertices store their parent.  The common cases (both
  endpoints already roots, or both pointing at the same parent)
  skip the find loop entirely; deeper finds use path halving.
  Loops need no special case: both ends are the same vertex, so
  they are always already in one component.

Complexity: O(m log m) time, O(n + m) memory.
"""

import json
import os
import sys
from operator import itemgetter

# Space and newline both become commas for the JSON-array parse.
_TO_COMMAS = bytes.maketrans(b" \n", b",,")


def solve(data):
    # Header first: cheap exits before parsing the whole file.
    nl = data.find(b"\n")
    head = data if nl < 0 else data[:nl]
    n, m = map(int, head.split())
    if n <= 1:
        return 0
    if m < n - 1:
        return -1

    if data.endswith(b"\n"):
        nums = json.loads(b"[" + data.translate(_TO_COMMAS) + b"0]")
    else:
        nums = json.loads(b"[" + data.translate(_TO_COMMAS) + b",0]")
    # nums = [n, m, u0, v0, w0, u1, v1, w1, ..., 0]; the dummy 0
    # lands past the end of the weight slice, so zip stops at m.
    edges = zip(nums[4::3], nums[2::3], nums[3::3])
    if m != n - 1:
        # A tree-sized edge set needs no sorting: it is the MST
        # exactly when it connects the graph, which the scan checks.
        edges = sorted(edges, key=itemgetter(0))

    parent = [-1] * n
    total = 0
    taken = 0
    need = n - 1
    for w, u, v in edges:
        pu = parent[u]
        pv = parent[v]
        if pu == pv:
            if pu >= 0 or u == v:
                continue  # same parent, or a loop
            ru, rv = u, v  # two distinct roots
        else:
            if pu < 0:
                ru = u
            else:
                ru = pu
                while parent[ru] >= 0:
                    parent[u] = parent[ru]
                    u = ru
                    ru = parent[ru]
            if pv < 0:
                rv = v
            else:
                rv = pv
                while parent[rv] >= 0:
                    parent[v] = parent[rv]
                    v = rv
                    rv = parent[rv]
            if ru == rv:
                continue
        # Union by size: roots hold negated sizes.
        if parent[ru] > parent[rv]:
            ru, rv = rv, ru
        parent[ru] += parent[rv]
        parent[rv] = ru
        total += w
        taken += 1
        if taken == need:
            return total
    return -1


def main():
    if os.path.isdir("/input"):
        name = os.listdir("/input")[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        answer = solve(data)
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        with open("/output/" + out_name, "w") as f:
            f.write(str(answer) + "\n")
    else:
        with open(sys.argv[1], "rb") as f:
            data = f.read()
        answer = solve(data)
        with open(sys.argv[2], "w") as f:
            f.write(str(answer) + "\n")


if __name__ == "__main__":
    main()
