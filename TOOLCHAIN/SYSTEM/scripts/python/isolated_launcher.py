"""Trusted namespace setup only. Third-party code runs only after all caps drop.
Linux x86_64, uid1000, util-linux --keep-caps PID1 contract. No fallback.
"""
import ctypes,fcntl,json,os,pathlib,shutil,socket,struct,sys,tempfile
P=pathlib.Path;spec=json.loads(P(sys.argv[1]).read_text());libc=ctypes.CDLL(None,use_errno=True)
def mount(src,dst,kind=None,flags=0,data=None):
 b=lambda x:None if x is None else os.fsencode(x)
 if libc.mount(b(src),b(dst),b(kind),ctypes.c_ulong(flags),b(data))!=0:
  e=ctypes.get_errno();raise OSError(e,os.strerror(e),str(dst))
def prctl(option,arg=0,arg2=0):
 if libc.prctl(option,arg,arg2,0,0)==-1:
  e=ctypes.get_errno();raise OSError(e,os.strerror(e))
assert os.getuid()==1000 and os.getpid()==1,'Unsupported namespace identity; do not remove this boundary'
for name in ['host','dependencies','node','browser','output','worker']:
 p=P(spec[name]);assert p.is_absolute() and p.exists() and not p.is_symlink(),name
command=spec['command'];assert isinstance(command,list) and command and command[0]=='/runtime/bin/node'
assert command[1]=='/worker/smoke.cjs' or command[1].startswith('/deps/@remotion/cli/')
assert all(isinstance(x,str) and '\x00'not in x for x in command)
r=P(tempfile.mkdtemp(prefix='ledger-exact-isolation.'));print('ROOT='+str(r),flush=True)
mount(None,'/',flags=(1<<18)|(1<<14));mount('tmpfs',r,'tmpfs',2|4,'mode=755')
for name in ['usr','proc','tmp','dev','input','project','deps','runtime','browser','output','worker','etc']:(r/name).mkdir()
(r/'tmp').chmod(0o1777);(r/'etc/hosts').write_text('127.0.0.1 localhost\n::1 localhost\n');(r/'etc/nsswitch.conf').write_text('hosts: files\n')
for name,target in [('bin','usr/bin'),('lib','usr/lib'),('lib64','usr/lib64')]:os.symlink(target,r/name)
for source,target in [('/usr','usr'),(spec['host'],'input'),(spec['dependencies'],'deps'),(spec['node'],'runtime'),(spec['browser'],'browser')]:
 mount(source,r/target,flags=4096|16384);mount(None,r/target,flags=32|4096|1|1024)
# Copy only render-host source, never episode/account roots. Refuse input links except
# the dependency/output pointers replaced by fixed inner links. No third-party code.
for p in (r/'input').iterdir():
 if p.name in ['node_modules','out','.git']:continue
 if p.is_symlink() or (p.is_dir() and any(x.is_symlink() for x in p.rglob('*'))):raise ValueError('Symlink render input refused')
 if p.is_dir():shutil.copytree(p,r/'project'/p.name)
 elif p.is_file():shutil.copyfile(p,r/'project'/p.name)
os.symlink('/deps',r/'project/node_modules');os.symlink('/output',r/'project/out')
mount(r/'project',r/'project',flags=4096);mount(None,r/'project',flags=32|4096|1|1024)
for name in ['isolated_worker.py','smoke.cjs']:
 shutil.copyfile(P(spec['worker']).parent/name,r/'worker'/name)
(r/'worker/command.json').write_text(json.dumps(command))
mount(r/'worker',r/'worker',flags=4096);mount(None,r/'worker',flags=32|4096|1|1024)
for name in ['null','zero','urandom','random']:
 (r/'dev'/name).touch();mount('/dev/'+name,r/'dev'/name,flags=4096)
(r/'dev/shm').mkdir();mount('tmpfs',r/'dev/shm','tmpfs',2|4|8,'size=64m')
mount('proc',r/'proc','proc',2|4|8,'hidepid=2')
for name in ['sys','fs','irq','bus']:
 target=r/'proc'/name
 if target.is_dir():mount(target,target,flags=4096);mount(None,target,flags=32|4096|1|2|4|8|(1<<21))
for name in ['kcore','keys','timer_list','sched_debug','sysrq-trigger']:
 target=r/'proc'/name
 if target.exists():mount('/dev/null',target,flags=4096);mount(None,target,flags=32|4096|1)
mount(spec['output'],r/'output',flags=4096)
assert not any(line.strip() for line in P('/proc/net/route').read_text().splitlines()[1:])
with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as control:
 req=struct.pack('16sH14x',b'lo',0);flags=struct.unpack('16sH14x',fcntl.ioctl(control.fileno(),0x8913,req))[1]
 fcntl.ioctl(control.fileno(),0x8914,struct.pack('16sH14x',b'lo',flags|1))
os.chroot(r);os.chdir('/project')
for cap in range(64):
 if libc.prctl(24,cap,0,0,0)==-1 and ctypes.get_errno()!=22:raise OSError(ctypes.get_errno(),'bounding cap drop')
prctl(47,4);prctl(38,1)
class Header(ctypes.Structure):_fields_=[('version',ctypes.c_uint32),('pid',ctypes.c_int)]
class Data(ctypes.Structure):_fields_=[('effective',ctypes.c_uint32),('permitted',ctypes.c_uint32),('inheritable',ctypes.c_uint32)]
h=Header(0x20080522,0);d=(Data*2)();assert libc.capset(ctypes.byref(h),d)==0
os.closerange(3,4096)
os.execve('/usr/bin/python3.13',['/usr/bin/python3.13','-I','-S','/worker/isolated_worker.py'],{'PATH':'/runtime/bin:/usr/bin:/bin','HOME':'/tmp','TMPDIR':'/tmp','LANG':'C.UTF-8','LEDGER_PINNED_BROWSER':'/browser/chrome'})
