import json,hashlib
from pathlib import Path
from PIL import Image,ImageFilter,ImageEnhance
ROOT=Path.cwd(); PKT=ROOT/'docs/ledger/task/e27-1929-crash'
doc=json.loads((PKT/'shotlist.json').read_text()); pool=json.loads((PKT/'pool.json').read_text())
shots={s['shot_id']:s for s in doc['shots']}
def pad(im):
 bg=im.resize((1920,1080)).filter(ImageFilter.GaussianBlur(40)); bg=ImageEnhance.Brightness(bg).enhance(0.55)
 fg=im.copy(); fg.thumbnail((1824,1015)); bg.paste(fg,((1920-fg.width)//2,(1080-fg.height)//2)); return bg
# E28 swap crowd group -> Bank of America building Wall St 1927 (viewed, no faces)
im=Image.open(ROOT/'runtime/e27/pool/l037.jpg').convert('RGB')
im=im.crop((int(im.width*0.04),int(im.height*0.03),int(im.width*0.97),int(im.height*0.96)))
pad(im).save(ROOT/'runtime/e27/assets/e27-028-l037.jpg',quality=90)
sh=shots['E27_28']; old=sh['asset']['file']; sh['asset']['file']='e27-028-l037.jpg'; sh['asset_id']='e27-028-l037'
sh['props']['focal']={'x':0.5,'y':0.4}
e=pool['assets'].pop([k for k,v in pool['assets'].items() if v['file']==old][0])
pf=json.loads((PKT/'pool-full.json').read_text())['assets']
cand={x['file']:x for x in (pf.values() if isinstance(pf,dict) else pf)}['l037.jpg']
e.update(file='e27-028-l037.jpg',identity_as_read='Viewed directly 2026-12-24: Bank of America building, Wall Street, 1927; no people',
 license=cand['license'],license_provenance=cand['source_page_url'],source_page_url=cand['source_page_url'],
 subject=cand['title'],depicted_period=[1927,1927],source_year=1927,source_date_text=cand['date'],size_px=[1920,1080])
e.pop('text_block',None)
b=(ROOT/'runtime/e27/assets/e27-028-l037.jpg').read_bytes(); e['sha256']=hashlib.sha256(b).hexdigest(); e['bytes']=len(b)
pool['assets']['e27-028-l037']=e
(ROOT/'runtime/e27/assets'/old).unlink(missing_ok=True)
# E73 narrower solid strip
f=ROOT/'runtime/e27/assets'/shots['E27_73']['asset']['file']; im=Image.open(f).convert('RGB')
bg=Image.new('RGB',im.size,(18,16,14)); fw=int(im.width*0.44); x0=(im.width-fw)//2
bg.paste(im.crop((x0,0,x0+fw,im.height)),(x0,0)); bg.save(f,quality=90)
e=[v for v in pool['assets'].values() if v['file']==f.name][0]
b=f.read_bytes(); e['sha256']=hashlib.sha256(b).hexdigest(); e['bytes']=len(b)
if e.get('text_block'): e['text_block']['source_sha256']=e['sha256']
adj=json.loads((PKT/'build/face-adjudications.json').read_text())
adj=[r for r in adj if r['shot_id'] not in ('E27_28',)]
(PKT/'build/face-adjudications.json').write_text(json.dumps(adj,indent=1)+'\n')
(PKT/'shotlist.json').write_text(json.dumps(doc,indent=1)+'\n')
(PKT/'pool.json').write_text(json.dumps(pool,indent=1)+'\n')
print('round8 done adj',len(adj))
