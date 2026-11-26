#!/usr/bin/env python3
"""One bounded, offline pass over the 90 recorded failure identities.

A suite-wide DEAD/ALIVE-BROKEN conclusion requires an unconditional module
import or a uniform failing class setup. Individual-method failures and dynamic
fixture paths are not automatically evidence against all tests in a suite.
"""
import ast
from collections import Counter, defaultdict
import json
import os
from pathlib import Path
import re
from classify_test_inventory import ROOT, TC, PYROOT, graph, index_modules

IN = ROOT / 'docs/ledger/task/test-inventory-02-results.json'
OUT = ROOT / 'docs/ledger/task/test-inventory-02-suite-table.json'
NAMES = ('visual_direction','commercial_motion','check','check_motion_timeline','production_guard','audioflow.remotion','Banner.jpg','retained_7_28.json')


def setup_inventory(tree):
    suites=[]
    for cls in (n for n in tree.body if isinstance(n,ast.ClassDef)):
        functions=[n for n in cls.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))]
        tests=[n.name for n in functions if n.name.startswith('test_')]
        if not tests: continue
        setups=[]
        for f in (n for n in functions if n.name in ('setUp','setUpClass')):
            paths=set(); calls=set()
            for n in ast.walk(f):
                if isinstance(n,ast.Call):
                    calls.add(ast.unparse(n.func))
                    if isinstance(n.func,ast.Attribute) and n.func.attr in ('open','read_text','read_bytes','write_text','write_bytes','exists','is_file'):
                        paths.add(ast.unparse(n.func.value))
                    if isinstance(n.func,ast.Name) and n.func.id in ('open','Path') and n.args:
                        paths.add(ast.unparse(n.args[0]))
                if isinstance(n,ast.BinOp) and isinstance(n.op,ast.Div): paths.add(ast.unparse(n))
                if isinstance(n,ast.Constant) and isinstance(n.value,str) and ('fixture' in n.value.lower() or '/' in n.value or n.value.endswith(('.json','.zip','.txt','.wav'))):
                    paths.add(repr(n.value))
            setups.append({'method':f.name,'path_expressions':sorted(paths),'calls':sorted(calls)})
        suites.append({'class':cls.name,'test_methods':len(tests),'setup':setups})
    return suites


def imports(tree):
    out=[]
    for n in ast.walk(tree):
        if isinstance(n,ast.Import):
            out.extend(a.name for a in n.names)
        elif isinstance(n,ast.ImportFrom):
            prefix='.'*n.level+(n.module or '')
            out.append(prefix)
            out.extend(prefix+'.'+a.name for a in n.names if a.name!='*')
    return sorted(set(out))


def top_imports(tree):
    out=set()
    for n in tree.body:
        if isinstance(n,ast.Import):out.update(a.name for a in n.names)
        elif isinstance(n,ast.ImportFrom):
            if n.module:out.add(n.module)
            out.update((n.module+'.' if n.module else '')+a.name for a in n.names if a.name!='*')
    return out


def repo_files():
    # Do not look for the specifically prohibited runtime recipe or lock files.
    for base,dirs,files in os.walk(ROOT,followlinks=False):
        dirs[:]=[d for d in dirs if d not in ('.git','node_modules','proven-svg-4.0.534') and not (Path(base)/d).is_symlink()]
        for f in files:
            if f.endswith(('.lock','-lock.json')):continue
            yield (Path(base)/f).relative_to(ROOT).as_posix()


def present(name,files):
    if name.endswith(('.jpg','.json')):return sorted(p for p in files if Path(p).name==name)
    if name=='audioflow.remotion':return sorted(p for p in files if p.endswith('/audioflow/remotion.py') or p.endswith('/audioflow/remotion/__init__.py'))
    return sorted(p for p in files if p.endswith('/'+name+'.py') or p.endswith('/'+name+'/__init__.py'))


def references(name,paths):
    out=[]
    for p in sorted(paths):
        if not p.is_file() or p.suffix not in ('.py','.txt'):continue
        try:text=p.read_text(encoding='utf8')
        except (OSError,UnicodeError):continue
        needle='remotion' if name=='audioflow.remotion' else name
        if needle.lower() in text.lower():out.append(p.relative_to(ROOT).as_posix())
    return out


def classify(rows,tree,known):
    missing=[]; imp=top_imports(tree)
    for n in NAMES:
        if n not in imp:continue
        if known[n]['present_paths']:continue
        missing.append(n)
    # A captured Banner failure establishes the indirect dependency only for
    # class-wide setups that actually invoke render, and only with one test class.
    classes=[n for n in tree.body if isinstance(n,ast.ClassDef) and any(isinstance(x,ast.FunctionDef) and x.name.startswith('test_') for x in n.body)]
    if len(classes)==1 and any('Banner.jpg' in x['failure'] for x in rows):
        setup=[n for n in classes[0].body if isinstance(n,ast.FunctionDef) and n.name in ('setUpClass','setUp')]
        if any(isinstance(n,ast.Call) and ast.unparse(n.func).split('.')[-1]=='render' for f in setup for n in ast.walk(f)) and not known['Banner.jpg']['present_paths']:
            missing.append('Banner.jpg')
    if not missing:
        return {'class':'UNRESOLVED','reason':'No suite-wide missing prerequisite established; an individual test failure or delegated fixture is not enough.'}
    used=any(known[n]['v31_reference_paths'] or known[n]['ep2_reference_paths'] for n in missing)
    return {'class':'ALIVE-BROKEN' if used else 'DEAD', 'reason':'Required top-level import or uniform class setup missing; references checked against the recorded static v3.1 and frozen producer graphs.', 'missing_required':sorted(missing)}


def main():
    old=json.loads(IN.read_text(encoding='utf8')); by=defaultdict(list)
    for x in old['identities']:by[x['test_file']].append(x)
    files=list(repo_files()); index,_=index_modules()
    active=graph(index,[PYROOT/'front_cli.py'])
    ep2=graph(index,[PYROOT/'acceptance_rebuild.py',TC/'tests/fixture_support.py',ROOT/'tests/fixtures/frozen-code/ep2-research-bridge.py.txt'])
    known={n:{'present_paths':present(n,files),'v31_reference_paths':references(n,active),'ep2_reference_paths':references(n,ep2)} for n in NAMES}
    suites=[]
    for path,rows in sorted(by.items()):
        tree=ast.parse((ROOT/path).read_text(encoding='utf8'))
        obj={'suite':path,'identities':[r['number'] for r in rows], 'all_static_imports':imports(tree), 'setup_inventory':setup_inventory(tree),
             'observed_failure_categories':sorted({r['failure'] for r in rows}), **classify(rows,tree,known)}
        if 90 in obj['identities'] or 91 in obj['identities']:
            obj['historical_setup_disposition']='The failed legacy setup recipe is historical-only, per owner. Its pinned runtime package and lock were not searched. This is not proof that the whole suite setup is unavailable.'
        suites.append(obj)
    sc=Counter(x['class'] for x in suites); ic=Counter()
    for x in suites:ic[x['class']]+=len(x['identities'])
    result={'schema':'kit.test-inventory-suite-bounded.v1','criterion':'One pass: missing suite-wide required import or setup asset plus references in static v3.1 and EP2 import graphs. No missing runtime recipe/lock search, no execution or provider calls. No inference from one method to an entire suite.',
            'limitations':['Static graph can miss dynamic or generated-code references; unresolved is not deletion approval.','Setup path expressions and delegated fixture calls are listed as expressions, not resolved values.','The specifically prohibited pinned runtime recipe and lock were not searched.'],
            'evidence':known, 'suite_counts':{n:sc[n] for n in ('DEAD','ALIVE-BROKEN','UNRESOLVED')}, 'identity_counts':{n:ic[n] for n in ('DEAD','ALIVE-BROKEN','UNRESOLVED')},'suites':suites}
    OUT.write_bytes((json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode("utf-8"))
    print('Suite counts:',json.dumps(result['suite_counts'])); print('Identity counts:',json.dumps(result['identity_counts']))
    for x in suites:
        if x['class']!='UNRESOLVED':print(x['class'],x['suite'],x.get('missing_required'))
if __name__=='__main__':main()
