from pathlib import Path
from random import Random
from runpy import run_path
from timeit import timeit

root = Path(__file__).resolve().parent
solver = run_path(str(root/'main.py'))
ida,astar = solver['ida'],solver['astar']
print('load ms',timeit(solver['load'],number=20)*50,flush=True)
goal = tuple(range(1,16))+(0,)
def next_boards(board):
    z = board.index(0)
    for j in (z-4,z+4,z-1,z+1):
        if 0<=j<16 and (abs(j-z)==4 or j//4==z//4):
            child = list(board)
            child[z],child[j] = child[j],0
            yield tuple(child)

def check(board,n):
    assert ida(board)==astar(board)==n,(board,n)

check(goal,0)
check(next(next_boards(goal)),1)
check((2,3,7,4,1,5,0,8,9,6,10,12,13,14,11,15),9)
queue = [(goal,0)]
seen = {goal}
for board,n in queue:
    check(board,n)
    if n<12:
        for child in next_boards(board):
            if child not in seen:
                seen.add(child)
                queue.append((child,n+1))
print(len(seen),'BFS passed',flush=True)
rng = Random(75)
for length in range(1,61):
    prev,board = None,goal
    for _ in range(length):
        prev,board = board,rng.choice([b for b in next_boards(board) if b!=prev])
    assert ida(board)==astar(board)
print('60 walks passed',flush=True)
examples = next(root.parent.glob('kit-sliding/*kit/examples'))
for src in sorted((examples/'input').glob('*.in')):
    values = list(map(int,src.read_text().split()))
    answers = (examples/'reference'/src.with_suffix('.out').name).read_text().split()
    assert len(values)==16*len(answers)
    for i,n in enumerate(answers):
        check(values[i*16:i*16+16],int(n))
    print(src.stem,'passed',flush=True)
