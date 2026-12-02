#!/usr/bin/env python3
"""Prepare two full checkouts and external dependencies; never render or publish."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "TOOLCHAIN/SYSTEM/scripts/python"))
from front_test_environment import probe_python_dependencies

REPOS = {'kit-builder': 'https://github.com/mojeroshd/kit-builder.git',
         'studio': 'https://github.com/mojeroshd/studio.git'}
NAME = 'Notion AI'
EMAIL = 'notion-ai@users.noreply.github.com'
REFSPEC = '+refs/heads/*:refs/remotes/origin/*'
HELPER = ('!f() { protocol=; host=; while IFS= read -r line; do '
          'case "$line" in protocol=*) protocol=${line#protocol=};; host=*) host=${line#host=};; esac; done; '
          '[ "$protocol" = https ] && [ "$host" = github.com ] && '
          'printf "username=x-access-token\\npassword=%s\\n" "$KIT_GITHUB_TOKEN"; }; f')
PY_EXTRAS = ('pytest==8.4.2', 'responses==0.26.3', 'Pillow==13.0.0',
             'numpy==2.5.4', 'opencv-python-headless==5.0.0.93')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def command(args, cwd=None, env=None):
    result = subprocess.run(args, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if result.returncode:
        # Commands and output can contain secrets; never echo them on failure.
        raise ValueError(f'{Path(args[0]).name} failed (exit {result.returncode}); inspect access and prerequisites')
    return result.stdout.strip()


def git(repo, *args):
    return command(['git', '-C', str(repo), *args])


def git_auth(secret, *args, cwd=None):
    token = secret.read_text(encoding='utf-8').strip()
    require(token and '\n' not in token and '\r' not in token, 'Invalid setup token file')
    env = {k: v for k, v in os.environ.items() if not k.startswith(('GIT_TRACE', 'GIT_CONFIG', 'GIT_DIR', 'GIT_WORK_TREE'))}
    env.update(KIT_GITHUB_TOKEN=token, GIT_TERMINAL_PROMPT='0')
    return command(['git', '-c', 'credential.helper=', '-c', 'credential.helper='+HELPER, *args], cwd=cwd, env=env)


def canonical_workspace(workspace):
    root = Path(workspace).expanduser().resolve(strict=True)
    require(root.is_dir(), 'Workspace must be an existing directory')
    check = subprocess.run(['git', '-C', str(root), 'rev-parse', '--show-toplevel'],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    require(check.returncode != 0, 'Workspace must be outside every Git checkout')
    return root


def no_link(path):
    for part in (path, *path.parents):
        require(not part.is_symlink(), 'Linked path refused: ' + str(path))


def setup_token(workspace, supplied):
    folder = workspace / '.kit-builder-secrets'
    secret = folder / 'setup-token'
    no_link(folder); no_link(secret)
    if secret.exists():
        require(folder.is_dir() and folder.stat().st_uid == os.getuid() and
                stat.S_IMODE(folder.stat().st_mode) & 0o077 == 0, 'Setup token directory must be owner-only')
        st = secret.stat()
        require(stat.S_ISREG(st.st_mode) and st.st_uid == os.getuid(), 'Existing setup token must be an owner file')
        require(stat.S_IMODE(st.st_mode) == 0o600, 'Existing setup token must have 0600 permissions')
        require(secret.read_text(encoding='utf-8').strip(), 'Existing setup token is empty')
        return secret
    require(supplied is not None, 'Setup token missing; provide --token-file with the owner-supplied file')
    source = Path(supplied).expanduser().resolve(strict=True)
    require(source.is_file(), 'Owner-supplied token file missing')
    value = source.read_text(encoding='utf-8').strip()
    require(value and '\n' not in value and '\r' not in value, 'Owner-supplied token file is invalid')
    if not folder.exists():
        folder.mkdir(mode=0o700)
    require(folder.is_dir() and folder.stat().st_uid == os.getuid(), 'Unsafe setup token directory')
    require(stat.S_IMODE(folder.stat().st_mode) & 0o077 == 0, 'Setup token directory must be owner-only')
    fd = os.open(secret, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0), 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as stream:
        stream.write(value + '\n')
    return secret


def set_local(repo, key, wanted):
    result = subprocess.run(['git', '-C', str(repo), 'config', '--local', '--get', key],
                            capture_output=True, text=True)
    if result.returncode == 1:
        git(repo, 'config', '--local', key, wanted)
    else:
        require(result.returncode == 0 and result.stdout.strip() == wanted,
                'Existing local Git ' + key + ' differs; specify the actual agent identity')


def prepare_repo(root, name, origin, secret, author_name, author_email):
    repo = root / name
    no_link(repo)
    if not repo.exists():
        git_auth(secret, 'clone', '--branch', 'main', origin, str(repo), cwd=root)
    require(repo.is_dir() and (repo / '.git').is_dir(), name + ' is not a full clone')
    require(git(repo, 'remote', 'get-url', 'origin') == origin, name + ' origin differs')
    refspecs = git(repo, 'config', '--get-all', 'remote.origin.fetch').splitlines()
    if REFSPEC not in refspecs:
        require(refspecs == ['+refs/heads/main:refs/remotes/origin/main'],
                name + ' has an unexpected fetch configuration; inspect it first')
        git(repo, 'config', '--local', '--add', 'remote.origin.fetch', REFSPEC)
    if git(repo, 'rev-parse', '--is-shallow-repository') == 'true':
        git_auth(secret, '-C', str(repo), 'fetch', '--unshallow', '--no-write-fetch-head', 'origin', REFSPEC)
    require(git(repo, 'rev-parse', '--is-shallow-repository') == 'false', name + ' remains shallow')
    set_local(repo, 'user.name', author_name)
    set_local(repo, 'user.email', author_email)
    # Only fetch when remote heads actually differ. Avoid FETCH_HEAD and writes on a no-change rerun.
    remote = git_auth(secret, 'ls-remote', '--heads', origin, cwd=repo)
    heads = {r.split('\t', 1)[1].removeprefix('refs/heads/'): r.split('\t', 1)[0]
             for r in remote.splitlines() if '\trefs/heads/' in r}
    refs = git(repo, 'for-each-ref', '--format=%(refname:strip=3) %(objectname)', 'refs/remotes/origin')
    local = dict(line.split(' ', 1) for line in refs.splitlines() if ' ' in line)
    if any(local.get(branch) != head for branch, head in heads.items()):
        git_auth(secret, '-C', str(repo), 'fetch', '--no-write-fetch-head', 'origin', REFSPEC)
    return repo


def install_hooks(repo, hooks):
    """Point this clone's core.hooksPath at its tracked hooks.

    Audit 2026-11-22, item R: the kit pre-push hook runs the gate
    suites before a push; Studio's tracked .githooks/pre-commit
    existed for months without ever running because no clone had
    hooksPath set. This binds only clones on machines where the
    bootstrap ran — stated honestly in docs/RUNBOOK.md; it is not
    a server-side guarantee.
    """
    require(hooks.is_dir(), 'Hooks directory missing: ' + str(hooks))
    # Only write when the binding is missing or different: a config
    # write rewrites .git/config even for an unchanged value, which
    # breaks the second run's byte-and-mtime idempotency (the same
    # no-change discipline as the fetch path above).
    current = subprocess.run(['git', '-C', str(repo), 'config', '--local', '--get', 'core.hooksPath'],
                             capture_output=True, text=True)
    if current.returncode != 0 or current.stdout.strip() != str(hooks):
        git(repo, 'config', '--local', 'core.hooksPath', str(hooks))


def safe_link(link, target):
    if link.is_symlink():
        require(link.resolve(strict=True) == target.resolve(strict=True), 'Existing dependency link points elsewhere: '+str(link))
    else:
        require(not link.exists(), 'Existing dependency path is not a managed link: '+str(link))
        link.symlink_to(target, target_is_directory=True)


def ignore_local_link(repo, name):
    # A trailing-slash .gitignore rule ignores directories, not symlinks.
    # Use clone-local excludes, preserving existing user entries and tracked files.
    require(not git(repo, 'ls-files', '--', name), 'Dependency path is tracked: '+name)
    exclude = repo / '.git/info/exclude'
    no_link(exclude)
    original = exclude.read_text() if exclude.exists() else ''
    entry = '/' + name
    if entry not in original.splitlines():
        with exclude.open('a', encoding='utf-8') as stream:
            if original and not original.endswith('\n'):
                stream.write('\n')
            stream.write(entry+'\n')
    result = subprocess.run(['git', '-C', str(repo), 'check-ignore', '-q', name])
    require(result.returncode == 0, 'Dependency link is not ignored: '+name)


def installed_marker(directory, spec):
    marker = directory / '.bootstrap-spec.json'
    if marker.exists():
        require(not marker.is_symlink() and json.loads(marker.read_text()) == spec,
                'Dependency lock or interpreter changed; preserve existing installation and use a fresh workspace')
        return True
    require(not directory.exists(), 'Incomplete dependency directory; preserve it and use a fresh workspace')
    return False


def verify_dependencies(python, node_modules, req):
    expected = [line.strip() for line in req.read_text().splitlines()
                if line.strip() and not line.lstrip().startswith('#')] + list(PY_EXTRAS)
    with tempfile.TemporaryDirectory(prefix='bootstrap-python-probe-') as td:
        result = probe_python_dependencies(req.parents[3], Path(td), dependency_dir=python, expected=expected)
    require(result.returncode == 0, 'Python dependency version, location or import verification failed')
    require((node_modules / '.bin/remotion').exists(), 'Remotion installation missing')
    browser = node_modules / '.remotion/chrome-headless-shell/linux64/chrome-headless-shell-linux64/chrome-headless-shell'
    require(browser.is_file() and os.access(browser, os.X_OK), 'Remotion browser missing')


def install_dependencies(root, kit, studio):
    deps = root / 'dependencies'
    no_link(deps)
    deps.mkdir(exist_ok=True)
    req = kit / 'TOOLCHAIN/SYSTEM/config/shared/front-requirements.lock'
    pkg = studio / 'package.json'
    lock = studio / 'package-lock.json'
    spec = {'python_lock_sha256': hashlib.sha256(req.read_bytes()).hexdigest(),
            'studio_package_sha256': hashlib.sha256(pkg.read_bytes()).hexdigest(),
            'studio_lock_sha256': hashlib.sha256(lock.read_bytes()).hexdigest(),
            'python': list(sys.version_info[:2]), 'python_extras': list(PY_EXTRAS)}
    target = deps / 'runtime'
    if not installed_marker(target, spec):
        target.mkdir(mode=0o700)
        python = target / 'python'
        node = target / 'studio-node'
        node.mkdir()
        shutil.copyfile(pkg, node / 'package.json')
        shutil.copyfile(lock, node / 'package-lock.json')
        env = {k: v for k, v in os.environ.items() if not any(x in k.upper() for x in ('TOKEN', 'API_KEY', 'PASSWORD', 'SECRET', 'AUTH'))}
        env.update(PYTHONDONTWRITEBYTECODE='1', PIP_DISABLE_PIP_VERSION_CHECK='1',
                   NPM_CONFIG_USERCONFIG=str(target / 'user.npmrc'), NPM_CONFIG_GLOBALCONFIG=str(target / 'global.npmrc'))
        command([sys.executable, '-B', '-m', 'pip', 'install', '--target', str(python), '-r', str(req), *PY_EXTRAS], env=env)
        npm_output = command(['npm', 'ci', '--no-fund'], cwd=node, env=env)
        if re.search(r'vulnerabilit', npm_output, re.I):
            print('npm audit: warnings reported; see npm audit without upgrading locked packages')
        command([str(node / 'node_modules/.bin/remotion'), 'browser', 'ensure'], cwd=node, env=env)
        verify_dependencies(python, node / 'node_modules', req)
        (target / '.bootstrap-spec.json').write_bytes((json.dumps(spec, sort_keys=True, indent=2)+'\n').encode("utf-8"))
    python = target / 'python'
    node_modules = target / 'studio-node/node_modules'
    require(python.is_dir(), 'Installed Python dependencies missing')
    verify_dependencies(python, node_modules, req)
    return python, node_modules


def write_once(path, content):
    if path.exists():
        require(path.read_text() == content, 'Existing bootstrap activation differs; preserve it and use a fresh workspace')
    else:
        path.write_bytes((content).encode("utf-8"))


def bootstrap(workspace, token_file=None, repositories=None, author_name=NAME, author_email=EMAIL):
    workspace = canonical_workspace(workspace)
    require(author_name.strip() and re.fullmatch(r'[^\s@]+@[^\s@]+', author_email), 'Provide a real agent Git identity')
    secret = setup_token(workspace, token_file)
    print('token: ready (owner-only, outside checkouts)')
    root = workspace / 'kit-sandbox'
    no_link(root)
    root.mkdir(exist_ok=True)
    print('workspace: '+str(root))
    for binary in ('git', 'python3', 'node', 'npm', 'ffmpeg', 'ffprobe', 'openssl'):
        require(shutil.which(binary) is not None, 'Missing prerequisite: '+binary)
    require(sys.version_info[:2] == (3, 13), 'Python 3.13 is required')
    node = command(['node', '--version'])
    require(re.match(r'^v(\d+)', node) and int(node[1:].split('.')[0]) >= 22, 'Node 22+ is required')
    print('prerequisites: Python 3.13, Node 22+, git, npm, ffmpeg, ffprobe and OpenSSL available')
    repos = repositories or REPOS
    require(set(repos) == set(REPOS), 'Both repository origins required')
    kit = prepare_repo(root, 'kit-builder', repos['kit-builder'], secret, author_name, author_email)
    print('kit-builder: full clone '+str(kit))
    studio = prepare_repo(root, 'studio', repos['studio'], secret, author_name, author_email)
    print('studio: full clone '+str(studio))
    install_hooks(kit, kit / 'scripts' / 'hooks')
    install_hooks(studio, studio / '.githooks')
    print('git hooks: core.hooksPath installed in both clones (binds only these clones)')
    print('git identity: '+author_name+' <'+author_email+'> (local only)')
    python, node_modules = install_dependencies(root, kit, studio)
    ignore_local_link(kit, 'test-deps')
    ignore_local_link(studio, 'node_modules')
    safe_link(kit / 'test-deps', python)
    safe_link(studio / 'node_modules', node_modules)
    print('dependencies: external, linked to both checkouts')
    activate = root / 'activate.sh'
    content = ('# Source for this shell; no credentials are stored here.\n'
               + 'export PYTHONPATH='+shlex.quote(str(python))+'${PYTHONPATH:+:$PYTHONPATH}\n'
               + 'export PATH='+shlex.quote(str(node_modules / '.bin'))+':$PATH\n')
    write_once(activate, content)
    print('shell: source '+shlex.quote(str(activate)))
    print('git credentials: python3 -B '+shlex.quote(str(kit / 'scripts/bootstrap_sandbox.py'))+' git --workspace '+shlex.quote(str(workspace))+' --repo kit-builder -- fetch origin')
    print('studio inputs: verify and stage each required handoff separately; no render approval inferred')
    return {'root': str(root), 'token_file': str(secret)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    if argv is None:
        argv = sys.argv[1:]
    if argv and argv[0] == 'git':
        p = argparse.ArgumentParser(description='Run one Git command with scoped token credentials')
        p.add_argument('--workspace', default='/data');p.add_argument('--repo', choices=tuple(REPOS), required=True)
        p.add_argument('git_args', nargs=argparse.REMAINDER)
        a = p.parse_args(argv[1:]); args = a.git_args
        if args and args[0] == '--': args = args[1:]
        require(args and args[0] in ('fetch', 'pull', 'push', 'ls-remote'),
                'Only fetch, pull, push, and ls-remote are supported by the credentialed route')
        ws = canonical_workspace(a.workspace);repo = ws / 'kit-sandbox' / a.repo
        no_link(repo);require(repo.is_dir(), 'Repository missing; run bootstrap first')
        secret = setup_token(ws, None)
        output = git_auth(secret, '-C', str(repo), *args, cwd=repo)
        if output: print(output)
        return
    parser.add_argument('--workspace', default='/data')
    parser.add_argument('--token-file', help='Owner-supplied token file; required only when setup token is missing')
    parser.add_argument('--git-name', default=NAME, help='Actual agent name for local commits')
    parser.add_argument('--git-email', default=EMAIL, help='Actual agent email for local commits')
    a = parser.parse_args(argv)
    bootstrap(a.workspace, a.token_file, author_name=a.git_name, author_email=a.git_email)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        print('FAIL: '+str(exc), file=sys.stderr)
        sys.exit(1)
