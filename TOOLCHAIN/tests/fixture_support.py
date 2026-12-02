"""Materialize immutable Phase 1 fixtures without storing duplicate binary aliases.

Only disposable copies gain historical path aliases. Sealed source documents,
receipts and exporters are never rewritten to accommodate repository layout.
"""
import atexit
import contextlib
import hashlib
import sys
from unittest.mock import patch
from functools import cache
import json
from pathlib import Path
import shutil
import tempfile

FIXTURES = Path(__file__).resolve().parents[2] / 'tests' / 'fixtures'


def copy_project(name, destination):
    config = json.loads((FIXTURES / 'projects.json').read_text())[name]
    source = FIXTURES / config['directory']
    destination = Path(destination)
    shutil.copytree(source, destination)
    for alias, canonical in config['copies'].items():
        target = destination / alias
        if target.exists():
            raise ValueError('Fixture alias must not have a second stored copy: ' + alias)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(destination / canonical, target)
    return destination


@cache
def project_fixture(name):
    temporary = tempfile.TemporaryDirectory(prefix='kit-fixture-')
    atexit.register(temporary.cleanup)
    return copy_project(name, Path(temporary.name) / name)


EP2_HANDOFF_LEDGER_SHA256 = '72fcb523e38fd62a78c0e6a8fd29326a6ac1f75a580b4898b26743f1d65d1bb0'
EP2_HANDOFF_LEDGER_TERMINATORS = 16


@contextlib.contextmanager
def sealed_ep2_handoff_ledger(project):
    """Offline reproduction only: the single sealed EP2 handoff ledger.

    The ledger was sealed in 3e70d5c (2026-11-04) with Python's default
    csv writer, whose record terminator is CRLF; commit bf7fe7c later
    made front_text.projection() LF-only, so the production byte
    comparison can never match the sealed bytes again. The era-rule
    شورا decision (2026-12-02) pins this tolerance to exactly this one
    artifact by hash — no date rule and no fixture class. It engages
    only when the stored bytes hash to EP2_HANDOFF_LEDGER_SHA256 and
    the project records that same hash, so a copied fixture location
    works and every other project keeps the production byte-exact
    verifier untouched. Inside the tolerance the stored bytes are
    verified against the pin first; then every record terminator must
    be CRLF (exactly EP2_HANDOFF_LEDGER_TERMINATORS, with no carriage
    return anywhere else, so no CRLF hides inside a cell), and
    replacing CRLF with LF must reproduce the current projection
    byte-for-byte. Mixed terminators, or any cell, column, row-order,
    quoting or encoding drift, fail. Sealed bytes are never rewritten.
    """
    import front_text
    strict = front_text.verify_projection

    def verify(root):
        c, _, _, _, rows = front_text.current(root)
        ref = c['front_handoff_ledger']
        actual = front_text.safe(root, ref['file']).read_bytes()
        if (hashlib.sha256(actual).hexdigest() != EP2_HANDOFF_LEDGER_SHA256
                or ref['sha256'] != EP2_HANDOFF_LEDGER_SHA256):
            return strict(root)
        front_text.require(
            actual.count(b'\r\n') == EP2_HANDOFF_LEDGER_TERMINATORS,
            'Sealed EP2 handoff ledger record terminators differ')
        normalised = actual.replace(b'\r\n', b'\n')
        front_text.require(
            b'\r' not in normalised,
            'Sealed EP2 handoff ledger carries a carriage return outside a record terminator')
        front_text.require(
            normalised == front_text.projection(root, c, rows),
            'Handoff ledger projection differs from reviewed sentence/claim mappings')
        return ref

    with patch.object(front_text, 'verify_projection', verify):
        yield


@contextlib.contextmanager
def frozen_ep2_research(project):
    """Offline reproduction only: the single immutable historical EP2 input.

    Current production research binding is never altered; this scoped test
    helper may not be used for any other packet or as an owner authorization.
    """
    project = Path(project)
    ref = json.loads((project / 'PROJECT.json').read_text())['front_research']
    expected = 'e8e38ced661516b58c799170e47840e5a449e578a98bf6c8daafa06d4f8ee184'
    archive = project / ref['file']
    if ref['sha256'] != expected or hashlib.sha256(archive.read_bytes()).hexdigest() != expected:
        raise ValueError('Frozen EP2 research fixture differs; historical replay refused')
    source = FIXTURES / 'frozen-code' / 'ep2-research-bridge.py.txt'
    raw = source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != '61407aad52b19c91b2c4865ffb03c727d4b40ca0135cd06f52d48d6b5e56936e':
        raise ValueError('Frozen EP2 research verifier differs; historical replay refused')
    import types
    module = types.ModuleType('research_bridge')
    module.__file__ = str(source)
    exec(compile(raw, str(source), 'exec'), module.__dict__)
    # Historical replay of this one packet also needs the hash-pinned
    # handoff-ledger terminator tolerance (sealed_ep2_handoff_ledger);
    # it engages only for the sealed bytes and delegates otherwise.
    with patch.dict(sys.modules, {'research_bridge': module}), sealed_ep2_handoff_ledger(project):
        yield
