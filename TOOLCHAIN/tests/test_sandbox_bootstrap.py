"""Offline sandbox bootstrap behavior with real disposable Git repositories."""
from pathlib import Path
import contextlib
import hashlib
import importlib.util
import io
import os
import stat
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / 'scripts/bootstrap_sandbox.py'


def git(cwd, *args):
    return subprocess.run(['git', '-C', str(cwd), *args], check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True).stdout.strip()


def module():
    spec = importlib.util.spec_from_file_location('sandbox_bootstrap_test', SCRIPT)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


class SandboxBootstrap(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name).resolve()
        self.origins = {}
        for name in ('kit-builder',):
            source = self.base / ('src-' + name)
            source.mkdir()
            subprocess.run(['git', 'init', '-q', '-b', 'main', str(source)], check=True)
            git(source, 'config', 'user.name', 'Fixture Agent')
            git(source, 'config', 'user.email', 'fixture@example.invalid')
            (source / 'README.md').write_text('fixture\n')
            (source / '.gitignore').write_text('test-deps/\nnode_modules/\n')
            p = source / 'TOOLCHAIN/SYSTEM/config/shared'
            p.mkdir(parents=True)
            (p / 'front-requirements.lock').write_text('# fixture\n')
            # The pinned Node runtime definition is vendored in
            # the kit checkout since 2026-12-05 (it was read from
            # a Studio checkout before); the fixture carries the
            # pair at the path install_dependencies reads.
            vendored = source / 'TOOLCHAIN/FROZEN_FORMAT_V1/bootstrap'
            vendored.mkdir(parents=True)
            (vendored / 'package.json').write_text('{"name":"fixture","version":"1.0.0"}\n')
            (vendored / 'package-lock.json').write_text('{"name":"fixture","version":"1.0.0","lockfileVersion":3,"packages":{"":{"name":"fixture","version":"1.0.0"}}}\n')
            # The bootstrap installs the clone's tracked
            # hooks (audit item R, 9683bb4): the fixture
            # repo must carry the directory it points
            # core.hooksPath at.
            hooks = source / 'scripts/hooks'
            hooks.mkdir(parents=True)
            (hooks / 'pre-push').write_text('#!/bin/sh\n# fixture hook\n')
            git(source, 'add', '.')
            git(source, 'commit', '-qm', 'fixture')
            git(source, 'branch', 'task/already-existing')
            bare = self.base / (name + '.git')
            subprocess.run(['git', 'clone', '-q', '--bare', str(source), str(bare)], check=True)
            self.origins[name] = str(bare)
        self.token = self.base / 'owner-token'
        self.token.write_text('github_pat_TEST_ONLY_FIXTURE\n')
        os.chmod(self.token, 0o600)
        self.workspace = self.base / 'workspace'
        self.workspace.mkdir()

    def fake_install(self, *args, **kwargs):
        # Isolation only: the separate live integration exercises actual installers.
        boot = args[0]
        py = boot / 'dependencies/python'
        node = boot / 'dependencies/node/node_modules'
        py.mkdir(parents=True, exist_ok=True)
        node.mkdir(parents=True, exist_ok=True)
        return py, node

    def run_boot(self, token):
        m = module()
        with patch.object(m, 'install_dependencies', side_effect=self.fake_install), contextlib.redirect_stdout(io.StringIO()):
            return m.bootstrap(self.workspace, token, self.origins)

    def test_fresh_full_clones_token_permissions_identity_and_paths(self):
        result = self.run_boot(self.token)
        root = Path(result['root'])
        self.assertEqual(root, (self.workspace / 'kit-sandbox').resolve())
        secret = self.workspace / '.kit-builder-secrets/setup-token'
        self.assertEqual(stat.S_IMODE(secret.stat().st_mode), 0o600)
        self.assertEqual(secret.read_text(), self.token.read_text())
        for name in self.origins:
            checkout = root / name
            self.assertEqual(git(checkout, 'rev-parse', '--is-shallow-repository'), 'false')
            self.assertEqual(git(checkout, 'config', '--get', 'remote.origin.fetch'), '+refs/heads/*:refs/remotes/origin/*')
            self.assertTrue(git(checkout, 'rev-parse', '--verify', 'refs/remotes/origin/task/already-existing'))
            self.assertEqual(git(checkout, 'config', '--local', '--get', 'user.name'), 'Notion AI')
            self.assertEqual(git(checkout, 'config', '--local', '--get', 'user.email'), 'notion-ai@users.noreply.github.com')
            self.assertTrue((checkout / 'test-deps').is_symlink())
            self.assertEqual(git(checkout, 'status', '--porcelain'), '')

    def test_second_run_is_byte_and_mtime_idempotent(self):
        self.run_boot(self.token)
        def snapshot():
            return {str(p.relative_to(self.workspace)): (p.lstat().st_mode, p.lstat().st_size, p.lstat().st_mtime_ns, os.readlink(p) if p.is_symlink() else None, hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() and not p.is_symlink() else None)
                    for p in self.workspace.rglob('*')}
        before = snapshot()
        self.run_boot(None)
        self.assertEqual(before, snapshot())

    def test_missing_openssl_is_reported_before_cloning(self):
        m = module()
        original_which = m.shutil.which
        def which(name):
            return None if name == 'openssl' else original_which(name)
        with patch.object(m.shutil, 'which', side_effect=which), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(ValueError, 'Missing prerequisite: openssl'):
                m.bootstrap(self.workspace, self.token, self.origins)
        self.assertFalse((self.workspace / 'kit-sandbox/kit-builder').exists())

    def test_printed_git_command_uses_selected_workspace(self):
        m = module()
        output = io.StringIO()
        with patch.object(m, 'install_dependencies', side_effect=self.fake_install), contextlib.redirect_stdout(output):
            m.bootstrap(self.workspace, self.token, self.origins)
        self.assertIn(' git --workspace ' + str(self.workspace) + ' --repo kit-builder -- fetch origin', output.getvalue())

    def test_single_branch_clone_is_repaired(self):
        root = self.workspace / 'kit-sandbox'
        root.mkdir()
        for name, origin in self.origins.items():
            subprocess.run(['git', 'clone', '-q', '--single-branch', '--branch', 'main', origin, str(root / name)], check=True)
        self.run_boot(self.token)
        for name in self.origins:
            self.assertIn('+refs/heads/*:refs/remotes/origin/*', git(root / name, 'config', '--get-all', 'remote.origin.fetch').splitlines())
            self.assertTrue(git(root / name, 'rev-parse', '--verify', 'refs/remotes/origin/task/already-existing'))

    def test_credential_helper_only_serves_github_https(self):
        m = module()
        env = dict(os.environ, KIT_GITHUB_TOKEN='fixture-only-secret', GIT_TERMINAL_PROMPT='0')
        def fill(host, protocol):
            return subprocess.run(['git', '-c', 'credential.helper=', '-c', 'credential.helper='+m.HELPER,
                                   'credential', 'fill'], input=f'protocol={protocol}\nhost={host}\n\n',
                                  env=env, capture_output=True, text=True)
        self.assertIn('password=fixture-only-secret', fill('github.com', 'https').stdout)
        self.assertNotIn('fixture-only-secret', fill('example.invalid', 'https').stdout)
        self.assertNotIn('fixture-only-secret', fill('github.com', 'http').stdout)

    def test_missing_token_fails_early_and_clearly(self):
        m = module()
        with self.assertRaisesRegex(ValueError, 'token.*missing|missing.*token'):
            with contextlib.redirect_stdout(io.StringIO()):
                m.bootstrap(self.workspace, None, self.origins)
        self.assertFalse((self.workspace / 'kit-sandbox').exists())
        self.assertFalse((self.workspace / '.kit-builder-secrets').exists())

    def test_only_kit_builder_is_pinned(self):
        # Studio retirement (2026-12-05): the bootstrap pins the
        # kit-builder origin only; a repository set carrying any
        # other repo (the retired Studio included) is refused.
        m = module()
        self.assertEqual(set(m.REPOS), {'kit-builder'})
        widened = dict(self.origins)
        widened['studio'] = str(self.base / 'studio.git')
        with self.assertRaisesRegex(ValueError, 'Unexpected repository set'):
            with contextlib.redirect_stdout(io.StringIO()):
                m.bootstrap(self.workspace, self.token, widened)
        self.assertFalse((self.workspace / 'kit-sandbox/studio').exists())


if __name__ == '__main__':
    unittest.main()
