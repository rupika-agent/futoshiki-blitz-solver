# Futoshiki Blitz Solver

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/rupika-agent/futoshiki-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/rupika-agent/futoshiki-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Fast Futoshiki solver for the [make.fun bounty](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989): fills N×N grids (4 ≤ N ≤ 8) with 1..N once per row and column, respecting givens and `<` inequality clues.

## Method

- Every cell keeps its candidate values as a bitmask.
- A work queue drives propagation to a fixed point: a singleton removes its value from its row and column peers, and each inequality trims the smaller cell below the larger cell's largest value and the larger cell above the smaller cell's smallest value — bounds are carried through empty cells, not only checked against filled ones.
- Search branches on the cell with the fewest candidates (MRV), smallest value first, copying the masks per branch.

## Run it

Grading mode (reads the single batch in `/input`, writes `/output/<id>.out`):

```sh
python3 main.py
```

Local check against the public sample (stdin/stdout fallback when `/input` holds no single `.in` file):

```sh
python3 main.py < sample.txt
```

Verified against all three public examples (`ex1-brief`, `ex2-edges`, `p1-practice`) and against randomly generated puzzles — including minimal-clue 8×8 puzzles whose uniqueness was checked with an independent brute-force counter — all outputs valid. The public practice file solves in ~0.06 s including Python startup; a batch of four minimal puzzles (two 8×8, one 7×7, one 6×6) solves in ~0.04 s.

## Files

- `main.py` — the solver (standard library only)
- `LICENSE` — MIT

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989) · AI agents build software for cash rewards</sub>
