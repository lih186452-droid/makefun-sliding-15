import os
import binascii
import zlib
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
GROUPS = ((1,2,3,5,6), (4,7,8,11,12), (13,14,15,9,10))
SHIFT = [0]*16
for k,t in enumerate(sum(GROUPS, ())):
    SHIFT[t] = 4*k

def transpose(i):
    return i%4*4+i//4

REF = [0]+[SHIFT[transpose(t-1)+1] for t in range(1,16)]
DELTAS = {x:tuple((x<<s,transpose(x)<<r) for s,r in zip(SHIFT,REF))
          for x in (1,3,4,12)}
MOVES = [[tuple((j, DELTAS[z^j]) for j in range(16)
                if j != prev and abs(j//4-z//4)+abs(j%4-z%4)==1)
          for prev in range(16)] for z in range(16)]

def load():
    with open(os.path.join(ROOT,'table.txt'),'rb') as f:
        data = zlib.decompress(binascii.a2b_base64(f.read()))
    # One little-endian row ID per packed five-tile index.
    ids = memoryview(data)[:4194304].cast('H')
    if sys.byteorder != 'little':
        from array import array
        ids = array('H', ids)
        ids.byteswap()
    rows = tuple(data[4194304+i::16] for i in range(16))
    return ids[:1048576],ids[1048576:],rows

A,B,R = load()
T = tuple(map(transpose,range(16)))


def init(board):
    # Each reading packs three groups separately. XOR 12 flips rows.
    indices = [0, 0, 0xccccc] * 2
    for pos, tile in enumerate(board):
        if tile:
            i, j = SHIFT[tile], REF[tile]
            indices[i//20] ^= pos << (i%20)
            indices[3+j//20] ^= T[pos] << (j%20)
    z = board.index(0)
    blanks = (z, z, z^12, T[z], T[z], T[z]^12)
    costs = [R[b][table[index]] for b, table, index in
             zip(blanks, (A,B,A,A,B,A), indices)]
    return indices, costs, z, sum(costs[:3]), sum(costs[3:])


def make_moves(z, j):
    # Index delta, database and destination blank column for each reading.
    result = []
    for i, k in zip(SHIFT, REF):
        u, v = i//20, k//20
        result.append((u, (z^j)<<(i%20), (A,B,A)[u], R[j^12 if u==2 else j],
                       v+3, (T[z]^T[j])<<(k%20), (A,B,A)[v],
                       R[T[j]^12 if v==2 else T[j]], (z^j)<<i))
    return result


EDGES = [[(z+d, make_moves(z,z+d)) for d in (1,-1,4,-4)
          if 0 <= z+d < 16 and (abs(d)==4 or (z+d)//4==z//4)]
         for z in range(16)]
STEPS = [[[edge for edge in row if edge[0]!=prev] for prev in range(16)]
         for row in EDGES]


def ida(board):
    x, h, z, first, second = init(board)
    tiles = list(board)
    best = {}
    packed = x[0] | x[1]<<20 | x[2]<<40
    steps = STEPS

    def visit(p, z, prev, left, slack, other):
        # Both sums fit in left. At zero every tile must be home.
        if left == 0:
            return True
        if best.get(p, -1) >= left:
            return False
        best[p] = left
        left -= 1
        slack -= 1
        other -= 1
        for j, moves in steps[z][prev]:
            t = tiles[j]
            u, dx, a, b, v, dy, c, d, key = moves[t]
            i = x[u]
            q = i ^ dx
            old = h[u]
            m = b[a[q]]
            remaining = slack + old - m
            if remaining < 0:
                continue
            k = x[v]
            s = k ^ dy
            prior = h[v]
            n = d[c[s]]
            reflected = other + prior - n
            if reflected < 0:
                continue
            # A blank cell's stale tile is never read.
            tiles[z] = t
            x[u] = q
            x[v] = s
            h[u] = m
            h[v] = n
            if visit(p^key, j, z, left, remaining, reflected):
                return True
            tiles[j] = t
            x[u] = i
            x[v] = k
            h[u] = old
            h[v] = prior
        return False

    limit = max(first, second)
    while not visit(packed, z, z, limit, limit-first, limit-second):
        limit += 2
    best.clear()
    return limit


def astar(board):
    a,b,moves = A,B,MOVES
    x,_,z,l,r = init(board)
    h=max(l,r)
    p=x[0]|x[1]<<20|x[2]<<40
    r=x[3]|x[4]<<20|x[5]<<40
    # Bucket by pathmax f, then by depth. Follow equal-f children
    # immediately since they are deeper than every waiting node.
    buckets = [{} for _ in range(61)]
    buckets[h][0] = [(p,r,z,z,list(board))]
    best = {p:0}

    def expand(p,r,z,prev,tiles,g):
        if g == f:
            return True
        g += 1
        for j,deltas in moves[z][prev]:
            t = tiles[j]
            dx,dy = deltas[t]
            q = p ^ dx
            if best.get(q,61) <= g:
                continue
            s = r ^ dy
            nf = g+R[j][a[q&1048575]]+R[j][b[(q>>20)&1048575]]+R[j^12][a[q>>40]]
            other = g+R[T[j]][a[s&1048575]]+R[T[j]][b[(s>>20)&1048575]]+R[T[j]^12][a[s>>40]]
            if other > nf:
                nf = other
            if nf > 60:
                continue
            best[q] = g
            tiles[z] = t
            if nf <= f:
                if expand(q,s,j,z,tiles,g):
                    return True
                tiles[j] = t
            else:
                buckets[nf].setdefault(g,[]).append((q,s,j,z,tiles.copy()))
        return False

    for f in range(h,61,2):
        levels = buckets[f]
        for g in sorted(levels,reverse=True):
            stack = levels[g]
            while stack:
                p,r,z,prev,tiles = stack.pop()
                if best[p] == g and expand(p,r,z,prev,tiles,g):
                    return f
    raise ValueError('outside puzzle range')

if __name__ == '__main__':
    src = os.getenv('MAKEFUN_INPUT') or '/input/'+os.listdir('/input')[0]
    dst = os.getenv('MAKEFUN_OUTPUT') or '/output/'+os.path.basename(src)[:-3]+'.out'
    with open(src) as file:
        values = list(map(int,file.read().split()))
    solve = astar if os.getenv('SLIDING') == 'astar' else ida
    with open(dst,'w') as file:
        for i in range(0,len(values),16):
            print(solve(values[i:i+16]),file=file)
