"""Offline child test environment and Python dependency readiness checks."""
import json
import os
from pathlib import Path
import subprocess
import sys

NETWORK_GUARD = "import socket\ndef denied(*a,**k): raise RuntimeError('Active front-half tests forbid network')\nsocket.socket.connect=denied\nsocket.socket.connect_ex=denied\nsocket.create_connection=denied\nsocket.getaddrinfo=denied\n"


def child_test_environment(toolchain, scratch, environ=None, dependency_dir=None):
    toolchain, scratch = Path(toolchain), Path(scratch)
    scratch.mkdir(parents=True, exist_ok=True)
    (scratch / 'sitecustomize.py').write_text(NETWORK_GUARD)
    env = {k: v for k, v in (os.environ if environ is None else environ).items()
           if not any(s in k.upper() for s in ('API_KEY', 'TOKEN', 'PASSWORD', 'SECRET', 'AUTH', 'YOUTUBE_COOKIE', 'YOUTUBE_VISITOR_DATA'))}
    deps = Path(dependency_dir) if dependency_dir is not None else toolchain.parent / 'test-deps'
    paths = [scratch, deps, toolchain, toolchain/'tests', toolchain/'SYSTEM/scripts/python',
             toolchain/'SYSTEM/scripts/python/production', toolchain/'.front-work/AI1_Research_Agent/TOOLS/youtube-outlier-research-v1.10.1/src']
    env['PYTHONPATH'] = os.pathsep.join(map(str, paths))
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    # TMPDIR joined the redirected set 2026-12-05: suites that
    # honour TMPDIR (tempfile defaults) otherwise wrote into the
    # shared runtime tmp, where 15 GB of accumulated scratch from
    # killed runs filled the volume and killed the E14 samples
    # build (exit 120, no traceback). Child scratch now lands in
    # the caller's own scratch directory, which the caller cleans
    # on exit even when a child is killed.
    for key, name in [('PYTHONUSERBASE','userbase'), ('XDG_CACHE_HOME','cache'), ('MPLCONFIGDIR','matplotlib'), ('HF_HOME','huggingface'), ('TORCH_HOME','torch'), ('TMPDIR','tmp')]:
        location = scratch / name
        location.mkdir(exist_ok=True)
        env[key] = str(location)
    return env


def probe_python_dependencies(toolchain, scratch, python=sys.executable, dependency_dir=None, expected=None, environ=None):
    env = child_test_environment(toolchain, scratch, environ, dependency_dir)
    if expected is None:
        probe = "import importlib,importlib.metadata as m; pairs=[('typer','typer'),('langdetect','langdetect'),('requests','requests'),('yaml','PyYAML'),('dotenv','python-dotenv'),('pytest','pytest')]; [(importlib.import_module(mod),m.version(dist)) for mod,dist in pairs]; print('test runner imports: typer, langdetect, requests, PyYAML, python-dotenv, pytest available')"
        args = [python, '-B', '-c', probe]
    else:
        probe = ('import importlib.metadata as m,json,sys,pathlib; '
                 'root=pathlib.Path(sys.argv[1]).resolve(); specs=json.loads(sys.argv[2]); '
                 '[(lambda d,v: (_ for _ in ()).throw(ValueError(d.metadata["Name"]+" version/location mismatch")) '
                 'if d.version!=v or pathlib.Path(d.locate_file("")).resolve()!=root else None)'
                 '(m.distribution(s.split("==")[0]),s.split("==")[1]) for s in specs]; '
                 'import requests,typer,langdetect,dotenv,yaml,pytest,responses,PIL,numpy,cv2')
        args = [python, '-B', '-c', probe, str(dependency_dir), json.dumps(expected)]
    return subprocess.run(args, cwd=toolchain, env=env, capture_output=True, text=True)
