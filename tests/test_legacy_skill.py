# SPDX-License-Identifier: MPL-2.0
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import sync_legacy_skill as sync  # noqa: E402

NAMES = (sync.CURRENT, sync.LEGACY)


class SyncTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        shutil.copytree(ROOT / 'skills', self.root / 'skills', ignore=shutil.ignore_patterns('__pycache__'))
        self.legacy = self.root / 'skills' / sync.LEGACY

    def test_committed_copy_is_current(self):
        self.assertEqual(sync.drift(ROOT), [])

    def test_every_kind_of_drift_is_found_and_repaired(self):
        script = self.legacy / 'scripts' / 'claude_run.py'
        script.write_text('edited by hand')
        (self.legacy / 'LICENSE').unlink()
        (self.legacy / 'extra.md').write_text('stray')
        probe = self.legacy / 'scripts' / 'claude_probe.py'
        probe.chmod(probe.stat().st_mode ^ 0o111)
        (self.root / 'skills' / sync.CURRENT / 'references' / 'added.md').write_text('new')
        names = ['LICENSE', 'extra.md', 'references/added.md', 'scripts/claude_probe.py', 'scripts/claude_run.py']
        self.assertEqual(sync.drift(self.root), names)
        self.assertEqual(sync.sync(self.root), names)
        self.assertEqual(sync.drift(self.root), [])

    def test_a_path_can_change_between_directory_and_file(self):
        templates = self.root / 'skills' / sync.CURRENT / 'assets' / 'templates'
        shutil.rmtree(templates)
        templates.write_text('now a file')
        sync.sync(self.root)
        self.assertEqual((self.legacy / 'assets' / 'templates').read_text(), 'now a file')
        templates.unlink()
        templates.mkdir()
        (templates / 'mission.md').write_text('a directory again')
        sync.sync(self.root)
        self.assertEqual(sync.drift(self.root), [])

    def test_a_missing_copy_is_generated(self):
        shutil.rmtree(self.legacy)
        sync.sync(self.root)
        self.assertEqual(sync.drift(self.root), [])

    def test_a_lost_name_field_is_an_error_not_a_silent_copy(self):
        skill = self.root / 'skills' / sync.CURRENT / 'SKILL.md'
        skill.write_text(skill.read_text().replace(f'name: {sync.CURRENT}', 'name: other'))
        with self.assertRaises(ValueError):
            sync.sync(self.root)
        self.assertTrue((self.legacy / 'SKILL.md').is_file())


class StandaloneTests(unittest.TestCase):
    """Each package must work after an installer copies only its own directory."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.packages = []
        for name in NAMES:
            package = Path(tmp.name).resolve() / name / name
            shutil.copytree(ROOT / 'skills' / name, package, symlinks=True, ignore=shutil.ignore_patterns('__pycache__'))
            self.packages.append(package)

    def test_name_matches_directory(self):
        for package in self.packages:
            with self.subTest(package.name):
                header = (package / 'SKILL.md').read_text().split('---')[1]
                self.assertEqual(re.findall(r'^name: (.+)$', header, re.M), [package.name])

    def test_links_and_files_stay_inside(self):
        for package in self.packages:
            for path in package.rglob('*'):
                self.assertFalse(path.is_symlink(), path)
            for page in package.rglob('*.md'):
                for link in re.findall(r'\]\(([^)#\s]+)[^)]*\)', page.read_text()):
                    if '://' in link:
                        continue
                    with self.subTest(page=str(page.relative_to(package.parent)), link=link):
                        target = (page.parent / link).resolve()
                        self.assertTrue(target.exists())
                        self.assertIn(package, target.parents)

    def test_scripts_start(self):
        for package in self.packages:
            for script in ('claude_run.py', 'claude_wait.py', 'claude_probe.py'):
                with self.subTest(package=package.name, script=script):
                    run = subprocess.run([sys.executable, str(package / 'scripts' / script), '--help'],
                                         cwd=package.parent, capture_output=True, text=True)
                    self.assertEqual(run.returncode, 0, run.stderr)


class ReleaseTests(unittest.TestCase):
    def test_readme_commands_install_this_version(self):
        tag = 'v' + (ROOT / 'VERSION').read_text().strip()
        address = 'https://github.com/sd0xdev/codex-team-lead/tree/([^/]+)/skills/([^/\\s`]+)'
        for page in ('README.md', 'README.zh-TW.md'):
            with self.subTest(page):
                text = (ROOT / page).read_text(encoding='utf-8')
                blocks = '\n'.join(re.findall(r'^```(?:text|bash)\n(.*?)^```', text, re.M | re.S))
                self.assertEqual(re.findall(address, blocks), [(tag, name) for name in NAMES])
                versions = re.findall(r'(?:--branch|origin tag|switch --detach) (\S+)', blocks)
                self.assertEqual(versions, [tag] * 3)


if __name__ == '__main__':
    unittest.main()
