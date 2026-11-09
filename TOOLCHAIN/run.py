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
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1] in ('front','handoff','test','friction'):
        sys.exit(dispatch())
    from runlog import frontdoor
    sys.exit(frontdoor(dispatch))
