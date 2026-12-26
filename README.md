[![make.fun · u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/lih186452-droid/makefun-sliding-15/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/lih186452-droid/makefun-sliding-15/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

# Exact 15-puzzle solver

Each pattern tracks five tiles and the blank. The groups are {1,2,3,5,6},
{4,7,8,11,12} and {9,10,13,14,15}. Offline 0–1 BFS starts only at the
projection of the solved board, with the blank in cell 15 (zero-based).
A slide costs one when it moves a group tile and zero otherwise. Flooding
zero-cost edges before advancing each layer gives exact abstract distances.
With group tiles home, other blank cells get zero only if connected to the
goal blank by free slides. During search, the tiles can separate free cells
into regions with different costs.

Flipping rows maps the third group onto the first and sends the goal blank
to cell 3. With the first group home, cells 3, 7, 11 and 15 form a free
path, so both goal blanks give identical distances. We flip the lookup
blank too. Each packed five-position index selects a little-endian 16-bit
row ID. Identical rows of 16 blank distances share storage. The file is
zlib-compressed and base64 encoded.

Every solution projects to three abstract paths whose costs sum to its
length. The sum of their minimum costs is therefore admissible. Transposing
both positions and goal labels preserves the puzzle, so the maximum of
the two sums is also admissible. Each slide leaves the other two groups'
distances unchanged because it is reversible at zero cost in those groups.
IDA* updates only the affected group in each reading.

IDA* starts at the bound. A charged move flips a tile's checkerboard color,
so both sums have solution parity and thresholds advance by two. The packed
positions identify the board, including the missing blank position. A visit
with at least as many moves left covers every useful continuation from a
later visit. Immediate reversals and cycles cannot improve a shortest path.
The cache allows revisits with larger budgets. At zero remaining moves,
a fitting bound implies all tiles are home. The first successful threshold
is optimal.

Run `python3 -P -s main.py`. Local paths can be set with `MAKEFUN_INPUT`
and `MAKEFUN_OUTPUT`. Set `SLIDING=astar` for bucket A* with deeper paths
first at equal priority, reopening cheaper arrivals and using the contest's
60-move ceiling. Both searches use only the standard library and table.txt.
