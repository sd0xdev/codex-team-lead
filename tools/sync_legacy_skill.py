#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Generate skills/codex-dev-team from skills/codex-team-lead.

Skill installers copy one directory and follow no links outside it, so the old
name needs a complete copy. Edit only skills/codex-team-lead, then run this.
"""
import argparse
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parent.parent
CURRENT = 'codex-team-lead'
LEGACY = 'codex-dev-team'
# The only differences between the packages. Each line must occur exactly once.
CHANGES = {
    'SKILL.md': (f'\nname: {CURRENT}\n', f'\nname: {LEGACY}\n'),
    'agents/openai.yaml': ('\n  display_name: "Codex Team Lead"\n', f'\n  display_name: "Codex Team Lead ({LEGACY})"\n'),
}


def files(root):
    result = {}
    for path in sorted(root.rglob('*')):
        if path.is_symlink():
            raise ValueError(f'Refusing symlink in skill: {path}')
        if '__pycache__' in path.parts or path.suffix == '.pyc' or not path.is_file():
            continue
        result[path.relative_to(root).as_posix()] = (path.read_bytes(), bool(path.stat().st_mode & 0o111))
    return result


def expected(root):
    result = files(root / 'skills' / CURRENT)
    for name, (old, new) in CHANGES.items():
        data, executable = result[name]
        if data.count(old.encode()) != 1:
            raise ValueError(f'{name}: expected exactly one {old.strip()!r}')
        result[name] = (data.replace(old.encode(), new.encode()), executable)
    return result


def drift(root):
    legacy = root / 'skills' / LEGACY
    if legacy.is_symlink():
        raise ValueError(f'Refusing symlink: {legacy}')
    want, have = expected(root), files(legacy)
    return sorted(name for name in want.keys() | have.keys() if want.get(name) != have.get(name))


def sync(root):
    changed = drift(root)
    if not changed:
        return changed
    want = expected(root)
    legacy = root / 'skills' / LEGACY
    # Rebuild it whole, so a path can change between file and directory.
    if legacy.exists():
        shutil.rmtree(legacy)
    for name, (data, executable) in want.items():
        path = legacy / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        path.chmod(0o755 if executable else 0o644)
    return changed


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', action='store_true', help='Report differences without writing; exit 1 if any')
    args = parser.parse_args()
    try:
        changed = drift(ROOT) if args.check else sync(ROOT)
    except (KeyError, OSError, ValueError) as error:
        print(f'Sync failed: {error}', file=sys.stderr)
        return 1
    for name in changed:
        print(('differs: ' if args.check else 'updated: ') + name)
    if args.check and changed:
        print('Edit skills/codex-team-lead, then run: python3 tools/sync_legacy_skill.py', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
