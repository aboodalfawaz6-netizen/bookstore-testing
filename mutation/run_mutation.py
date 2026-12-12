"""Apply one mutant at a time to a temporary copy and run both suites.

Usage (from the project root): python mutation/run_mutation.py LABEL
The real source files are never modified.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
P, O = 'bookstore/pricing.py', 'bookstore/orders.py'

# id, file, operator, original text, mutated text
MUTANTS = [
    ('M01', P, 'relational', 'premium and subtotal >= 10000', 'premium and subtotal > 10000'),
    ('M02', P, 'relational', 'subtotal >= 15000', 'subtotal > 15000'),
    ('M03', P, 'constant', 'return 500', 'return 501'),
    ('M04', P, 'constant', 'return 5\n', 'return 6\n'),
    ('M05', P, 'arithmetic', 'return subtotal - discount +', 'return subtotal + discount +'),
    ('M06', P, 'arithmetic', '// 100', '/ 100'),
    ('M07', P, 'relational', 'premium and subtotal >= 10000', 'premium and subtotal > 9999'),
    ('M08', O, 'relational', 'quantity > self.stock[sku]', 'quantity >= self.stock[sku]'),
    ('M09', O, 'relational', 'unit_price <= 0', 'unit_price < 0'),
    ('M10', O, 'Boolean', 'quantity <= 0 or unit_price <= 0', 'quantity <= 0 and unit_price <= 0'),
    ('M11', O, 'arithmetic', "self.stock[order['sku']] += order", "self.stock[order['sku']] -= order"),
    ('M12', O, 'constant', 'coupon=False, express=False', 'coupon=True, express=False'),
    ('M13', O, 'constant', 'express=False):', 'express=True):'),
    ('M14', O, 'constant', 'premium=False,\n', 'premium=True,\n'),
]
SUITES = {
    'starter': ['tests/test_starter.py'],
    'expanded': ['tests'],
}


def run(workdir, paths):
    try:
        proc = subprocess.run(
            [sys.executable, '-B', '-m', 'pytest', '-q', '-rfE', '--tb=no',
             '-p', 'no:cacheprovider', *paths],
            cwd=workdir, capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired:
        return 'timeout', [], 'timeout\n'
    outcome = {0: 'survived', 1: 'killed'}.get(proc.returncode, 'invalid')
    killers = re.findall(r'^(?:FAILED|ERROR) (\S+)', proc.stdout, re.M)
    return outcome, killers, proc.stdout


def main(label):
    results, log = [], []
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / 'p'
        shutil.copytree(ROOT, work, ignore=shutil.ignore_patterns(
            '.git', '__pycache__', 'evidence', '.pytest_cache'))
        for name, paths in SUITES.items():
            outcome, _, out = run(work, paths)
            assert outcome == 'survived', f'{name} baseline is not passing\n{out}'
            log.append(f'BASELINE {name}: pass\n{out}')
        for mid, file, operator, old, new in MUTANTS:
            target = work / file
            source = target.read_text()
            assert source.count(old) == 1, f'{mid}: pattern is not unique'
            line = source[:source.index(old)].count('\n') + 1
            row = {'id': mid, 'file': file, 'line': line, 'operator': operator,
                   'original': old.strip(), 'mutant': new.strip()}
            target.write_text(source.replace(old, new))
            try:
                for name, paths in SUITES.items():
                    outcome, killers, out = run(work, paths)
                    row[name] = {'outcome': outcome, 'killers': killers}
                    log.append(f'{mid} {name}: {outcome}\n{out}')
            finally:
                target.write_text(source)
            results.append(row)
            print(mid, f'{file}:{line}', row['starter']['outcome'],
                  row['expanded']['outcome'], len(row['expanded']['killers']))
    out_dir = ROOT / 'evidence'
    out_dir.mkdir(exist_ok=True)
    (out_dir / f'mutation_{label}.json').write_text(json.dumps(results, indent=2))
    (out_dir / f'mutation_{label}.log').write_text('\n'.join(log))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'run')
