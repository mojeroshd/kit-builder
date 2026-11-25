"""Structured quantities at ledger creation. Extraction is REVIEW ONLY, never approval."""
from decimal import Decimal,InvalidOperation,localcontext
from pathlib import Path
import csv,io,re
from front_common import *
NUMBER_WORDS='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million billion trillion first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth twentieth thirtieth fortieth fiftieth sixtieth seventieth eightieth ninetieth hundredth thousandth'.split()
WORDS=re.compile(r'\b(?:'+'|'.join(NUMBER_WORDS)+r')\b',re.I)
DIGIT=re.compile(r'(?<![\w.])(?:US\$|USD\s*|EUR\s*|GBP\s*|\$|€|£)?[+-]?\d+(?:,\d{3})*(?:\.\d+)?(?:\s*(?:million|billion|trillion|thousand))?(?:%|\s+percent)?(?:st|nd|rd|th)?(?!\w)',re.I)
SCALES={'thousand':1000,'million':10**6,'billion':10**9,'trillion':10**12}
MONTH=re.compile(r'\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\b',re.I)
def faithful_rounding(precise,spoken):
 """A declared spoken value is faithful only when it is the precise value
 rounded (half-up) at the precision the spoken form itself carries: the last
 significant digit of the spoken string fixes the quantum (37.6M declared as
 38000000 is faithful; declared as 39000000 is not). A restatement of the
 precise value is not a rounding declaration."""
 from decimal import ROUND_HALF_UP
 try:p=Decimal(precise);s=Decimal(spoken)
 except InvalidOperation:return False
 if s==p:return False
 if '.' in spoken:quantum=Decimal(1).scaleb(-len(spoken.split('.',1)[1]))
 else:
  digits=spoken.lstrip('+-');quantum=Decimal(1).scaleb(len(digits)-len(digits.rstrip('0')))
 return p.quantize(quantum,rounding=ROUND_HALF_UP)==s
def candidates(text,word_review=False):
 rows=[];occupied=[]
 for m in re.finditer(r'(?<!\d)\d{4}-\d{2}(?:-\d{2})?(?!\d)',text):
  rows.append({'literal':m.group(),'value':m.group(),'type':'date','unit':None,'currency':None,'date':m.group(),'start':m.start(),'end':m.end()});occupied.append((m.start(),m.end()))
 # Preserve month precision when narration uses a written month and numeric year.
 # A parenthesized source quarter is accepted only when it agrees with both.
 for m in re.finditer(r'\b(January|February|March|April|May|June|July|August|September|October|November|December)\s+([12]\d{3})(?!\w)(?:\s*\(([0-9]{4})Q([0-9]+)\))?',text,re.I):
  if any(m.start()<b and m.end()>a for a,b in occupied):continue
  month=('january','february','march','april','may','june','july','august','september','october','november','december').index(m.group(1).lower())+1
  value=m.group(2)+'-'+str(month).zfill(2)
  if m.group(3) and (m.group(3)!=m.group(2) or int(m.group(4))!=(month-1)//3+1):value=None
  rows.append({'literal':m.group(),'value':value,'type':'date','unit':None,'currency':None,'date':value,'start':m.start(),'end':m.end()});occupied.append((m.start(),m.end()))
 for m in DIGIT.finditer(text):
  if any(m.start()<b and m.end()>a for a,b in occupied):continue
  literal=m.group();n=re.search(r'[+-]?\d+(?:,\d{3})*(?:\.\d+)?',literal).group();value=Decimal(n.replace(',',''));scale=next((v for k,v in SCALES.items() if re.search(r'\b'+k+r'\b',literal,re.I)),1)
  with localcontext() as context:
   context.prec=max(28,len(n)+len(str(scale))+4);value*=scale
  currency='USD' if literal.startswith(('US$','USD')) else 'EUR' if literal.startswith(('EUR','€')) else 'GBP' if literal.startswith(('GBP','£')) else None
  kind='amount' if re.match(r'(US\$|USD|EUR|GBP|\$|€|£)',literal) else 'percentage' if '%' in literal or 'percent' in literal.lower() else 'ordinal' if re.search(r'(st|nd|rd|th)$',literal) else 'year' if scale==1 and len(n)==4 and 1000<=value<=2999 else 'count'
  rows.append({'literal':literal,'value':format(value,'f'),'type':kind,'unit':'percent' if kind=='percentage' else None,'currency':currency,'date':n if kind=='year' else None,'start':m.start(),'end':m.end()});occupied.append((m.start(),m.end()))
 if word_review:
  # Bounded English cardinal/scale parsing for review candidates only. Year-style
  # speech and grammatical references remain explicitly ambiguous, never normalized.
  values={w:i for i,w in enumerate(NUMBER_WORDS[:20])};values.update(dict(zip('twenty thirty forty fifty sixty seventy eighty ninety'.split(),range(20,100,10))))
  ordinals=dict(zip('first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth twentieth thirtieth fortieth fiftieth sixtieth seventieth eightieth ninetieth hundredth thousandth'.split(),list(range(1,20))+[20,30,40,50,60,70,80,90,100,1000]))
  pattern=r'\b(?:'+'|'.join(NUMBER_WORDS)+r')(?:[ -]+(?:and[ -]+)?(?:'+'|'.join(NUMBER_WORDS)+r'))*\b'
  ones_teens=set(NUMBER_WORDS[:20]);tens_words={'twenty','thirty','forty','fifty','sixty','seventy','eighty','ninety'}
  for m in re.finditer(pattern,text,re.I):
   if any(m.start()<b and m.end()>a for a,b in occupied):continue
   parts=re.findall(r'[a-z]+',m.group().lower());current=total=0;ambiguous=False;grammar=False;prev=None
   for w in parts:
    if w=='and':continue
    if w in values:
     # English cardinals compose as [ones] hundred [tens] [ones] per scale
     # group: a tens word after a ones/tens word, or a ones word after a ones
     # word, is not one cardinal ('one seventy' is never 71). Such sequences
     # stay explicitly ambiguous below, never normalized into a quantity.
     cls='ones' if w in ones_teens else 'tens'
     if (cls=='tens' and prev in ('ones','tens')) or (cls=='ones' and prev=='ones'):grammar=True
     prev=cls;current+=values[w]
    elif w=='hundred':prev='hundred';current=max(1,current)*100
    elif w in SCALES:prev='scale';total+=max(1,current)*SCALES[w];current=0
    else:ambiguous=True
   kind='AMBIGUOUS_WORD_REFERENCE'
   if len(parts)>=2 and parts[0] in ('nineteen','twenty') and all(w in values for w in parts[1:]) and 0<sum(values[w] for w in parts[1:])<100:
    current=values[parts[0]]*100+sum(values[w] for w in parts[1:]);total=0;ambiguous=False;kind='YEAR_WORD_CANDIDATE'
   elif parts[-1] in ordinals and all(w in values for w in parts[:-1]):
    current=sum(values[w] for w in parts[:-1])+ordinals[parts[-1]];total=0;ambiguous=False;kind='ORDINAL_WORD_CANDIDATE'
   elif grammar:ambiguous=True
   row={'literal':m.group(),'value':None if ambiguous else str(total+current),'type':kind,'unit':None,'currency':None,'date':None,'start':m.start(),'end':m.end()}
   if row['value'] is not None and kind=='AMBIGUOUS_WORD_REFERENCE' and total==0:
    # The standard fractional idiom '<cardinal> and a half' (optionally scaled:
    # 'one and a half million') is one spoken quantity, not the cardinal alone.
    half=re.match(r'\s+and\s+a\s+half\b',text[row['end']:],re.I)
    if half:
     end=row['end']+half.end();scale=1
     sm=re.match(r'\s+(thousand|million|billion|trillion)\b',text[end:],re.I)
     if sm:scale=SCALES[sm.group(1).lower()];end+=sm.end()
     rendered=format((Decimal(row['value'])+Decimal('0.5'))*scale,'f')
     row['value']=rendered.rstrip('0').rstrip('.') if '.' in rendered else rendered
     row['literal']=text[row['start']:end];row['end']=end;occupied.append((row['start'],end))
   rows.append(row)
 return sorted(rows,key=lambda x:x['start'])
def validate_claims(d):
 require(isinstance(d,dict) and set(d)=={'schema','claims'},'Ledger fields must be schema,claims')
 require(d.get('schema')=='timeledger.claim-ledger.v2' and isinstance(d.get('claims'),list) and d['claims'],'Expected nonempty claim-ledger.v2');ids=set()
 for c in d['claims']:
  require(isinstance(c,dict) and set(c)=={'claim_id','text','source','limitations','evidence_status','quantities'},'Claim fields: claim_id,text,source,limitations,evidence_status,quantities')
  cid=c['claim_id'];require(isinstance(cid,str) and re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]*',cid) and cid not in ids,'Invalid/duplicate claim ID');ids.add(cid)
  for k in ('text','limitations'):require(isinstance(c[k],str) and c[k].strip(),'Explicit '+k+' required: '+cid)
  require(c['evidence_status'] in ('SUPPORTED','UNVERIFIED','CONTRADICTED'),'Unknown evidence status')
  source=c['source'];require(isinstance(source,dict) and set(source)=={'refs','urls','locator'} and isinstance(source['refs'],list) and isinstance(source['urls'],list) and bool(source['refs'] or source['urls']) and isinstance(source['locator'],str) and source['locator'].strip(),'Explicit source/locator required for new claims')
  require(all(isinstance(x,str) and x.strip() for x in source['refs']+source['urls']),'Invalid source references')
  for u in source['urls']:require(re.match(r'https?://[^\s]+$',u),'Source URL must be explicit http(s)')
  qs=c['quantities'];require(isinstance(qs,list),'quantities[] REQUIRED, including explicit [] for nonquantitative claims');literals=[]
  for q in qs:
   require(isinstance(q,dict) and set(q)<={'type','value','unit','currency','date','semantic_limitation','source_literal','declared_spoken_values'} and {'type','value','unit','currency','date','semantic_limitation','source_literal'}<=set(q),'Quantity fields must be explicit')
   require(q['type'] in ('amount','year','date','count','percentage','ordinal','ratio','other'),'Invalid quantity type')
   require(all(q[k] is None or isinstance(q[k],str) and q[k].strip() for k in ('unit','currency','date')),'unit/currency/date must be string or null')
   require(isinstance(q['value'],str) and q['value'] and isinstance(q['semantic_limitation'],str) and q['semantic_limitation'].strip(),'Exact string value and semantic limitation required')
   require(isinstance(q['source_literal'],str) and q['source_literal'] in c['text'] and q['source_literal'] not in literals,'Distinct verbatim source_literal required');literals.append(q['source_literal'])
   if q['type']=='date':
    import datetime
    require(q['date']==q['value'] and re.fullmatch(r'\d{4}(?:-\d{2}(?:-\d{2})?)?',q['date']),'Date precision must be explicit ISO; never invent missing month/day')
    datetime.date.fromisoformat(q['date']+('-01-01' if len(q['date'])==4 else '-01' if len(q['date'])==7 else ''))
   else:
    require(re.fullmatch(r'[+-]?(?:0|[1-9]\d*)(?:\.\d+)?',q['value']) is not None,'Exact decimal string required, no float/exponent/comma')
   if q['type']=='amount':require(q['currency'] or q['unit'],'Amount needs explicit currency/unit; bare $ is not assumed USD')
   if q['type']=='percentage':require(q['unit']=='percent' and q['currency'] is None,'Percentage unit must be percent, no currency')
   if q['currency']:require(re.fullmatch(r'[A-Z]{3}',q['currency']) is not None,'Explicit ISO currency code required')
   if q['type']=='year':require(q['date']==q['value'] and re.fullmatch(r'\d{4}',q['date']),'Year precision mismatch')
   extracted=candidates(q['source_literal'],word_review=True)
   require(not any(v['literal']==q['source_literal'] and v['type']=='date' and v['value'] is None for v in extracted),'Date and quarter disagree: '+cid)
   exact=[v for v in extracted if v['literal']==q['source_literal'] and v['value'] is not None]
   if exact:
    require(q['value']==exact[0]['value'],'Quantity value contradicts literal: '+cid)
    if exact[0]['currency']:require(q['currency']==exact[0]['currency'],'Quantity currency contradicts literal: '+cid)
   # Owner decision 2026-11-19 (DECISIONS, option B): narration may speak a
   # quantity rounded, but only when the rounding is declared here in the
   # ledger data and mechanically verified faithful — never inferred by the
   # assessor. Dates declare a coarser precision prefix instead of a rounding.
   declared=q.get('declared_spoken_values',[])
   require(isinstance(declared,list) and len(declared)==len(set(declared)) and all(isinstance(x,str) and x.strip() for x in declared),'declared_spoken_values must be distinct nonempty strings')
   require(not declared or q['type'] not in ('year','ordinal'),'Years and ordinals are already spoken-precision values; no rounding declaration: '+cid)
   for dv in declared:
    if q['type']=='date':
     import datetime
     require(re.fullmatch(r'\d{4}(?:-\d{2})?',dv) and q['value'].startswith(dv+'-'),'Declared spoken date must be a precision prefix of the quantity date: '+cid)
     datetime.date.fromisoformat(dv+('-01-01' if len(dv)==4 else '-01'))
    else:
     require(re.fullmatch(r'[+-]?(?:0|[1-9]\d*)(?:\.\d+)?',dv) is not None,'Declared spoken value must be an exact decimal string: '+cid)
     require(faithful_rounding(q['value'],dv),'Declared spoken value is not the quantity value rounded at its own precision: '+cid)
  for token in candidates(c['text']):require(any(token['literal'] in s for s in literals),'Unmapped quantity/reference '+repr(token['literal'])+' in '+cid)
 return d

def create_ledger(root,spec):
 from front_safety import finish_stage
 c=project(root);d=validate_claims(load(spec))
 for claim in d['claims']:
  if claim['evidence_status']=='SUPPORTED':
   require(bool(claim['source']['refs']),'SUPPORTED claim requires source refs: '+claim['claim_id'])
   locator=claim['source']['locator'];marker='exact quote: '
   require(marker in locator and bool(locator.split(marker,1)[1].strip()),'SUPPORTED claim requires nonempty exact quote: '+claim['claim_id'])
 buf=io.StringIO();fields=['claim_id','run_key','claim','source_refs','source_urls','source_locator','evidence_status','limitations','quantities_json','quantities_v2_json'];writer=csv.DictWriter(buf,fields,lineterminator='\n');writer.writeheader()
 for row in d['claims']:
  qs=[{'kind':'percentage' if q['type']=='percentage' else q['type'] if q['type'] in ('amount','date','year','count') else 'other','value':q['value'],'unit':q['currency'] or q['unit'],'literal':q['source_literal']} for q in row['quantities']]
  writer.writerow({'claim_id':row['claim_id'],'run_key':c['run_key'],'claim':row['text'],'source_refs':';'.join(row['source']['refs']),'source_urls':';'.join(row['source']['urls']),'source_locator':row['source']['locator'],'evidence_status':row['evidence_status'],'limitations':row['limitations'],'quantities_json':json.dumps(qs),'quantities_v2_json':json.dumps(row['quantities'])})
 raw=encode(d);name='ledger-'+sha(raw)[:16];action=publish_dir(Path(root)/'FRONT'/name,{'claims.json':raw,'claims.csv':buf.getvalue().encode()})
 c['front_ledger']={'file':'FRONT/'+name+'/claims.json','sha256':sha(raw),'csv':'FRONT/'+name+'/claims.csv'};atomic(Path(root)/'PROJECT.json',encode(c));return finish_stage(root,'research',{'action':action,'ledger':c['front_ledger']})
def review_legacy(path,out):
 raw=Path(path).read_bytes();rows=[]
 for c in csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))):
  for q in candidates(c['claim'],word_review=True):
   following=c['claim'][q['end']:];unit=re.match(r'\s+(United States dollars|US dollars|dollars|years|months|days|percent|matches|countries)\b',following,re.I)
   if unit:q['unit']=unit.group(1)
   if unit and unit.group(1).lower() in ('united states dollars','us dollars'):q['currency']='USD'
   rows.append({'claim_id':c['claim_id'],'extracted_value':q['value'],'unit':q['unit'],'currency':q['currency'],'date':q['date'],'literal':q['literal'],'candidate_type':q['type'],'source_sentence':c['claim'],'evidence_status':c.get('evidence_status'),'source_character_range':[q['start'],q['end']],'semantic_limitation':None,'owner_approval':None,'status':'REVIEW_REQUIRED'})
 doc={'schema':'timeledger.quantity-review.v1','status':'UNAPPROVED_REVIEW_ONLY','source_sha256':sha(raw),'extraction':'bounded digit/scale patterns + cardinal word candidates; ambiguous references NOT resolved; no quantities filled','source_file':Path(path).name,'candidates':rows,'application':'NONE. Owner approval and a separate new handoff revision are required.'}
 text='# Kreuger quantities — OWNER REVIEW REQUIRED\n\nNo ledger/handoff was changed. Every row is a proposal, not an approved claim.\n\n'
 for i,q in enumerate(rows,1):text+=f"{i}. {q['claim_id']} — `{q['literal']}` → `{q['extracted_value']}`; unit={q['unit']}; currency={q['currency']}; type={q['candidate_type']}\n   Source: {q['source_sentence']}\n   Semantic limitation / classification / approve-or-reject: OWNER TO COMPLETE.\n\n"
 return {'action':publish_dir(out,{'QUANTITIES_REVIEW.json':encode(doc),'QUANTITIES_REVIEW.md':text.encode()}),'source_sha256':sha(raw),'candidate_count':len(rows),'approved':False}
