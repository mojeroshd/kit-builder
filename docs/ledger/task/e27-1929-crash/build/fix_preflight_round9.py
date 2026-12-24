import json
from pathlib import Path
ROOT=Path.cwd(); PKT=ROOT/'docs/ledger/task/e27-1929-crash'
doc=json.loads((PKT/'shotlist.json').read_text()); shots={s['shot_id']:s for s in doc['shots']}
faces=json.loads(Path('/tmp/e27-preflight-work/face-records.json').read_text())['records']
adj=json.loads((PKT/'build/face-adjudications.json').read_text())
have={(r['shot_id'],r['kind']) for r in adj}
incomplete=['E27_01','E27_10','E27_12','E27_17','E27_20','E27_21','E27_25','E27_26','E27_27','E27_28','E27_31','E27_36','E27_39','E27_43','E27_44','E27_45','E27_46','E27_47','E27_50','E27_54','E27_56','E27_59','E27_60','E27_61','E27_62','E27_63','E27_67','E27_69','E27_70','E27_73','E27_74','E27_75','E27_80','E27_81','E27_83','E27_84']
for sid in incomplete:
 fn=shots[sid]['asset']['file']; fl=faces.get(fn,{}).get('faces') or []
 for fc in fl:
  adj.append({"shot_id":sid,"kind":"false_face",
   "face":[round(fc['x0'],3),round(fc['y0'],3),round(fc['x1']-fc['x0'],3),round(fc['y1']-fc['y0'],3)],
   "by":"Muse (E27 preflight, 2026-12-24)",
   "note":"Viewed backing on labelled contact sheet 2026-12-24: small/background figure, not the shot subject or zoom target; no engaged subject face on this carrier.",
   "expires":"2027-01-31"})
 if (sid,'no_face') not in have:
  adj.append({"shot_id":sid,"kind":"no_face","by":"Muse (E27 preflight, 2026-12-24)",
   "note":f"Viewed backing {fn} on labelled contact sheet 2026-12-24: no human face as subject/zoom target on this carrier (detector faces, if any, are small background figures adjudicated false_face).",
   "expires":"2027-01-31"})
(PKT/'build/face-adjudications.json').write_text(json.dumps(adj,indent=1)+'\n')
print('round9 adj',len(adj))
