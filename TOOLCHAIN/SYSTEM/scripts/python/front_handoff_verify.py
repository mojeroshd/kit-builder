"""Read-only, strict version-dispatching handoff verifier."""
import argparse, json, sys, zipfile
from pathlib import Path
from front_handoff_v3 import decode

def verify_bundle(archive):
    path=Path(archive)
    if not path.is_file() or path.is_symlink():raise ValueError('Unsafe/missing ZIP')
    with zipfile.ZipFile(path) as z:
        if z.namelist().count('manifest.json') != 1: raise ValueError('Missing or duplicate manifest')
        info=z.getinfo('manifest.json')
        if info.file_size>600_000_000 or info.flag_bits & 1: raise ValueError('Unsafe manifest')
        m=decode(z.read(info))
    if not isinstance(m,dict): raise ValueError('Invalid manifest')
    version=(m.get('schema'),m.get('schema_version'))
    if type(version[1]) is not int: raise ValueError('Unsupported handoff schema')
    if version==('timeledger.studio-handoff.v2',2):
        from front_handoff_v2 import verify_bundle as verify_v2
        result=verify_v2(archive)
        if isinstance(result.get('directing_inputs'),str):result={**result,'directing_inputs':{'status':result['directing_inputs']}}
        return result
    if version==('timeledger.studio-handoff.v3.1',3):
        from front_handoff_v31 import verify_bundle as verify_v31
        return verify_v31(archive)
    if version==('timeledger.studio-handoff.v3',3):
        from front_handoff_v3 import verify_bundle as verify_v3
        return verify_v3(archive)
    raise ValueError('Unsupported handoff schema')

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__); sub=parser.add_subparsers(dest='action',required=True); ver=sub.add_parser('verify');ver.add_argument('archive');args=parser.parse_args(argv)
    try:
        print(json.dumps(verify_bundle(args.archive),ensure_ascii=False,sort_keys=True));return 0
    except (ValueError,OSError,KeyError,TypeError,zipfile.BadZipFile) as exc:
        print(json.dumps({'status':'FAIL','error':str(exc)},ensure_ascii=False),file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
