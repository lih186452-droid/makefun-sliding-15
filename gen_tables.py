"""Offline 0-1 BFS. Each layer floods all zero-cost edges before advancing."""
import binascii
import zlib
from pathlib import Path

GROUPS = ((1,2,3,5,6), (4,7,8,11,12), (9,10,13,14,15))
neighbors = [[j for j in range(16) if abs(i//4-j//4)+abs(i%4-j%4)==1] for i in range(16)]
edges = [[(j, (i^j)<<4, (i^j)<<8, (i^j)<<12, (i^j)<<16, (i^j)<<20)
          for j in row] for i,row in enumerate(neighbors)]

def build(group):
    home = sum((t-1) << (4*k+4) for k,t in enumerate(group))
    dist = bytearray([255]) * (1<<24)
    layer = [home+i for i in range(16) if i+1 not in group]
    depth = 0
    while layer:
        later = []
        for state in layer:
            if dist[state] <= depth:
                continue
            dist[state] = depth
            base = state & ~15
            for j,a,b,c,d,e in edges[state&15]:
                v = base | j
                if j == (state>>4)&15: v ^= a
                elif j == (state>>8)&15: v ^= b
                elif j == (state>>12)&15: v ^= c
                elif j == (state>>16)&15: v ^= d
                elif j == state>>20: v ^= e
                else:
                    if dist[v] > depth: layer.append(v)
                    continue
                if dist[v] > depth+1:
                    later.append(v)
        layer = later
        depth += 1
    assert dist.count(255) == len(dist)-5765760
    return dist

if __name__ == '__main__':
    raw = bytearray()
    for group in GROUPS[:2]:
        data = build(group)
        raw.extend(min(data[i:i+16]) for i in range(0,len(data),16))
    # The third database is the first under vertical reflection.
    Path(__file__).with_name('table.txt').write_bytes(binascii.b2a_base64(zlib.compress(raw,9)))
