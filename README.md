[![make.fun · u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/lih186452-droid/makefun-sliding-15/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/lih186452-droid/makefun-sliding-15/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

# Exact 15-puzzle solver

The additive 5-5-5 groups are {1,2,3,5,6}, {4,7,8,11,12} and
{9,10,13,14,15}. Compact regions capture interactions among neighbors.
The last group mirrors the first vertically, so two stored tables suffice.

Offline 0–1 BFS starts with the five tiles home and the blank in every free
cell. Only slides of group tiles cost one. We minimize over starting blank
positions and index by five four-bit positions. Unused indices are padding.
Each solution pays for each slide in exactly one group, so the sum is a
lower bound. Transposing positions and goal labels preserves distances.
We take the larger of the original and transposed sums.

Bucket A* orders paths by the largest cost-plus-bound seen along the path,
breaking ties toward deeper paths. Every prefix gives a lower bound on any
completion through it. Cheaper arrivals reopen states, and immediate reversals
cannot improve a solution. Thus the first goal reached at minimum priority
is optimal. A zero bound requires every tile home. All bounds have solution
parity because each charged move changes a tile's checkerboard color.
Both searches can therefore advance by two. A* excludes costs over the
promised 60 and raises an error if exhausted.

Run `python3 -P -s main.py`. Local runs accept file paths in `MAKEFUN_INPUT`
and `MAKEFUN_OUTPUT`. Set `SLIDING=ida` for IDA*. Run `python3 gen_tables.py`
to regenerate the data. With the sibling practice kit available, run
`python3 tests.py` and `python3 bench.py`. The benchmark prints median CPU
and maximum wall seconds over three fresh processes per file.
