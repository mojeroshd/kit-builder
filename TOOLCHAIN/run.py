#!/usr/bin/env python3
"""Single entry point. python run.py --help"""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent/'SYSTEM/scripts/python'))
def friction_search(argv):
    import argparse
    parser = argparse.ArgumentParser(prog='run.py friction', description='Search recorded stop resolutions')
    parser.add_argument('text')
    query = ' '.join(parser.parse_args(argv).text.split())
    if not query:
        parser.error('text must not be empty')
    log = Path(__file__).resolve().parent.parent / 'docs/FRICTION_LOG.md'
    found = False
    for line in log.read_text(encoding='utf-8').splitlines():
        cells = line.split('|')
        if len(cells) == 8 and cells[1].strip().isdigit() and query in ' '.join(line.split()):
            print(cells[1].strip() + ' | ' + cells[6].strip())
            found = True
    if not found:
        print('no prior friction match')
    return 0

def dispatch():
    if len(sys.argv)>1 and sys.argv[1]=='friction':
        return friction_search(sys.argv[2:])
    if len(sys.argv)>1 and sys.argv[1]=='front':
        from front_cli import main
        return main(sys.argv[2:])
    if len(sys.argv)>1 and sys.argv[1]=='handoff':
        from front_handoff import main
        return main(sys.argv[2:])
    if len(sys.argv)>1 and sys.argv[1]=='studio-build':
        from SYSTEM.manager import build
        import json
        print(json.dumps(build(Path(__file__).resolve().parent)))
        return 0
    if len(sys.argv)>1 and sys.argv[1]=='test':
        from front_test_runner import main
        return main(sys.argv[2:])
    if len(sys.argv)>2 and sys.argv[1:3]==['resume','doctor']:
        from resume_doctor import main
        return main(sys.argv[2:])
    if len(sys.argv)>1 and sys.argv[1]=='review':
        from review_workflow import main
        return main(sys.argv[2:])
    if len(sys.argv)>1 and sys.argv[1]=='render-host':
        from render_host import main
        return main(sys.argv[2:])
    if len(sys.argv)>1 and sys.argv[1]=='channel':
        from channel_contract import main as channel_main
        return channel_main(sys.argv[2:])
    from SYSTEM.manager import main
    return main()
def _stop_hint(code):
    print('Stopped (exit %s). Before diagnosing, run: python3 -B TOOLCHAIN/run.py friction "<verbatim error>"' % code, file=sys.stderr)

def _entry():
    old_hook = sys.excepthook
    def exception_hook(kind, value, tb):
        old_hook(kind, value, tb)
        _stop_hint(130 if issubclass(kind, KeyboardInterrupt) else 1)
    sys.excepthook = exception_hook
    try:
        if len(sys.argv)>1 and sys.argv[1] in ('front','handoff','test','friction'):
            result = dispatch()
        else:
            from runlog import frontdoor
            result = frontdoor(dispatch)
    except SystemExit as exc:
        if isinstance(exc.code, int):
            if exc.code:
                _stop_hint(exc.code % 256)
            raise
        if exc.code is None:
            raise
        print(exc.code, file=sys.stderr)
        _stop_hint(1)
        raise SystemExit(1)
    if isinstance(result, int):
        if result:
            _stop_hint(result % 256)
        return result
    if result is None:
        return None
    print(result, file=sys.stderr)
    _stop_hint(1)
    return 1

if __name__=='__main__':
    sys.exit(_entry())
