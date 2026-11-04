"""Verify actual inherited boundary before pinned Node/dependency execution."""
import ctypes,json,os,pathlib,subprocess,sys
P=pathlib.Path;libc=ctypes.CDLL(None,use_errno=True)
class H(ctypes.Structure):_fields_=[('version',ctypes.c_uint32),('pid',ctypes.c_int)]
class D(ctypes.Structure):_fields_=[('effective',ctypes.c_uint32),('permitted',ctypes.c_uint32),('inheritable',ctypes.c_uint32)]
h=H(0x20080522,0);d=(D*2)();assert libc.capget(ctypes.byref(h),d)==0
assert all(getattr(x,k)==0 for x in d for k in ['effective','permitted','inheritable'])
assert libc.prctl(39,0,0,0,0)==1 and os.geteuid()==1000 and os.getpid()==1
assert P('/proc/self/exe').exists() and P('/proc/self/stat').read_text()
assert [p.name for p in P('/proc').iterdir() if p.name.isdigit()]==['1']
assert not any(P(p).exists() for p in ['/data','/home','/root','/vercel'])
for c in range(64):
 bit=libc.prctl(23,c,0,0,0);assert bit==0 or (bit==-1 and ctypes.get_errno()==22)
assert not any(k for k in os.environ if any(t in k for t in ['TOKEN','SECRET','KEY','NODE_OPTIONS','PROXY']))
assert not any(line.strip() for line in P('/proc/net/route').read_text().splitlines()[1:])
for name in ['project','deps','runtime','browser','worker','usr']:
 try:P('/'+name,'__ledger_boundary_write_probe__').write_text('probe')
 except OSError as exc:assert exc.errno in (30,13),(name,exc.errno)
 else:raise ValueError('Readonly boundary failed: '+name)
print('BOUNDARY_PASS_PRIVATE_PID_PROC_ZERO_CAPS_NO_NEW_PRIVS_READONLY_NO_EXTERNAL_ROUTE',flush=True)
command=json.loads(P('/worker/command.json').read_text())
p=subprocess.run(command,timeout=10800)
sys.exit(p.returncode)
