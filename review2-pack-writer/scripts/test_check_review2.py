#!/usr/bin/env python3
"""Regression tests for check_review2.py: placeholder workflow rows are not real workflows (X5),
committed totals must be plain numbers and consistent (X7).

Run: python test_check_review2.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, 'check_review2.py')

def bm01(a1_rows, a3_rows):
    return ('## 0. Header\n\n## 2. System at a Glance\nShort.\n\n## Appendix A - Targets\n\n### A1. Main Workflows\n'
            '| ID | Workflow | Actors | Trigger | Business outcome | Features | Entity states | Owner |\n|---|---|---|---|---|---|---|---|\n'
            + a1_rows + '\n### A3. Functional Test Case Target\n| Source | Count | Minimum per item | Subtotal |\n|---|---|---|---|\n' + a3_rows + '\n')

REAL = '| WF-01 | Issue ticket | Nurse, Patient | click | ticket | F-01 | NEW->CALLED | Student A |\n'
PH = ''.join(f'| WF-0{i} | [Needs input: workflow] | [Needs input] | [Needs input] | | | | [Needs input: owner] |\n' for i in (2, 3, 4))
A3_OK = '| Mandatory features | 5 | 3 | 15 |\n| Main workflows (end-to-end) | 4 | 1 | 4 |\n| State transitions of main entities | 6 | 1 | 6 |\n| Agreed NFRs | 3 | 1 | 3 |\n| Committed total | | | 28 |\n'
A3_TEXT = A3_OK.replace('| | | 28 |', '| | | minimum 30 |')

def run(text, *args):
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, 'bm01.md')
        open(f, 'w', encoding='utf-8').write(text)
        r = subprocess.run([sys.executable, '-I', SCRIPT, '--bm01', f, *args], capture_output=True, text=True, encoding='utf-8')
        return r.stdout

out = run(bm01(REAL + PH, A3_OK), '--members', '4')
assert '[FAIL] X5: A1: 1 real workflows for 4 members' in out, out
assert '3 placeholder row(s) not counted' in out, out

out = run(bm01(REAL + PH.replace('[Needs input: workflow]', 'Real name 2'), A3_OK), '--members', '4')
assert '[FAIL] X5: A1: 1 real' in out or '[PASS] X5: A1: 4 real' in out, out

out = run(bm01(REAL, A3_TEXT), '--members', '1')
assert '[FAIL] X7: committed total is not a plain number' in out, out

out = run(bm01(REAL, A3_OK.replace('| 28 |', '| 20 |')))
assert '[FAIL] X7' in out and 'committed total 20' in out, out

out = run(bm01(REAL, A3_OK.replace('| 6 | 1 | 6 |', '| 6 | 1 | 5 |')))
assert 'subtotal != count x minimum' in out, out

out = run(bm01(REAL, A3_OK))
assert '[WARN] X7: A3 counts 4 main workflows but A1 has 1 real workflows' in out, out
print('ok: placeholder rows and committed totals')
