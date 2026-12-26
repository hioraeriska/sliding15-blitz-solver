import base64
import lzma
import os
import sys

# Exact solver for the 4x4 sliding 15-puzzle.
#
# Heuristic: additive disjoint pattern databases over the tile partition
# {1,2,5,6,9} / {3,4,7,8,12} / {10,11,13,14,15}.  Each table stores, for
# every placement of the blank plus the group's five tiles, half the excess
# of the group's exact abstract cost over its Manhattan sum.  The abstract
# cost counts only slides of the group's own tiles; blank travel through
# other tiles is free in the abstraction, so the three group costs add up
# to a lower bound on the true number of slides.  The tables were built
# beforehand by 0-1 BFS over each abstract space and ship in tables.txt as
# base64 LZMA text (invalid placements are forward-filled, never read).
#
# Search: A* with a bucket priority queue keyed by f = g + h, deepest
# node first inside a bucket.  The heuristic is consistent, so the first
# time the solved board is opened its g is the minimum number of slides.

GROUPS = ((1, 2, 5, 6, 9), (3, 4, 7, 8, 12), (10, 11, 13, 14, 15))

NEIGH = []
for _i in range(16):
    _r, _c = divmod(_i, 4)
    _ns = []
    if _r > 0:
        _ns.append(_i - 4)
    if _r < 3:
        _ns.append(_i + 4)
    if _c > 0:
        _ns.append(_i - 1)
    if _c < 3:
        _ns.append(_i + 1)
    NEIGH.append(tuple(_ns))
MOVES = [tuple((q, q - b) for q in NEIGH[b]) for b in range(16)]

MAN = [[0] * 16]
for _t in range(1, 16):
    _hr, _hc = divmod(_t - 1, 4)
    MAN.append([abs(i // 4 - _hr) + abs(i % 4 - _hc) for i in range(16)])
DMAN = [[MAN[t][b] - MAN[t][q] for b in range(16) for q in range(16)]
        for t in range(16)]

TG = [0] * 16
TP = [0] * 16
for _gi, _group in enumerate(GROUPS):
    for _j, _t in enumerate(_group):
        TG[_t] = _gi
        TP[_t] = 16 ** (_j + 1)

TABLES = None


def load_tables():
    global TABLES
    if TABLES is None:
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "tables.txt"), "rb") as fh:
            lines = fh.read().split()
        TABLES = [lzma.decompress(base64.b64decode(line)) for line in lines]
    return TABLES


def solve(board, tables):
    pos = [0] * 16
    state = 0
    for i, t in enumerate(board):
        pos[t] = i
        state |= t << (4 * i)
    blank = pos[0]
    man = 0
    for t in range(1, 16):
        man += MAN[t][pos[t]]
    if man == 0:
        return 0
    if tables is None:
        t0 = t1 = t2 = None
        i0 = i1 = i2 = 0
        h = man
    else:
        t0, t1, t2 = tables
        idxs = []
        exc = 0
        for gi, group in enumerate(GROUPS):
            idx = blank
            pw = 16
            for t in group:
                idx += pos[t] * pw
                pw <<= 4
            idxs.append(idx)
            exc += tables[gi][idx]
        i0, i1, i2 = idxs
        h = man + 2 * exc
    moves = MOVES
    dman_t = DMAN
    tg = TG
    tp = TP
    buckets = [dict() for _ in range(160)]
    buckets[h][0] = [(state, blank, -1, 0, man, i0, i1, i2, h)]
    closed = {state: 0}
    cur_f = h
    cur_g = 0
    while cur_f < 160:
        bucket = buckets[cur_f]
        while cur_g >= 0 and not bucket.get(cur_g):
            cur_g -= 1
        if cur_g < 0:
            cur_f += 1
            cur_g = 159
            continue
        state, blank, prev, g, man, i0, i1, i2, h = bucket[cur_g].pop()
        if closed.get(state, -1) < g:
            continue
        if man == 0:
            return g
        ng = g + 1
        if tables is None:
            esum = 0
        else:
            esum = t0[i0] + t1[i1] + t2[i2]
        for q, dq in moves[blank]:
            if q == prev:
                continue
            t = (state >> (4 * q)) & 15
            nstate = state ^ (t << (4 * blank)) ^ (t << (4 * q))
            if closed.get(nstate, 999) <= ng:
                continue
            dman = dman_t[t][blank * 16 + q]
            if tables is None:
                n0 = n1 = n2 = 0
                nh = h + dman
            else:
                n0 = i0 + dq
                n1 = i1 + dq
                n2 = i2 + dq
                gi = tg[t]
                if gi == 0:
                    n0 -= dq * tp[t]
                elif gi == 1:
                    n1 -= dq * tp[t]
                else:
                    n2 -= dq * tp[t]
                nh = h + dman + 2 * (t0[n0] + t1[n1] + t2[n2] - esum)
            closed[nstate] = ng
            nf = ng + nh
            stack = buckets[nf].get(ng)
            node = (nstate, q, blank, ng, man + dman, n0, n1, n2, nh)
            if stack is None:
                buckets[nf][ng] = [node]
            else:
                stack.append(node)
            if nf == cur_f and ng > cur_g:
                cur_g = ng
    raise RuntimeError("unsolvable board")


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = []
    if os.path.isdir(in_dir):
        names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
    if names:
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
    else:
        name = None
        data = sys.stdin.buffer.read()
    nums = list(map(int, data.split()))
    boards = [nums[i:i + 16] for i in range(0, len(nums) - 15, 16)]
    # Easy files are cheaper without unpacking the pattern tables.
    hard = False
    for board in boards:
        pos = [0] * 16
        for i, t in enumerate(board):
            pos[t] = i
        man = 0
        for t in range(1, 16):
            man += MAN[t][pos[t]]
        if man > 30:
            hard = True
            break
    tables = load_tables() if hard else None
    answers = [str(solve(board, tables)) for board in boards]
    out = ("\n".join(answers) + "\n").encode()
    if name is not None:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as fh:
            fh.write(out)
    else:
        sys.stdout.buffer.write(out)


if __name__ == "__main__":
    main()
