"""Local Unix benchmark. Launch from any directory."""
import os
from pathlib import Path
from statistics import median
from time import perf_counter

root = Path(__file__).resolve().parent
examples = next(root.parent.glob('kit-sliding/*kit/examples'))
os.chdir(root.parent)
out = root / 'trial.out'
def run(src,mode):
    env = dict(os.environ,MAKEFUN_INPUT=str(src),MAKEFUN_OUTPUT=str(out),SLIDING=mode)
    start = perf_counter()
    pid = os.posix_spawnp('python3',['python3','-P','-s',str(root/'main.py')],env)
    _,status,usage = os.wait4(pid,0)
    wall = perf_counter()-start
    assert not status and out.read_text().split()==(examples/'reference'/src.with_suffix('.out').name).read_text().split()
    out.unlink()
    return usage.ru_utime+usage.ru_stime,wall

for mode in ('ida','astar'):
    total = 0
    for src in sorted((examples/'input').glob('*.in')):
        cpu,wall = zip(*(run(src,mode) for _ in range(3)))
        print(mode,src.stem,round(median(cpu),6),round(max(wall),6),flush=True)
        total += median(cpu)
    print('Total CPU',total,flush=True)
