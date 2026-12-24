import json,hashlib,shutil
from pathlib import Path
from PIL import Image,ImageFilter,ImageEnhance
ROOT=Path.cwd(); PKT=ROOT/'docs/ledger/task/e27-1929-crash'
doc=json.loads((PKT/'shotlist.json').read_text()); pool=json.loads((PKT/'pool.json').read_text())
shots={s['shot_id']:s for s in doc['shots']}
# shift back up (mouth clear of plate, dy within tol)
for sid,dy in {}.items():  # shifts applied in first run 2026-12-24
 f=ROOT/'runtime/e27/assets'/shots[sid]['asset']['file']
 im=Image.open(f).convert('RGB')
 bg=im.filter(ImageFilter.GaussianBlur(40)); bg=ImageEnhance.Brightness(bg).enhance(0.55)
 bg.paste(im,(0,-dy)); bg.save(f,quality=90); print(sid,'up',dy)
# swap NumberCard backings to no-face period images, viewed directly
swaps={'E27_12':('l139.jpg',1922,'Automatic ticker apparatus, New York Stock Exchange central control station, 1922; no people'),
       'E27_45':('l153.jpg',1927,'New York Stock Exchange building, 1927 postcard, caption cropped; tiny street figures only')}
pf=json.loads((PKT/'pool-full.json').read_text())['assets']
items={e['file']:e for e in (pf.values() if isinstance(pf,dict) else pf)}
for sid,(src,year,ident) in swaps.items():
 old=shots[sid]['asset']['file']; new=f"e27-{sid[-3:]}-{src[:-4]}.jpg"
 im=Image.open(ROOT/'runtime/e27/pool'/src).convert('RGB')
 if sid=='E27_45': im=im.crop((0,0,im.width,int(im.height*0.93)))
 # pad to 1920x1080 blurred
 bg=im.resize((1920,1080)).filter(ImageFilter.GaussianBlur(40)); bg=ImageEnhance.Brightness(bg).enhance(0.55)
 fg=im.copy(); fg.thumbnail((1824,1015))
 bg.paste(fg,((1920-fg.width)//2,(1080-fg.height)//2)); bg.save(ROOT/'runtime/e27/assets'/new,quality=90)
 shots[sid]['asset']['file']=new
 shots[sid]['props']['focal']={'x':0.5,'y':0.4}
 c=shots[sid]['props']['camera']; c['tyFrom']=0.0; c['tyTo']=0.0; c['scaleFrom']=1.0; c['scaleTo']=1.06
 key=[k for k,v in pool['assets'].items() if v['file']==old][0]; e=pool['assets'].pop(key); cand=items[src]
 e.update(file=new,identity_as_read=f'Viewed directly 2026-12-24: {ident}',
   license=cand['license'],license_provenance=cand['source_page_url'],source_page_url=cand['source_page_url'],
   subject=cand['title'],depicted_period=[year,year],source_year=year,source_date_text=cand['date'])
 e.pop('text_block',None)
 b=(ROOT/'runtime/e27/assets'/new).read_bytes(); e['sha256']=hashlib.sha256(b).hexdigest(); e['bytes']=len(b); e['size_px']=[1920,1080]
 pool['assets'][new[:-4]]=e
 (ROOT/'runtime/e27/assets'/old).unlink(missing_ok=True)
 print(sid,old,'->',new)
# refresh sha for shifted
for sid in ('E27_02','E27_03','E27_42','E27_66','E27_28'):
 fn=shots[sid]['asset']['file']; e=[v for v in pool['assets'].values() if v['file']==fn][0]
 b=(ROOT/'runtime/e27/assets'/fn).read_bytes(); e['sha256']=hashlib.sha256(b).hexdigest(); e['bytes']=len(b)
 if e.get('text_block'): e['text_block']['source_sha256']=e['sha256']
# drop stale adjudications for changed shots
adj=json.loads((PKT/'build/face-adjudications.json').read_text())
adj=[r for r in adj if r['shot_id'] not in ('E27_12','E27_28','E27_45','E27_02','E27_03','E27_42','E27_66')]
(PKT/'build/face-adjudications.json').write_text(json.dumps(adj,indent=1)+'\n')
(PKT/'shotlist.json').write_text(json.dumps(doc,indent=1)+'\n')
(PKT/'pool.json').write_text(json.dumps(pool,indent=1)+'\n')
print('round6 done, adjudications',len(adj))
