import os
import binascii
import zlib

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
    return data[:1048576], data[1048576:]

A,B = load()

def start(board):
    p = sum(i << SHIFT[t] for i,t in enumerate(board) if t) ^ (0xCCCCC<<40)
    r = sum(transpose(i) << REF[t] for i,t in enumerate(board) if t) ^ (0xCCCCC<<40)
    h = max(A[v&1048575]+B[(v>>20)&1048575]+A[v>>40] for v in (p,r))
    return p,r,board.index(0),h

def ida(board):
    a,b,moves = A,B,MOVES
    p,r,z,limit = start(board)
    tiles = list(board)
    def visit(p,r,z,prev,left):
        if left == 0:
            return True
        left -= 1
        for j,deltas in moves[z][prev]:
            t = tiles[j]
            dx,dy = deltas[t]
            q = p ^ dx
            if a[q&1048575]+b[(q>>20)&1048575]+a[q>>40] > left:
                continue
            s = r ^ dy
            if a[s&1048575]+b[(s>>20)&1048575]+a[s>>40] <= left:
                tiles[z] = t
                if visit(q,s,j,z,left):
                    return True
                tiles[j] = t
        return False
    while not visit(p,r,z,z,limit):
        limit += 2
    return limit

def astar(board):
    a,b,moves = A,B,MOVES
    p,r,z,h = start(board)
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
            nf = g+a[q&1048575]+b[(q>>20)&1048575]+a[q>>40]
            other = g+a[s&1048575]+b[(s>>20)&1048575]+a[s>>40]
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
    solve = ida if os.getenv('SLIDING') == 'ida' else astar
    with open(dst,'w') as file:
        for i in range(0,len(values),16):
            print(solve(values[i:i+16]),file=file)
