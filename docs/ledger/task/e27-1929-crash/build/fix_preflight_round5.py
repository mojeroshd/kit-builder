import json,hashlib
from pathlib import Path
from PIL import Image,ImageFilter,ImageEnhance
ROOT=Path.cwd(); PKT=ROOT/'docs/ledger/task/e27-1929-crash'
doc=json.loads((PKT/'shotlist.json').read_text()); pool=json.loads((PKT/'pool.json').read_text())
shots={s['shot_id']:s for s in doc['shots']}
# word-sync
shots['E27_84']['props']['caption']['out']=11.55
shots['E27_27']['props']['label']['reveal']=[0.0,0.45]
# occlusion: shift image up via ty
for sid in ('E27_12','E27_27','E27_45','E27_81'):
 c=shots[sid]['props']['camera']; c['tyFrom']=-10.0; c['tyTo']=-10.0
# zoom: translate padded asset down so eye near centre; reblur bg for unregistered
shift={'E27_02':180,'E27_03':230,'E27_42':240,'E27_66':215,'E27_28':300}
for sid,dy in shift.items():
 f=ROOT/'runtime/e27/assets'/shots[sid]['asset']['file']
 im=Image.open(f).convert('RGB'); w,h=im.size
 bg=im.filter(ImageFilter.GaussianBlur(40)); bg=ImageEnhance.Brightness(bg).enhance(0.55)
 bg.paste(im,(0,dy)); bg.save(f,quality=90)
 print(sid,'shifted',dy)
for sid in ('E27_23','E27_73'):
 f=ROOT/'runtime/e27/assets'/shots[sid]['asset']['file']
 im=Image.open(f).convert('RGB'); w,h=im.size
 # strong blur whole then paste centre foreground strip (approx fg width 62%)
 bg=im.filter(ImageFilter.GaussianBlur(60)); bg=ImageEnhance.Brightness(bg).enhance(0.5)
 fw=int(w*0.62); x0=(w-fw)//2
 bg.paste(im.crop((x0,0,x0+fw,h)),(x0,0)); bg.save(f,quality=90)
 print(sid,'reblurred')
# pool sha refresh for touched
touched={shots[s]['asset']['file'] for s in list(shift)+['E27_23','E27_73']}
for e in (pool['assets'].values() if isinstance(pool['assets'],dict) else pool['assets']):
 if e['file'] in touched:
  b=(ROOT/'runtime/e27/assets'/e['file']).read_bytes()
  e['sha256']=hashlib.sha256(b).hexdigest(); e['bytes']=len(b)
  if e.get('text_block'): e['text_block']['source_sha256']=e['sha256']
(PKT/'shotlist.json').write_text(json.dumps(doc,indent=1)+'\n')
(PKT/'pool.json').write_text(json.dumps(pool,indent=1)+'\n')
print('round5 done')
