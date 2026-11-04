"""Process-local offline test tripwire, not a security sandbox."""
from pathlib import Path
import sys
EVENTS=[]
def install():
 def audit(event,args):
  if event.startswith('socket.') or event in {'urllib.Request','os.system'}:
   EVENTS.append({'event':event,'blocked':True});raise RuntimeError('Offline test network/system call denied')
  if event in {'subprocess.Popen','os.posix_spawn','os.posix_spawnp'}:
   argv=args[1];ok=False
   if isinstance(argv,(list,tuple)) and argv and Path(str(argv[0])).resolve()==Path(sys.executable).resolve():
    xs=list(map(str,argv[1:]));xs=[x for x in xs if x not in ['-B','-I']]
    if xs:
     name=Path(xs[0]).name;rest=xs[1:]
     if name=='run.py' and rest:
      ok=rest[0] in ['build','check','export','workflow','recipe','--help'] or rest[:2]==['synthetic-test','prepare'] or (rest[0]=='project' and len(rest)>1 and rest[1] in ['status','record']) or (rest[0]=='duration' and len(rest)>1 and rest[1] in ['template','plan','status','assess-wav']) or (rest[0]=='research' and len(rest)>1 and rest[1] in ['status','select','import-transcript','bind-comparison'])
     elif name=='project_workflow.py' and rest:ok=rest[0] in ['prepare-offline','check-offline','record-offline-draft','init-local','resume-local','attach-research','status']
     elif name=='adaptive_duration.py' and rest:ok=rest[0] in ['template','plan','status','assess-wav']
     elif name=='evidence_tools.py' and rest:ok=rest[0]=='episode-check'
     elif name=='working_recipe.py' and rest:ok=rest[0] in ['show','check']
     elif name=='research_stage.py' and rest:ok=rest[0] in ['status','select','import-transcript','bind-comparison']
     elif name=='kit.py' and rest:ok=rest[0] in ['start','history','health','verify','journal-init','journal-add','do']
   if not ok:
    EVENTS.append({'event':event,'blocked':True,'executable':str(argv[0] if isinstance(argv,(list,tuple)) else argv)});raise RuntimeError('Offline test subprocess denied')
 sys.addaudithook(audit)
