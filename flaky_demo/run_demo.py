"""Run each demo ten times with seeds 0-9. Usage: python flaky_demo/run_demo.py"""
import os
import subprocess
import sys
from pathlib import Path

for name in ('demo_before.py', 'demo_after.py'):
    print(f'== {name}')
    for seed in range(10):
        proc = subprocess.run(
            [sys.executable, '-m', 'pytest', '-v', '-p', 'no:cacheprovider',
             f'flaky_demo/{name}'],
            env={**os.environ, 'ORDER_SEED': str(seed)},
            capture_output=True, text=True,
            cwd=Path(__file__).resolve().parent.parent)
        lines = [l for l in proc.stdout.splitlines() if '::' in l and '%' in l]
        order = ' -> '.join(l.split('::')[1].split()[0] for l in lines)
        result = 'PASS' if proc.returncode == 0 else 'FAIL'
        print(f'run {seed + 1:2d} seed={seed} {result}  order: {order}')
