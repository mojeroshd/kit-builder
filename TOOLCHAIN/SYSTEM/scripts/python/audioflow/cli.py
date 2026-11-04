"""Local CLI. Secrets are file/env inputs, never command-line values or artifact contents."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from .core import Blocked, atomic_json, atomic_bytes, load_project
from .workflow import make_plan,run

def initialize(folder, client_profile=None):
    root=Path(folder).resolve()
    if root.exists() and any(root.iterdir()):raise Blocked('Initialize in an empty project folder')
    root.mkdir(parents=True,exist_ok=True)
    cfg={'schema_version':'audioflow.project.v1','project_id':'new-project','run_key':None,'language':'auto','fps':30,'spans_file':'spans.json','workspace':'.audioflow',
         'tts':{'provider':'gemini_interactions_tts','api_key_env':'GEMINI_API_KEY','model':'','voice':'','style':'','max_characters_per_request':10000},
         'alignment':{'provider':'words_import','words_file':'words.bound.json'},'stitch':{'gap_ms':0},'comparison_aliases':{},'cues':[],
         'motion':{'entry_frames':12,'min_read_frames':30}}
    if client_profile is not None:
        import client_profile as CP
        profile=CP.load(client_profile)
        cfg['language']=profile['audience']['language'];cfg['tts'].update(profile['narration'])
        from .core import file_sha
        atomic_json(root/'CHANNEL_PROFILE.json',profile,replace=False)
        cfg['client_profile']={'file':'CHANNEL_PROFILE.json','sha256':file_sha(root/'CHANNEL_PROFILE.json')}
    atomic_json(root/'audio.project.json',cfg,replace=False)
    atomic_json(root/'spans.json',{'spans':[{'shot_id':'intro','narration':'Replace this with your locked narration.'}]},replace=False)
    atomic_bytes(root/'PRIVATE.env.example',b'GEMINI_API_KEY=\nOPENAI_API_KEY=\n',replace=False)
    atomic_bytes(root/'.gitignore',b'.env\n.env.*\n!*.env.example\nPRIVATE.env\n*.key\n.audioflow/\n',replace=False)
    return {'status':'CONFIG_TEMPLATE_ONLY','next':'Edit project configuration and locked source; select and prepare an actual alignment adapter. Do not upload a private env file to chat.','publish_ready':False}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    x=sub.add_parser('audit-clock');x.add_argument('--host',required=True);x.add_argument('--timing',required=True)
    x=sub.add_parser('reconcile-request');x.add_argument('--project',required=True);x.add_argument('--attempt-file',required=True);x.add_argument('--expected-sha256',required=True);x.add_argument('--decision',required=True,choices=['NOT_CHARGED_RETRY','CHARGED_RETRY_AUTHORIZED']);x.add_argument('--evidence',required=True)
    x=sub.add_parser('alignment-ready');x.add_argument('--project',required=True)
    x=sub.add_parser('acknowledge-restore');x.add_argument('--project',required=True);x.add_argument('--expected-sha256',required=True);x.add_argument('--evidence',required=True)
    x=sub.add_parser('init');x.add_argument('folder');x.add_argument('--client-profile',help='Explicit resolved client profile JSON; omitted keeps this generic AudioFlow template unadopted')
    for name in ['plan','run','install-diagnostic']:
        x=sub.add_parser(name);x.add_argument('--project',required=True)
        if name in ['plan','run']:x.add_argument('--audio',help='Existing final audio; omit only for intentional synthesis')
        if name=='run':x.add_argument('--env-file');x.add_argument('--confirm-plan',required=True)
        if name=='install-diagnostic':x.add_argument('--host',required=True);x.add_argument('--replace-estimated',action='store_true')
    for name in ['ctc-plan','ctc-review']:
        x=sub.add_parser(name);x.add_argument('--request',required=True)
        if name=='ctc-review':x.add_argument('--confirm-plan',required=True)
    x=sub.add_parser('ctc-audio-prepare');x.add_argument('--request',required=True)
    x=sub.add_parser('ctc-audio-run');x.add_argument('--prepared-plan',required=True);x.add_argument('--confirm-plan',required=True)
    x=sub.add_parser('ctc-status-view');x.add_argument('--report',required=True);x.add_argument('--output',required=True)
    x.add_argument('--annotations');x.add_argument('--listening-audio');x.add_argument('--listening-sha256')
    x=sub.add_parser('owner-export',help='After Text Lock: NARRATION_SCRIPT.txt + VOICE_DIRECTION.txt for manual narration');x.add_argument('project');x.add_argument('--host',default='04_REMOTION_EPISODE');x.add_argument('--script')
    x=sub.add_parser('owner-intake',help='Validate and accept the owner audio package (OWNER_AUDIO/)');x.add_argument('project');x.add_argument('--host',default='04_REMOTION_EPISODE');x.add_argument('--package',default='OWNER_AUDIO');x.add_argument('--allow-estimated-timing',action='store_true')
    x=sub.add_parser('owner-align',help='Tolerant anchor alignment (stop rule enforced)');x.add_argument('project');x.add_argument('--override-reason')
    x=sub.add_parser('owner-confirm',help='Record the owner listening-checkpoint answer');x.add_argument('project');x.add_argument('--message');x.add_argument('--results');x.add_argument('--all-pass',action='store_true');x.add_argument('--timing-report')
    args=p.parse_args(argv)
    if args.command.startswith('owner-'):
        from . import owner_audio as O
        try:
            if args.command=='owner-export':r=O.export(args.project,args.host,args.script)
            elif args.command=='owner-intake':r=O.intake(args.project,args.host,args.package,args.allow_estimated_timing)
            elif args.command=='owner-align':r=O.align(args.project,None,args.override_reason)
            else:r=O.confirm(args.project,args.message,args.results,args.all_pass,args.timing_report)
        except (Blocked,ValueError,OSError,KeyError) as e:print('BLOCKED: '+str(e));return 1
        print(r['line']);return 0 if r['status'] in ('PASS','PASS_WITH_WARNINGS','FAIL_ESCALATED_TO_LISTENING','CONFIRMED') else 1
    try:
        if args.command=='audit-clock':
            try: from .remotion import audit_clock
            except ImportError: raise Blocked('Studio diagnostic is unavailable in the Phase 1 kit') from None
            result=audit_clock(args.host,args.timing)
        elif args.command=='ctc-status-view':
            from .ctc_review_axes import write_review_axes
            result=write_review_axes(args.report,args.output,args.annotations,args.listening_audio,args.listening_sha256)
        elif args.command in {'ctc-audio-prepare','ctc-audio-run'}:
            from .ctc_audio import prepare_existing_audio,execute_prepared
            result=prepare_existing_audio(args.request) if args.command=='ctc-audio-prepare' else execute_prepared(args.prepared_plan,args.confirm_plan)
        elif args.command in {'ctc-plan','ctc-review'}:
            from .ctc_review import make_ctc_plan,run_ctc_review
            result=make_ctc_plan(args.request) if args.command=='ctc-plan' else run_ctc_review(args.request,args.confirm_plan)
        elif args.command=='init':result=initialize(args.folder,args.client_profile)
        else:
            project=load_project(args.project)
            if args.command=='alignment-ready':
                from .providers import local_readiness
                if project['config']['alignment']['provider']!='faster_whisper_local':raise Blocked('Local readiness applies only to the selected local adapter')
                result=local_readiness(project['config']['alignment'],project['root'])
            elif args.command=='acknowledge-restore':
                from .workflow import restore_clearance
                result=restore_clearance(project,args.expected_sha256,args.evidence)
            elif args.command=='plan':result=make_plan(project,args.audio)
            elif args.command=='run':
                # The native run consumer validates applicable research once.
                result=run(project,args.audio,args.env_file,args.confirm_plan)
            elif args.command=='reconcile-request':
                from .workflow import reconcile_request
                result=reconcile_request(project,args.attempt_file,args.expected_sha256,args.decision,args.evidence)
            else:
                try: from .remotion import install_diagnostic
                except ImportError: raise Blocked('Studio diagnostic is unavailable in the Phase 1 kit') from None
                result=install_diagnostic(project,args.host,args.replace_estimated)
        print(json.dumps(result,ensure_ascii=False,indent=2));return 0
    except Blocked as e:print(json.dumps({'status':'BLOCKED','reason':str(e),'publish_ready':False},ensure_ascii=False),file=sys.stderr);return 1
    except Exception:
        # Raw provider/system exceptions may contain credentials. Never serialize their repr.
        print(json.dumps({'status':'BLOCKED','reason':'Unexpected execution failure; no fallback timing or approval generated','publish_ready':False}),file=sys.stderr);return 1
