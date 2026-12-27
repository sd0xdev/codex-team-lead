# SPDX-License-Identifier: MPL-2.0
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch
import install


class InstallTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        skills = self.root / 'checkout' / 'skills'
        for name in (install.NAME, install.LEGACY_NAME):
            (skills / name).mkdir(parents=True)
            (skills / name / 'SKILL.md').write_text(f'name: {name}')
        self.source = skills / install.NAME
        self.legacy_source = skills / install.LEGACY_NAME
        (self.source / 'script.py').write_text('print(1)')
        (self.source / 'script.py').chmod(0o755)
        self.target = self.root / 'profile' / 'skills'
        self.patch = patch.object(install, 'SKILLS', skills)
        self.patch.start()
        self.addCleanup(self.patch.stop)

    def test_fresh_install_and_idempotence(self):
        result = install.install(self.target)
        self.assertEqual(result['status'], 'installed')
        self.assertEqual(install.contents(Path(result['path'])), install.contents(self.source))
        self.assertEqual(install.install(self.target)['status'], 'already_current')

    def test_dry_run_has_no_side_effects(self):
        self.assertEqual(install.install(self.target, dry_run=True)['status'], 'would_install')
        self.assertFalse(self.target.exists())

    def test_update_preserves_local_changes_and_unrelated_skills(self):
        install.install(self.target)
        dest = self.target / install.NAME
        (dest / 'custom.txt').write_text('local change')
        other = self.target / 'unrelated'
        other.mkdir()
        (other / 'SKILL.md').write_text('keep')
        with self.assertRaises(ValueError):
            install.install(self.target)
        result = install.install(self.target, update=True)
        self.assertEqual((Path(result['backup']) / 'custom.txt').read_text(), 'local change')
        self.assertEqual(install.contents(dest), install.contents(self.source))
        self.assertEqual((other / 'SKILL.md').read_text(), 'keep')

    def test_symlinks_are_not_followed(self):
        self.target.mkdir(parents=True)
        (self.target / install.NAME).symlink_to(self.source, target_is_directory=True)
        with self.assertRaises(ValueError):
            install.install(self.target, update=True)
        self.assertEqual((self.source / 'SKILL.md').read_text(), 'name: codex-team-lead')

    def test_source_symlinks_are_rejected(self):
        (self.source / 'alias').symlink_to(self.source / 'SKILL.md')
        with self.assertRaises(ValueError):
            install.install(self.target)

    def test_locked_install_does_not_modify_destination(self):
        install.install(self.target)
        (self.source / 'new').write_text('new version')
        (self.target / install.LOCK).write_text('busy')
        with self.assertRaises(FileExistsError):
            install.install(self.target, update=True)
        self.assertFalse((self.target / install.NAME / 'new').exists())

    def test_failed_replacement_restores_backup(self):
        install.install(self.target)
        dest = self.target / install.NAME
        (dest / 'custom.txt').write_text('preserve me')
        original = Path.rename
        def rename(path, target):
            if path.name.startswith(f'.{install.NAME}-stage-'):
                raise OSError('simulated replacement failure')
            return original(path, target)
        with patch.object(Path, 'rename', rename), self.assertRaises(OSError):
            install.install(self.target, update=True)
        self.assertEqual((dest / 'custom.txt').read_text(), 'preserve me')
        self.assertFalse((self.target / install.LOCK).exists())

    def old_install(self):
        """An installation made by a release that knew only the old name."""
        old = self.target / install.LEGACY_NAME
        old.mkdir(parents=True)
        (old / 'SKILL.md').write_text('old release')
        (old / 'custom.txt').write_text('local change')
        return old

    def test_both_names_install_alone(self):
        for name in (install.NAME, install.LEGACY_NAME):
            with self.subTest(name):
                target = self.root / name / 'skills'
                result = install.install(target, name=name)
                self.assertEqual([p.name for p in target.iterdir()], [name])
                self.assertEqual((Path(result['path']) / 'SKILL.md').read_text(), f'name: {name}')
                self.assertNotIn('also_installed', result)
                # A later run without --name keeps using what is there.
                self.assertEqual(install.install(target)['status'], 'already_current')
                self.assertEqual([p.name for p in target.iterdir()], [name])

    def test_update_keeps_a_lone_old_name_in_place(self):
        old = self.old_install()
        with self.assertRaisesRegex(ValueError, '--update.*--name codex-team-lead'):
            install.install(self.target)
        self.assertEqual(install.install(self.target, update=True, dry_run=True), {'status': 'would_update', 'path': str(old)})
        self.assertEqual((old / 'SKILL.md').read_text(), 'old release')
        result = install.install(self.target, update=True)
        self.assertEqual(result['path'], str(old))
        self.assertEqual((old / 'SKILL.md').read_text(), 'name: codex-dev-team')
        backup = Path(result['backup'])
        self.assertEqual(backup.parent, self.target.parent / '.codex-dev-team-backups')
        self.assertEqual((backup / 'SKILL.md').read_text(), 'old release')
        self.assertEqual((backup / 'custom.txt').read_text(), 'local change')
        self.assertFalse((self.target / install.NAME).exists())

    def test_names_side_by_side_are_changed_separately(self):
        old = self.old_install()
        result = install.install(self.target, name=install.NAME)
        self.assertEqual(result['also_installed'], str(old))
        self.assertEqual((old / 'custom.txt').read_text(), 'local change')
        (self.source / 'new').write_text('next version')
        self.assertEqual(install.install(self.target, update=True)['path'], str(self.target / install.NAME))
        self.assertEqual((old / 'SKILL.md').read_text(), 'old release')
        install.install(self.target, update=True, name=install.LEGACY_NAME)
        self.assertEqual((old / 'SKILL.md').read_text(), 'name: codex-dev-team')

    def test_old_name_symlink_is_not_followed_or_duplicated(self):
        self.target.mkdir(parents=True)
        (self.target / install.LEGACY_NAME).symlink_to(self.root / 'missing')
        for update in (False, True):
            with self.subTest(update=update), self.assertRaises(ValueError):
                install.install(self.target, update=update)
        self.assertEqual([p.name for p in self.target.iterdir()], [install.LEGACY_NAME])

    def test_other_installer_adding_a_name_stops_the_run(self):
        real = install.os.open
        def race(path, *args):
            fd = real(path, *args)
            self.old_install_beside_lock()
            return fd
        with patch.object(install.os, 'open', race), self.assertRaisesRegex(ValueError, 'changed during this run'):
            install.install(self.target)
        self.assertFalse((self.target / install.NAME).exists())
        self.assertFalse((self.target / install.LOCK).exists())

    def run_main(self, home, *args, **env):
        out, err = io.StringIO(), io.StringIO()
        environment = {'HOME': str(home), **env}
        with patch.dict(os.environ, environment, clear=True), patch.object(sys, 'argv', ['install.py', *args]), \
                redirect_stdout(out), redirect_stderr(err):
            return install.main(), out.getvalue(), err.getvalue()

    def test_default_root_does_not_duplicate_a_codex_home_installation(self):
        home = self.root / 'home'
        agents = home / '.agents' / 'skills'
        for env in ({}, {'CODEX_HOME': str(self.root / 'custom codex')}):
            codex = Path(env.get('CODEX_HOME', home / '.codex')) / 'skills'
            (codex / install.LEGACY_NAME).mkdir(parents=True)
            with self.subTest(env=env):
                code, _, error = self.run_main(home, '--update', **env)
                self.assertEqual(code, 1)
                self.assertIn(f'--target {install.shlex.quote(str(codex))} ', error)
                self.assertFalse(agents.exists())
        code, output, _ = self.run_main(home, '--update', '--target', str(codex))
        self.assertEqual((code, 'updated' in output), (0, True))
        # An existing copy in the default root is still updated there.
        (agents / install.LEGACY_NAME).mkdir(parents=True)
        code, output, _ = self.run_main(home, '--update')
        self.assertEqual((code, str(agents / install.LEGACY_NAME) in output), (0, True))

    def test_default_root_for_a_new_user(self):
        home = self.root / 'home'
        self.assertEqual(self.run_main(home)[0], 0)
        self.assertTrue((home / '.agents' / 'skills' / install.NAME / 'SKILL.md').is_file())

    def old_install_beside_lock(self):
        (self.target / install.LEGACY_NAME).mkdir()


if __name__ == '__main__':
    unittest.main()
