# Sliding 15-Puzzle Blitz: Fastest Solver

Exact solver for the 4x4 sliding 15-puzzle: given a file of boards, it
writes the minimum number of single-tile slides for each board.

Method: A* search guided by additive disjoint pattern databases over the
tile partition {1,2,5,6,9} / {3,4,7,8,12} / {10,11,13,14,15}. Each table
in `tables.txt` was built beforehand by 0-1 BFS over the abstract space of
the blank plus one group's five tiles, counting only slides of that
group's tiles, so the three group costs sum to an admissible heuristic.
The search proves optimality: it ends only when the solved board is opened
with the smallest f = g + h in the queue.

[![competition](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/hioraeriska/sliding15-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/hioraeriska/sliding15-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

Bounty: https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012
