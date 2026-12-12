"""External owner acceptance of executable file-set identities, never whole ZIP hashes."""
import hashlib,json,os
from pathlib import Path
from artifact_security import canonical,authorize_owner as verify_owner,authorization_kind

def report(manifest,project_root):
    records=os.environ.get('LEDGER_MODULE_ACCEPTANCE');result=[]
    from current_consent import project as current_project
    unsigned_project=current_project(project_root) is not None
    for module,entry in sorted(manifest['modules'].items()):
        expected={'schema':'ledger.module-acceptance.v1','scope':'production-module-acceptance','module':module,'module_sha256':entry['sha256']}
        accepted=False;reason='OWNER_ACCEPTANCE_REQUIRED'
        try:
            if set(entry)!={'source_files','runtime_files','sha256'} or not isinstance(entry['source_files'],dict) or not entry['source_files'] or not isinstance(entry['runtime_files'],dict) or not entry['runtime_files']:raise ValueError('Complete nonempty module file-set commitment required')
            commitment=hashlib.sha256(canonical({'source_files':entry['source_files'],'runtime_files':entry['runtime_files']})).hexdigest()
            if commitment!=entry['sha256']:raise ValueError('Module manifest file-set commitment changed')
            if not unsigned_project:
                if not records:raise ValueError('No external owner acceptance directory supplied')
                p=Path(records)/('accept-'+module+'-'+entry['sha256']+'.json')
                if p.is_symlink() or p.resolve().is_relative_to(Path(project_root).resolve()):raise ValueError('Acceptance must be external owner-held state')
                authorization=verify_owner(json.loads(p.read_text()),expected,project_root,current_consent_mode='evidence')
            # Registered exported bytes must still match; no trust in a stale manifest.
            for rel,h in entry['runtime_files'].items():
                base=Path(manifest['_runtime_root']).resolve()
                if not isinstance(rel,str) or not rel or '\\' in rel or Path(rel).is_absolute() or '..' in Path(rel).parts:raise ValueError('Unsafe executable manifest path')
                q=base/rel
                if not q.resolve().is_relative_to(base) or any(x.is_symlink() for x in (q,*q.parents) if x.is_relative_to(base)):raise ValueError('Unsafe executable module tree')
                if not q.is_file() or q.is_symlink() or hashlib.sha256(q.read_bytes()).hexdigest()!=h:raise ValueError('Executable module export changed: '+rel)
            accepted=True;reason='FILE_SET_INTEGRITY_ONLY_NOT_OWNER_AUTHENTICATION' if unsigned_project else 'MANUAL_CHAT_AND_FILE_HASHES_RECORDED_NOT_CRYPTOGRAPHIC' if authorization_kind(authorization)=='MANUAL_CHAT_RECORDED_UNAUTHENTICATED' else 'OWNER_SIGNATURE_AND_FILE_HASHES_VERIFIED'
        except (OSError,ValueError,KeyError,TypeError) as exc:reason=str(exc)
        result.append({'module':module,'sha256':entry['sha256'],'accepted':accepted,'reason':reason,'owner_authentication_required':not unsigned_project})
    return result

def current(project_root):
    here=Path(__file__).resolve().parent;manifest=here/'TOOLCHAIN_MODULES.json'
    # run.py project status uses canonical Python modules; execution roles use
    # the colocated manifest. Both must inspect the same built executable maps.
    if not manifest.is_file() and here.parts[-3:]==('SYSTEM','scripts','python'):
        canonical=here.parents[2]
        if (canonical/'SYSTEM/front_build.py').is_file():
            here=canonical/'.work/AI2_Pipeline_Agent'
            if here.is_symlink() or here.parent.is_symlink():raise ValueError('Unsafe built module manifest path')
            manifest=here/'TOOLCHAIN_MODULES.json'
    if not manifest.is_file():raise ValueError('Built module hash manifest required; no archive-hash fallback')
    d=json.loads(manifest.read_text())
    if d.get('schema')!='ledger.module-files.v1' or set(d.get('modules',{}))!={'production','workflow','audioflow','research'}:raise ValueError('Complete required production module set missing; do not omit unaccepted modules')
    d['_runtime_root']=str(here)
    return report(d,project_root)

def require(project_root):
    rows=current(project_root)
    if not rows or any(not x['accepted'] for x in rows):raise ValueError('Unaccepted production modules: '+', '.join(x['module'] for x in rows if not x['accepted']))
    return rows
