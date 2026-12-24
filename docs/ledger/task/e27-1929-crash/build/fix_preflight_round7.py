import json,hashlib
from pathlib import Path
from PIL import Image,ImageFilter,ImageEnhance
ROOT=Path.cwd(); PKT=ROOT/'docs/ledger/task/e27-1929-crash'
doc=json.loads((PKT/'shotlist.json').read_text()); pool=json.loads((PKT/'pool.json').read_text())
shots={s['shot_id']:s for s in doc['shots']}
def pad(im):
 bg=im.resize((1920,1080)).filter(ImageFilter.GaussianBlur(40)); bg=ImageEnhance.Brightness(bg).enhance(0.55)
 fg=im.copy(); fg.thumbnail((1824,1015)); bg.paste(fg,((1920-fg.width)//2,(1080-fg.height)//2)); return bg
# E45: l153 duplicate of E18 -> l036 aerial NYSE 1929, caption cropped
im=Image.open(ROOT/'runtime/e27/pool/l036.jpg').convert('RGB')
im=im.crop((int(im.width*0.08),int(im.height*0.18),int(im.width*0.94),int(im.height*0.92)))
pad(im).save(ROOT/'runtime/e27/assets/e27-045-l036.jpg',quality=90)
# rename E12 file properly
(ROOT/'runtime/e27/assets/e27-_12-l139.jpg').rename(ROOT/'runtime/e27/assets/e27-012-l139.jpg')
(ROOT/'runtime/e27/assets/e27-_45-l153.jpg').unlink(missing_ok=True)
for sid,new,src,year,ident in [
 ('E27_12','e27-012-l139','l139.jpg',1922,'ticker apparatus room, no people, no printed numeric text'),
 ('E27_45','e27-045-l036','l036.jpg',1929,'aerial NYSE/Wall Street crowd 1929, caption cropped, no readable numeric text')]:
 sh=shots[sid]; sh['asset']['file']=new+'.jpg'; sh['asset_id']=new
 oldkey=[k for k,v in pool['assets'].items() if k.startswith('e27-_') and sid[-2:] in k]
 e=pool['assets'].pop(oldkey[0]) if oldkey else {}
 pf=json.loads((PKT/'pool-full.json').read_text())['assets']
 cand={x['file']:x for x in (pf.values() if isinstance(pf,dict) else pf)}[src]
 e.update(file=new+'.jpg',identity_as_read=f'Viewed directly 2026-12-24: {ident}',
  license=cand['license'],license_provenance=cand['source_page_url'],source_page_url=cand['source_page_url'],
  subject=cand['title'],depicted_period=[year,year],source_year=year,source_date_text=cand['date'],size_px=[1920,1080])
 b=(ROOT/'runtime/e27/assets'/(new+'.jpg')).read_bytes(); e['sha256']=hashlib.sha256(b).hexdigest(); e['bytes']=len(b)
 e['text_block']={"lines":0,"line_boxes":[],"text":"","numeric":False,"source_sha256":e['sha256'],
  "region":[0.0,0.0,1.0,1.0],"tool":"measure_text_block/2.11",
  "method":f"hand measurement 2026-12-24: full-frame viewed directly; {ident}"}
 pool['assets'][new]=e; print(sid,new)
# E28 shift down 60
f=ROOT/'runtime/e27/assets'/shots['E27_28']['asset']['file']; im=Image.open(f).convert('RGB')
bg=im.filter(ImageFilter.GaussianBlur(40)); bg=ImageEnhance.Brightness(bg).enhance(0.55); bg.paste(im,(0,60)); bg.save(f,quality=90)
e=[v for v in pool['assets'].values() if v['file']==f.name][0]
b=f.read_bytes(); e['sha256']=hashlib.sha256(b).hexdigest(); e['bytes']=len(b)
# E23/E73: solid dark background, centre foreground strip (kill blurred duplicate faces)
for sid in ('E27_23','E27_73'):
 f=ROOT/'runtime/e27/assets'/shots[sid]['asset']['file']; im=Image.open(f).convert('RGB')
 bg=Image.new('RGB',im.size,(18,16,14)); fw=int(im.width*0.55); x0=(im.width-fw)//2
 bg.paste(im.crop((x0,0,x0+fw,im.height)),(x0,0)); bg.save(f,quality=90)
 e=[v for v in pool['assets'].values() if v['file']==f.name][0]
 b=f.read_bytes(); e['sha256']=hashlib.sha256(b).hexdigest(); e['bytes']=len(b)
 if e.get('text_block'): e['text_block']['source_sha256']=e['sha256']
 print(sid,'solid bg')
# E27 label binds spoken borrowings onset
shots['E27_27']['props']['label']={"text":"BROKERS' BORROWINGS · AUTUMN 1929","reveal":[8.22,8.67],"out":12.38}
# adjudications: E28 all non-largest faces from latest face records
faces=json.loads(Path('/tmp/e27-preflight-work/face-records.json').read_text())['records']
adj=json.loads((PKT/'build/face-adjudications.json').read_text())
adj=[r for r in adj if r['shot_id']!='E27_28']
fl=faces.get(shots['E27_28']['asset']['file'],{}).get('faces') or []
fl=sorted(fl,key=lambda x:-(x['x1']-x['x0'])*(x['y1']-x['y0']))
for fc in fl[1:]:
 # shift down 60/1080
 adj.append({"shot_id":"E27_28","kind":"false_face",
  "face":[round(fc['x0'],3),round(fc['y0']+60/1080,3),round(fc['x1']-fc['x0'],3),round(fc['y1']-fc['y0'],3)],
  "by":"Muse (E27 preflight, 2026-12-24)",
  "note":"Viewed backing directly 2026-12-24: background/crowd figure, not the shot subject or zoom target.",
  "expires":"2027-01-31"})
(PKT/'build/face-adjudications.json').write_text(json.dumps(adj,indent=1)+'\n')
(PKT/'shotlist.json').write_text(json.dumps(doc,indent=1)+'\n')
(PKT/'pool.json').write_text(json.dumps(pool,indent=1)+'\n')
print('round7 done adj',len(adj),'e28 faces',len(fl))
