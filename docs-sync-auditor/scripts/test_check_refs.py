#!/usr/bin/env python3
"""Tests for check_refs.py: subfolder project root, basename refs, snippet warnings.

Run: python test_check_refs.py
"""
import os, sys, tempfile
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_refs as c

with tempfile.TemporaryDirectory() as t:
    git = Path(t)
    (git / '.git').mkdir()
    proj = git / 'app'
    (proj / 'src').mkdir(parents=True)
    (proj / 'pyproject.toml').write_text('[project]\nname="x"\n')
    (proj / 'src' / 'server.py').write_text('a = 1\ndef handle():\n    pass\nb = 2\n' + 'x = 0\n' * 10)
    (git / 'other.py').write_text('1\n2\n')
    d = proj / 'docs'
    d.mkdir()
    (d / 'a.md').write_text(
        '`src/server.py:2` ok\n'
        '`server.py:2` basename ok\n'
        '`src/server.py:2` (`def handle`) good snippet\n'
        '`src/server.py:2` "nowhere_text"\n'
        '`src/server.py:99` out of range\n'
        '`app/src/server.py:2` from git toplevel\n'
        '`other.py:1` git toplevel file\n'
        '`nope.py:1` missing\n')
    pr = c.find_project_root(d)
    assert pr == proj, pr
    assert c.find_git_root(d) == git
    w = []
    errs = c.check_docs(d, git, pr, w)
    assert len(errs) == 2, errs
    assert any('out of range' in e for e in errs) and any('nope.py' in e for e in errs), errs
    assert len(w) == 1 and 'nowhere_text' in w[0], w
    # explicit root: refs written from the subfolder resolve even when .git is higher up
    errs2 = c.check_docs(d, git, proj, [])
    assert errs2 == errs
print('ok: project root, git toplevel, basename and snippet checks')
