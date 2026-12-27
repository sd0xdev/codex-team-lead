#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Install this checkout's Codex skill. No downloads, credentials, or CLI changes."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import sys
import tempfile
import uuid

NAME = 'codex-team-lead'
LEGACY_NAME = 'codex-dev-team'
ROOT = Path(__file__).resolve().parent
SKILLS = ROOT / 'skills'
# Shared by both names and by earlier installers, so they never run at the same time.
LOCK = '.codex-dev-team-install.lock'


def contents(root):
    result = {}
    for p in sorted(root.rglob('*')):
        if p.is_symlink():
            raise ValueError(f'Refusing symlink in skill: {p}')
        if '__pycache__' in p.parts or p.name.endswith('.pyc'):
            continue
        if p.is_file():
            result[str(p.relative_to(root))] = (hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_mode & 0o111)
    return result


def installed(target, name):
    return os.path.lexists(target / name)


def choose_name(target):
    """Keep a lone installation under the old name instead of adding a duplicate."""
    return LEGACY_NAME if installed(target, LEGACY_NAME) and not installed(target, NAME) else NAME


def install(target, update=False, dry_run=False, name=None):
    target = Path(target).expanduser().absolute()
    requested = name
    name = requested or choose_name(target)
    if name not in (NAME, LEGACY_NAME):
        raise ValueError(f'Unknown skill name: {name}')
    result = place(target, name, requested is None, update, dry_run)
    other = LEGACY_NAME if name == NAME else NAME
    if installed(target, other):
        result['also_installed'] = str(target / other)
    return result


def place(target, name, automatic, update, dry_run):
    source = SKILLS / name
    destination = target / name
    if target.is_symlink() or destination.is_symlink():
        raise ValueError('Refusing a symlink target or existing skill; choose the real skills directory explicitly.')
    if not (source / 'SKILL.md').is_file():
        raise ValueError('Missing packaged SKILL.md')
    source_contents = contents(source)
    if destination.exists():
        if not destination.is_dir():
            raise ValueError(f'Destination is not a directory: {destination}')
        if contents(destination) == source_contents:
            return {'status': 'already_current', 'path': str(destination)}
        if not update:
            hint = f' To install the new name beside it, use --name {NAME}.' if automatic and name == LEGACY_NAME else ''
            raise ValueError(f'{destination} differs; use --update to back it up and replace it.{hint}')
    if dry_run:
        return {'status': 'would_update' if destination.exists() else 'would_install', 'path': str(destination)}
    target.mkdir(parents=True, exist_ok=True)
    # Serialize installers; never take over a lock left by another process.
    lock = target / LOCK
    fd = os.open(lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    os.close(fd)
    stage = None
    backup = None
    try:
        # Recheck after acquiring the lock in case another installer completed.
        if automatic and choose_name(target) != name:
            raise ValueError('Installed skills changed during this run; rerun after inspecting them.')
        if destination.is_symlink():
            raise ValueError('Destination became a symlink')
        if destination.exists() and contents(destination) == source_contents:
            return {'status': 'already_current', 'path': str(destination)}
        if destination.exists() and not update:
            raise ValueError('Destination appeared; rerun with --update after inspecting it.')
        stage = Path(tempfile.mkdtemp(prefix=f'.{name}-stage-', dir=target))
        shutil.copytree(source, stage, dirs_exist_ok=True, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        if contents(stage) != source_contents:
            raise ValueError('Staged copy failed verification')
        if destination.exists():
            backup_root = target.parent / f'.{name}-backups'
            if backup_root.is_symlink():
                raise ValueError('Refusing a symlink backup directory')
            backup_root.mkdir(mode=0o700, exist_ok=True)
            stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
            backup = backup_root / (stamp + '-' + uuid.uuid4().hex[:8])
            destination.rename(backup)
        try:
            stage.rename(destination)
            stage = None
        except OSError:
            if backup is not None and not destination.exists():
                backup.rename(destination)
            raise
        result = {'status': 'updated' if backup else 'installed', 'path': str(destination)}
        if backup:
            result['backup'] = str(backup)
        return result
    finally:
        if stage is not None:
            shutil.rmtree(stage)
        lock.unlink()


def default_target():
    """Refuse to add a duplicate when the only copy is where Codex's own installer puts it."""
    target = Path.home() / '.agents' / 'skills'
    codex = Path(os.environ.get('CODEX_HOME') or Path.home() / '.codex').expanduser() / 'skills'
    found = [any(installed(root, name) for name in (NAME, LEGACY_NAME)) for root in (target, codex)]
    if found == [False, True]:
        raise ValueError(f'Already installed in {codex}. Add --target {shlex.quote(str(codex))} to use that copy, '
                         f'or --target {shlex.quote(str(target))} to install another one.')
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', type=Path, help='Skills root (default: ~/.agents/skills)')
    parser.add_argument('--name', choices=(NAME, LEGACY_NAME), help=f'Skill name to install (default: {NAME}, or {LEGACY_NAME} if only that is already installed)')
    parser.add_argument('--update', action='store_true', help='Back up and replace a differing existing installation')
    parser.add_argument('--dry-run', action='store_true', help='Inspect only; do not create directories or modify files')
    args = parser.parse_args()
    try:
        print(json.dumps(install(args.target or default_target(), args.update, args.dry_run, args.name), indent=2))
    except (OSError, ValueError) as error:
        print(f'Install failed: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
