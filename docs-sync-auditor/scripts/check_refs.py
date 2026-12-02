#!/usr/bin/env python3
"""Verify relative Markdown links and backticked `path:line` refs inside docs/.

Usage: python scripts/check_refs.py <docs_dir> [repo_root] [--root PROJECT_ROOT]
A ref resolves against the project root first (--root; else the nearest folder above docs_dir with a
project manifest), then the git toplevel, then the doc's own folder, then a unique basename under the
project root. A ref may carry a snippet right after it: `path:12` (`symbol`) or `path:12` "text"; the
snippet should appear within 3 lines of the cited range, else a WARN is printed (does not fail).
Exit code 1 when any broken link or out-of-range file:line reference is found.
"""
import argparse, os, re, sys
from pathlib import Path

LINK_RE = re.compile(r'\[[^\]]+\]\((?!https?://|mailto:|#)([^)#\s]+)(?:#[^)]*)?\)')
FILE_LINE_RE = re.compile(r'`([A-Za-z0-9_./\-]+\.[A-Za-z0-9]+):(\d+)(?:-(\d+))?`(?:\s*(?:\(`([^`]+)`\)|"([^"\n]+)"))?')
MANIFESTS = ('pyproject.toml', 'package.json', 'pom.xml', 'go.mod', 'Cargo.toml', 'build.gradle',
             'composer.json', 'Gemfile', 'requirements.txt', 'setup.py')
SKIP_DIRS = {'.git', 'node_modules', '.venv', 'venv', 'dist', 'build', 'target', '__pycache__'}
NEAR = 3


def find_git_root(start: Path) -> Path | None:
    for p in (start, *start.parents):
        if (p / '.git').exists():
            return p
    return None


def find_project_root(docs_dir: Path) -> Path | None:
    for p in docs_dir.parents:
        if any((p / m).exists() for m in MANIFESTS) or any(p.glob('*.csproj')) or any(p.glob('*.sln')):
            return p
    return None


def unique_basename(root: Path, name: str) -> Path | None:
    hits = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        if name in fns:
            hits.append(Path(dp) / name)
            if len(hits) > 1:
                return None
    return hits[0] if hits else None


def resolve(ref: str, md: Path, roots: list[Path], project: Path) -> Path | None:
    for r in [*roots, md.parent]:
        if (r / ref).is_file():
            return r / ref
    if '/' not in ref:
        return unique_basename(project, ref)
    return None


def check_docs(docs_dir: Path, repo_root: Path, project_root: Path | None = None, warnings: list[str] | None = None) -> list[str]:
    errors: list[str] = []
    project = project_root or repo_root
    roots = [project] if project == repo_root else [project, repo_root]
    for md in sorted(docs_dir.rglob('*.md')):
        text = md.read_text(encoding='utf-8')
        for m in LINK_RE.finditer(text):
            rel = m.group(1)
            if not (md.parent / rel).exists():
                errors.append(f'{md}: broken link -> {rel}')
        for m in FILE_LINE_RE.finditer(text):
            ref, line_no = m.group(1), int(m.group(2))
            end_no = int(m.group(3)) if m.group(3) else line_no
            snippet = m.group(4) or m.group(5)
            target = resolve(ref, md, roots, project)
            if target is None:
                errors.append(f'{md}: missing file ref -> {ref}:{line_no}')
                continue
            lines = target.read_text(encoding='utf-8', errors='replace').splitlines()
            if line_no < 1 or end_no < line_no or end_no > len(lines):
                errors.append(f'{md}: line {line_no}-{end_no} out of range (1..{len(lines)}) in {ref}')
            elif snippet is not None and warnings is not None:
                window = '\n'.join(lines[max(0, line_no - 1 - NEAR):end_no + NEAR])
                if snippet not in window:
                    warnings.append(f'{md}: `{snippet}` not found within {NEAR} lines of {ref}:{line_no}')
    return errors


def main() -> int:
    ap = argparse.ArgumentParser(description='Verify relative Markdown links and backticked path:line refs inside docs/.')
    ap.add_argument('docs_dir', help='Path to docs directory')
    ap.add_argument('repo_root', nargs='?', help='Optional repository root (same as --root)')
    ap.add_argument('--root', help='Project root that refs are written relative to (default: nearest manifest folder above docs_dir, else git toplevel)')
    args = ap.parse_args()
    docs_dir = Path(args.docs_dir).resolve()
    explicit = args.root or args.repo_root
    project = Path(explicit).resolve() if explicit else find_project_root(docs_dir)
    git = find_git_root(docs_dir)
    repo_root = git or project or docs_dir.parent
    warns: list[str] = []
    errs = check_docs(docs_dir, repo_root, project or repo_root, warns)
    for w in warns:
        print('WARN', w)
    for e in errs:
        print('FAIL', e)
    print(f'checked {docs_dir} (project root {project or repo_root}): {len(errs)} error(s), {len(warns)} warning(s).')
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main())
