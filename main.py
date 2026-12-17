#!/usr/bin/env python3
"""Futoshiki Blitz solver.

Reads a batch of Futoshiki puzzles from /input/<id>.in (the only file in
/input) and writes the solved grids to /output/<id>.out. When run by hand
with no /input file present it reads stdin and writes stdout instead.

Method: every cell keeps its candidate values as a bitmask. A work queue
drives propagation to a fixed point -- a singleton removes its value from
its row and column peers, and each inequality trims the smaller cell below
the larger cell's largest value and the larger cell above the smaller
cell's smallest value. Search branches on the cell with the fewest
candidates (MRV), smallest value first, copying the masks per branch.
"""

import os
import sys

FULL = 0  # set per puzzle: (1 << N) - 1


def solve_puzzle(n, givens, ineqs):
    """givens: flat list of n*n ints (0 = empty). ineqs: list of
    (a, b) flat cell indices meaning grid[a] < grid[b]. Returns a flat
    list of n*n solved values, or None."""
    n2 = n * n
    full = (1 << n) - 1
    dom = [0] * n2
    for i, g in enumerate(givens):
        dom[i] = (1 << (g - 1)) if g else full

    # Row / column peers per cell.
    peers = []
    for r in range(n):
        for c in range(n):
            ps = []
            base = r * n
            for cc in range(n):
                if cc != c:
                    ps.append(base + cc)
            for rr in range(n):
                if rr != r:
                    ps.append(rr * n + c)
            peers.append(ps)

    # Inequality neighbours per cell: (other, +1) means cell < other,
    # (other, -1) means cell > other.
    inb = [[] for _ in range(n2)]
    for a, b in ineqs:
        inb[a].append((b, 1))
        inb[b].append((a, -1))

    def propagate(dom, queue):
        """Queue-driven propagation to a fixed point. Returns False on
        contradiction. `dom` is mutated in place."""
        while queue:
            cell = queue.pop()
            d = dom[cell]
            if d == 0:
                return False
            if d & (d - 1) == 0:  # singleton: eliminate from peers
                for p in peers[cell]:
                    pd = dom[p]
                    if pd & d:
                        pd &= ~d
                        if pd == 0:
                            return False
                        dom[p] = pd
                        queue.append(p)
            # Inequality bounds against every neighbour.
            for other, s in inb[cell]:
                od = dom[other]
                d = dom[cell]
                if s == 1:  # cell < other
                    # other must be > min(cell); cell must be < max(other)
                    cmin = (d & -d).bit_length()
                    nd = od & ~((1 << cmin) - 1)
                    if nd != od:
                        if nd == 0:
                            return False
                        dom[other] = nd
                        queue.append(other)
                    omax = od.bit_length()
                    nd = d & ((1 << (omax - 1)) - 1)
                    if nd != d:
                        if nd == 0:
                            return False
                        dom[cell] = nd
                        queue.append(cell)
                else:  # cell > other
                    d = dom[cell]
                    omin = (od & -od).bit_length()
                    nd = d & ~((1 << omin) - 1)
                    if nd != d:
                        if nd == 0:
                            return False
                        dom[cell] = nd
                        queue.append(cell)
                    cmax = d.bit_length()
                    nd = od & ((1 << (cmax - 1)) - 1)
                    if nd != od:
                        if nd == 0:
                            return False
                        dom[other] = nd
                        queue.append(other)
        return True

    if not propagate(dom, list(range(n2))):
        return None

    def search(dom):
        # Pick the undecided cell with the fewest candidates (MRV).
        best = -1
        best_count = 99
        best_d = 0
        for i, d in enumerate(dom):
            if d & (d - 1):  # more than one candidate
                cnt = d.bit_count()
                if cnt < best_count:
                    best = i
                    best_count = cnt
                    best_d = d
                    if cnt == 2:
                        break
        if best < 0:  # all decided
            return dom
        d = best_d
        while d:
            bit = d & -d
            d ^= bit
            nd = dom[:]
            nd[best] = bit
            if propagate(nd, [best]):
                r = search(nd)
                if r is not None:
                    return r
        return None

    sol = search(dom)
    if sol is None:
        return None
    return [d.bit_length() for d in sol]


def solve_all(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    t = nums[0]
    pos = 1
    out = []
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        n2 = n * n
        givens = nums[pos:pos + n2]
        pos += n2
        ineqs = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineqs.append((r1 * n + c1, r2 * n + c2))
        grid = solve_puzzle(n, givens, ineqs)
        if grid is None:
            raise ValueError("no solution for a puzzle")
        for r in range(n):
            out.append(" ".join(map(str, grid[r * n:(r + 1) * n])))
    return "\n".join(out) + "\n"


def main():
    # Grading mounts the batch at /input and takes /output; the local
    # process driver hands the same directories over as environment
    # variables instead (nothing is mounted at /input there).
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    in_path = None
    out_path = None
    if len(sys.argv) > 1:  # explicit file, for local checks
        in_path = sys.argv[1]
        out_path = sys.argv[2] if len(sys.argv) > 2 else None
    else:
        try:
            names = os.listdir(in_dir)
        except OSError:
            names = []
        in_files = sorted(nm for nm in names if nm.endswith(".in"))
        if len(in_files) == 1:  # grading: the input dir holds one file
            name = in_files[0]
            in_path = os.path.join(in_dir, name)
            out_path = os.path.join(out_dir, name[:-3] + ".out")
    if in_path is not None:
        with open(in_path, "r") as f:
            data = f.read()
        result = solve_all(data)
        if out_path is not None:
            os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
            with open(out_path, "w") as f:
                f.write(result)
        else:
            sys.stdout.write(result)
    else:
        data = sys.stdin.read()
        sys.stdout.write(solve_all(data))


if __name__ == "__main__":
    main()
