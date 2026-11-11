#!/usr/bin/env python3
"""Offline static inventory. Never executes tests or imports their code.

This is deliberately conservative: ambiguous symbols, masked suites, and dynamic
loading remain UNRESOLVED, not deletion candidates. All graph edges are possible
imports, not proof a branch executes. See the accompanying task ledger.
"""
from __future__ import annotations
import ast
from collections import Counter, defaultdict, deque
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TC = ROOT / 'TOOLCHAIN'
PYROOT = TC / 'SYSTEM/scripts/python'
INPUT = ROOT / 'scripts/fixtures/test-inventory-02/historical-identities.json'
OUTPUT = ROOT / 'docs/ledger/task/test-inventory-02-results.json'
REGISTRY = TC / 'SYSTEM/modules.json'
HARM = ROOT / 'docs/ledger/task/harm-triage-pass.md'


def dotted(node):
    if isinstance(node, ast.Name): return node.id
    if isinstance(node, ast.Attribute):
        base = dotted(node.value)
        return base + '.' + node.attr if base else None
    return None


def literals(node):
    return [n.value for n in ast.walk(node) if isinstance(n, ast.Constant) and isinstance(n.value, str)]


def paths_from(tree):
    """Capture all statically visible path expressions, without guessing temp roots."""
    result = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call): continue
        name = dotted(node.func) or ''
        if name.split('.')[-1] in {'open', 'read_text', 'read_bytes', 'write_text', 'write_bytes', 'is_file', 'exists'}:
            expression = node.args[0] if name == 'open' and node.args else (node.func.value if isinstance(node.func, ast.Attribute) else None)
            if expression is not None:
                text = ast.unparse(expression)
                if any(x in text.lower() for x in ('fixture', 'root', "r /", "r/", 'retained_', 'predecessor', 'banner', 'profile')):
                    result.add(text)
        if name.endswith('spec_from_file_location'):
            for arg in node.args[1:]: result.add('module path: ' + ast.unparse(arg))
    for value in literals(tree):
        if ('fixture' in value.lower() or 'retained_7_28' in value or 'predecessor-checkpoint' in value) and len(value) < 250:
            result.add('literal: ' + value)
    return sorted(result)


def index_modules():
    paths = set(TC.glob('SYSTEM/scripts/python/**/*.py'))
    paths.update(TC.glob('SYSTEM/*.py'))
    paths.update(TC.glob('tests/*.py'))
    paths.update((ROOT / 'scripts').glob('*.py'))
    index = defaultdict(set)
    for p in paths:
        for base in (PYROOT, TC, TC / 'tests', ROOT / 'scripts'):
            try: rel = p.relative_to(base)
            except ValueError: continue
            name = '.'.join(rel.with_suffix('').parts)
            if name.endswith('.__init__'): name = name[:-9]
            index[name].add(p)
        # Some existing loaders add production or module-specific directories to sys.path.
        index[p.stem].add(p)
    registry = json.loads(REGISTRY.read_text())['files']
    registered = set()
    for row in registry:
        source = TC / row['source']
        if source.suffix != '.py': continue
        registered.add(source)
        if source.exists():
            for target in row['targets']:
                name = Path(target).stem
                index[name].add(source)
    return index, registered


def import_names(node, module_name=None):
    names = set()
    for n in ast.walk(node):
        if isinstance(n, ast.Import):
            names.update(alias.name for alias in n.names)
        elif isinstance(n, ast.ImportFrom):
            base = n.module or ''
            if n.level and module_name:
                parent = module_name.split('.')[:-1]
                parent = parent[:max(0, len(parent) - n.level + 1)]
                base = '.'.join(parent + ([base] if base else []))
            if base: names.add(base)
            for a in n.names:
                if a.name != '*': names.add((base + '.' if base else '') + a.name)
    return names


def module_name(path):
    for base in (PYROOT, TC, TC / 'tests', ROOT / 'scripts'):
        try: return '.'.join(path.relative_to(base).with_suffix('').parts)
        except ValueError: pass
    return path.stem


def graph(index, rootpaths):
    seen, queue = set(), deque(rootpaths)
    while queue:
        path = queue.popleft()
        if path in seen or not path.exists(): continue
        seen.add(path)
        try: tree = ast.parse(path.read_text(encoding='utf-8'))
        except (OSError, UnicodeError, SyntaxError): continue
        for name in import_names(tree, module_name(path)):
            queue.extend(index.get(name, ()))
    return seen


def aliases(tree):
    out = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names: out[a.asname or a.name.split('.')[0]] = a.name if a.asname else a.name.split('.')[0]
        elif isinstance(n, ast.ImportFrom) and n.level == 0:
            for a in n.names:
                if a.name != '*': out[a.asname or a.name] = (n.module + '.' if n.module else '') + a.name
    # Resolve the common spec -> module_from_spec assignment pattern without executing it.
    specs = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call) and (dotted(n.value.func) or '').endswith('spec_from_file_location'):
            files = [v for v in literals(n.value) if v.endswith('.py')]
            if len(files) == 1:
                for target in n.targets:
                    if isinstance(target, ast.Name): specs[target.id] = Path(files[0]).stem
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call) and (dotted(n.value.func) or '').endswith('module_from_spec') and n.value.args and isinstance(n.value.args[0], ast.Name):
            stem = specs.get(n.value.args[0].id)
            if stem:
                for target in n.targets:
                    if isinstance(target, ast.Name): out[target.id] = stem
    return out


def selected_nodes(tree, desc):
    """Expand masked class/import identities; add setup and same-class helpers."""
    classes = {n.name:n for n in tree.body if isinstance(n, ast.ClassDef)}
    mask = '<suite import>' in desc or desc.startswith('setUpClass ')
    if '<suite import>' in desc: selected = list(classes.values())
    else:
        match = re.search(r'\(([^)]+)\)', desc)
        cname = match.group(1).split('.')[1] if match and len(match.group(1).split('.')) >= 2 else None
        selected = [classes[cname]] if cname in classes else []
    units = []
    for cls in selected:
        methods = {n.name:n for n in cls.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        names = [x for x in methods if x.startswith('test_')] if mask else [desc.split(' ',1)[0]]
        for name in names:
            if name not in methods: continue
            todo = [name] + [x for x in ('setUpClass','setUp') if x in methods]
            visited = set()
            while todo:
                cur = todo.pop()
                if cur in visited or cur not in methods: continue
                visited.add(cur)
                for n in ast.walk(methods[cur]):
                    if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name) and n.func.value.id in ('self','cls') and n.func.attr in methods:
                        todo.append(n.func.attr)
            units.append((cls.name+'.'+name, [methods[x] for x in sorted(visited)]))
    return units, mask


def get_failures():
    """Only extract error category from the known baseline; no historical ledger lines emitted."""
    out = {}
    for line in HARM.read_text(encoding='utf-8').splitlines():
        m = re.match(r'^(\d+)\. `(.+)`$', line)
        if not m: continue
        num = int(m.group(1))
        if not 1 <= num <= 91: continue
        parts = m.group(2).split(' \\| ')
        if len(parts) >= 3: out[num] = parts[-1]
    return out


def function_graph(index):
    """Conservative direct-call graph for the documented front CLI entrypoint.

    Visits all CLI branches but only function bodies actually linked by static
    calls. Dynamic getattr/import paths are listed and do not establish absence.
    """
    cache = {}
    def info(path):
        if path not in cache:
            try: tree=ast.parse(path.read_text(encoding='utf-8'))
            except (OSError, UnicodeError, SyntaxError): cache[path]=({}, {}, []); return cache[path]
            funcs={n.name:n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
            module_nodes=[n for n in tree.body if not isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))]
            top=ast.Module(body=module_nodes,type_ignores=[])
            stars=[n.module for n in module_nodes if isinstance(n,ast.ImportFrom) and n.level==0 and any(a.name=='*' for a in n.names)]
            cache[path]=(funcs,aliases(top),stars)
        return cache[path]
    roots=[(PYROOT/'front_cli.py', n) for n in ('main','dispatch','init','parser')]
    seen=set(); dynamic=set(); q=deque(roots)
    while q:
        path,func=q.popleft()
        if (path,func) in seen or not path.is_file(): continue
        funcs,base,stars=info(path)
        node=funcs.get(func)
        if node is None: continue
        seen.add((path,func)); amap={**base,**aliases(node)}
        for star in stars:
            for p in index.get(star,()):
                for name in info(p)[0]: amap.setdefault(name,star+'.'+name)
        for n in ast.walk(node):
            if isinstance(n,ast.Call):
                call=dotted(n.func)
                if not call: continue
                if call in ('getattr','__import__','importlib.import_module'):
                    dynamic.add((str(path.relative_to(ROOT)),func,ast.unparse(n)))
                parts=call.split('.');head=parts[0]
                if len(parts)==1 and head in funcs:
                    q.append((path,head));continue
                for target in resolve_alias(head,amap,index):
                    symbol=parts[-1] if len(parts)>1 else amap[head].split('.')[-1]
                    if symbol in info(target)[0]: q.append((target,symbol))
    return seen, sorted(dynamic)


def classify_evidence(num, records, mask, failure):
    """Return only claims supported by observed calls, not import coincidence."""
    if mask:
        return {'class':'UNRESOLVED', 'why':'Class/import failure masks multiple methods; static expansion does not prove all targets safe to delete.'}
    if not records:
        return {'class':'UNRESOLVED', 'why':'Test method could not be resolved statically.'}
    if any(r['unresolved_calls'] for r in records):
        return {'class':'UNRESOLVED', 'why':'One or more local call targets could not be established statically.'}
    targets = [t for r in records for t in r['targets'] if t['origin_method'] not in ('setUp', 'setUpClass')]
    mods = [m for r in records for m in r['modules']]
    active = any(m['v31_import_reachable'] for m in mods)
    frozen = bool(targets) and all(t['observed_in_ep2_rebuild'] for t in targets)
    if num in (90,91) and active:
        return {'class':'UNRESOLVED', 'why':'The owner identifies legacy setup as historical-only; the full test also calls current checkpoint or Text Lock modules. Separate coverage alone does not establish that all tested code is unused.', 'owner_historical_setup_disposition':True}
    if any(m['path'].startswith('TOOLCHAIN/tests/') for m in mods):
        return {'class':'UNRESOLVED', 'why':'An imported test helper may call additional targets; its full call graph has not been established.'}
    if frozen:
        return {'class':'FROZEN-EP2', 'why':'A called function was observed in the actual offline frozen EP2 producer rebuild; keep.', 'also_v31_import_reachable':active}
    active_ref = bool(targets) and all(t['v31_function_graph_reachable'] for t in targets)
    if active_ref and 'FileNotFoundError' in failure and 'fixture' in failure.lower():
        return {'class':'ALIVE-BROKEN', 'why':'A called function is referenced from the v3.1 import graph and the recorded failure identifies a missing fixture; static references do not prove execution.'}
    if active:
        return {'class':'UNRESOLVED', 'why':'A called module is v3.1 import-reachable, but the specific called function or missing fixture is not established as active.'}
    if mods and targets and not any(m['ep2_import_reachable'] for m in mods):
        return {'class':'UNRESOLVED', 'why':'The static graphs have unresolved dynamic paths; absence from those graphs does not establish that tested code is unused.'}
    return {'class':'UNRESOLVED', 'why':'The available static trace does not establish a safe classification.'}


def resolve_alias(head, alias, index):
    if head not in alias: return set()
    parts=alias[head].split('.')
    for i in range(len(parts),0,-1):
        possible=index.get('.'.join(parts[:i]), ())
        if possible:
            if i < len(parts) and all(p.name=='__init__.py' for p in possible): return set()
            return set(possible)
    return set()


def referenced_symbols(paths, index):
    """Cross-module call sites in the conservative import graph (not proof of execution)."""
    refs=defaultdict(set)
    for path in paths:
        if not path.is_file(): continue
        try: tree=ast.parse(path.read_text(encoding='utf-8'))
        except (OSError, UnicodeError, SyntaxError): continue
        amap=aliases(tree)
        for call in ast.walk(tree):
            if not isinstance(call,ast.Call): continue
            name=dotted(call.func)
            if not name: continue
            parts=name.split('.')
            for target in resolve_alias(parts[0],amap,index):
                if target != path:
                    symbol=parts[-1] if len(parts)>1 else amap[parts[0]].split('.')[-1]
                    refs[(target,symbol)].add(path)
    return refs


def evaluate(identity, index, registered, live, frozen, failures, live_refs, frozen_trace, active_functions):
    num, label = identity['number'], identity['identity']
    pathstr, desc = label.split(' | ', 1)
    p = TC / pathstr
    row = {'number':num, 'identity':label, 'test_file':str(p.relative_to(ROOT)), 'failure':failures.get(num, 'UNRECORDED')}
    if not p.is_file():
        return {**row, 'class':'UNRESOLVED', 'why':'Test source missing; cannot inventory masked targets.'}
    tree = ast.parse(p.read_text(encoding='utf-8'))
    alias = aliases(tree)
    imports = sorted(import_names(tree))
    units, mask = selected_nodes(tree,desc)
    records = []
    for name,nodes in units:
        calls, modules, unresolved, targets = set(), set(), set(), set()
        for node in nodes:
            for call in ast.walk(node):
                if not isinstance(call, ast.Call): continue
                namecall = dotted(call.func)
                if not namecall: continue
                head, *tail = namecall.split('.')
                if head not in alias: continue
                full = '.'.join([alias[head], *tail])
                found = resolve_alias(head, alias, index)
                if found:
                    calls.add(full)
                    modules.update(found)
                    symbol = tail[-1] if tail else alias[head].split('.')[-1]
                    targets.update((p, symbol, full, node.name) for p in found)
                elif alias[head].split('.')[0] not in sys.stdlib_module_names:
                    unresolved.add(full)
        records.append({'method':name, 'local_calls':sorted(calls),
                        'modules':[{'path':str(x.relative_to(ROOT)), 'registered':x in registered,
                                    'v31_import_reachable':x in live, 'ep2_import_reachable':x in frozen}
                                   for x in sorted(modules)],
                        'targets':[{'call':full, 'path':str(p.relative_to(ROOT)), 'function':symbol, 'origin_method':origin,
                                    'v31_symbol_referenced':bool(live_refs.get((p,symbol))),
                                    'v31_function_graph_reachable':(p,symbol) in active_functions,
                                    'v31_reference_files':[str(x.relative_to(ROOT)) for x in sorted(live_refs.get((p,symbol),()))],
                                    'observed_in_ep2_rebuild':(str(p.relative_to(ROOT)),symbol) in frozen_trace}
                                   for p,symbol,full,origin in sorted(targets)],
                        'unresolved_calls':sorted(unresolved),
                        'fixture_path_expressions':sorted(set().union(*(set(paths_from(n)) for n in nodes)))})
    row.update({'module_imports':imports, 'fixture_path_expressions':paths_from(tree), 'masked_multiple_methods':mask,
                'methods':records})
    row.update(classify_evidence(num, records, mask, row['failure']))
    return row


def main():
    identities=json.loads(INPUT.read_text(encoding='utf-8'))
    if len(identities)!=90 or {x['number'] for x in identities} != set(range(1,92))-{89}:
        raise ValueError('Expected the 90 original identities after the verified #89 repair')
    index,registered=index_modules()
    live=graph(index,[PYROOT/'front_cli.py'])
    frozen=graph(index,[PYROOT/'acceptance_rebuild.py', TC/'tests/fixture_support.py', ROOT/'tests/fixtures/frozen-code/ep2-research-bridge.py.txt'])
    failures=get_failures()
    active_functions,dynamic_calls=function_graph(index)
    live_refs=referenced_symbols(live,index)
    trace=json.loads((ROOT/'scripts/fixtures/test-inventory-02/frozen-ep2-trace.json').read_text())
    if trace['rebuild_status'] != 'PASS': raise ValueError('Frozen EP2 trace not verified')
    observed={(r['path'],r['function']) for r in trace['calls']}
    rows=[evaluate(x,index,registered,live,frozen,failures,live_refs,observed,active_functions) for x in identities]
    counter=Counter(x['class'] for x in rows)
    counts={name:counter[name] for name in ('DEAD','FROZEN-EP2','ALIVE-BROKEN','UNRESOLVED')}
    result={'schema':'kit.test-inventory-02.v1','scope':'90 historical suite-qualified identities after #89 fixture repair; masked identities can cover multiple methods',
            'method':'Conservative static Python imports and observed calls. Import reachability is a possibility, not proof of invocation; unresolved dynamic targets and masked identities are never deletion candidates.',
            'v31_roots':['TOOLCHAIN/SYSTEM/scripts/python/front_cli.py'],
            'ep2_roots':['TOOLCHAIN/SYSTEM/scripts/python/acceptance_rebuild.py','TOOLCHAIN/tests/fixture_support.py'],
            'frozen_ep2_trace':'scripts/fixtures/test-inventory-02/frozen-ep2-trace.json; actual offline EP2 producer calls, while absence does not establish non-use',
            'registry':'TOOLCHAIN/SYSTEM/modules.json', 'front_direct_call_graph_nodes':len(active_functions), 'unresolved_dynamic_calls':dynamic_calls, 'counts':counts, 'identities':rows}
    OUTPUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Input identities:',len(rows),'class counts:',json.dumps(counts,sort_keys=True))
    print('Output:', OUTPUT.relative_to(ROOT))

if __name__ == '__main__': main()
