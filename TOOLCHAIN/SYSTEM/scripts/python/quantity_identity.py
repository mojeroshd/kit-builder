"""Finite, deterministic English quantity identity; never changes narration or timing.
Public API for kit intake/coverage and owner-web-app conformance fixtures.
Unsupported monetary prefixes fail closed. Semantic currency conversions are forbidden.
"""
from decimal import Decimal
import re
VERSION='quantity-identity-en@1'
DIGIT=re.compile(r'(?<![\w.])(?:[≈~<>]\s*)?(?:[+\-−][$€£¥]?|[$€£¥][+\-−]?|)\d[\d,]*(?:\.\d+)?(?:st|nd|rd|th)?\s*(?:(?:trillion|billion|million|thousand|percent|cents?|[MB])\b|[%¢])?',re.I)
ONES='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS={'twenty':20,'thirty':30,'forty':40,'fifty':50,'sixty':60,'seventy':70,'eighty':80,'ninety':90}
SMALL={**dict(zip(ONES,range(20))),**TENS,'oh':0}
ORD={'first':1,'second':2,'third':3,'fourth':4,'fifth':5,'sixth':6,'seventh':7,'eighth':8,'ninth':9,'tenth':10,'eleventh':11,'twelfth':12,'thirteenth':13,'fourteenth':14,'fifteenth':15,'sixteenth':16,'seventeenth':17,'eighteenth':18,'nineteenth':19,'twentieth':20,'thirtieth':30,'fortieth':40,'fiftieth':50,'sixtieth':60,'seventieth':70,'eightieth':80,'ninetieth':90}
SCALE={'thousand':1000,'million':10**6,'billion':10**9,'trillion':10**12}
WORD=re.compile(r'[A-Za-z]+|\d[\d,]*(?:\.\d+)?')
CURRENCY=re.compile(r'^\s*(?:(?:(?:U\.?S\.?|United States)\s*)?dollars?|USD|euros?|EUR|pounds?|GBP|yen|JPY)\b',re.I)
def kind_after(text,end,default='number'):
 tail=text[end:];m=CURRENCY.match(tail)
 if m:
  unit=m[0].lower();symbol='€' if 'eur' in unit else '£' if 'pound' in unit or 'gbp' in unit else '¥' if 'yen' in unit or 'jpy' in unit else '$'
  return default+':'+symbol,end+m.end()
 m=re.match(r'^\s*(percent|cents?)\b',tail,re.I)
 if m:return ('percent' if m[1].lower()=='percent' else 'cents'),end+m.end()
 return default,end

def word_value(words):
 """Strict cardinal/ordinal or two-part year; adjacent bare cardinals are not added."""
 values=[SMALL.get(w,ORD.get(w)) for w in words]
 if all(x is not None for x in values) and len(values)>=2 and words[0] in ('eleven','twelve','thirteen','fourteen','fifteen','sixteen','seventeen','eighteen','nineteen','twenty'):
  rest=word_value(words[2:]) if len(words)>=3 and words[1]=='oh' else word_value(words[1:])
  if rest is not None and not any(w in ORD for w in words) and (10<=rest<100 or len(words)>=3 and words[1]=='oh' and rest<10):return values[0]*100+rest
 total=0;group=0;last=None
 for w in words:
  if w=='and':continue
  if w in SMALL or w in ORD:
   n=SMALL.get(w,ORD.get(w))
   if last is not None and last!='hundred' and not (isinstance(last,int) and last>=20 and last%10==0 and 0<=n<10):return None
   group+=n;last=n
  elif w=='hundred':
   if not isinstance(last,int) or not 1<=group<=9:return None
   group*=100;last='hundred'
  elif w in SCALE:
   if not group:return None
   total+=group*SCALE[w];group=0;last=None
  else:return None
 return total+group

def occurrences(text):
 text=str(text);result=[];taken=[]
 for prefix in re.finditer(r'[+\-−$€£¥][+\-−$€£¥\s]*(?=\d)',text):
  if not re.fullmatch(r'(?:[+\-−][$€£¥]?|[$€£¥][+\-−]?)',prefix[0]):raise ValueError('Ambiguous or unsupported signed quantity prefix')
 for m in DIGIT.finditer(text):
  token=m[0].strip();n=re.search(r'\d[\d,]*(?:\.\d+)?',token);pre=token[:n.start()];value=Decimal(n[0].replace(',',''))
  if '-' in pre or '−' in pre:value=-value
  unit=re.sub(r'^(st|nd|rd|th)','',token[n.end():],flags=re.I).strip().lower()
  value*=Decimal(SCALE.get(unit,10**9 if unit=='b' else 10**6 if unit=='m' else 1))
  kind='percent' if unit in ('%','percent') else 'cents' if unit in ('¢','cent','cents') else 'number'
  currency=next((x for x in '$€£¥' if x in pre),None)
  # Match units immediately after the actual token, not whitespace swallowed by regex.
  end=m.start()+len(m[0].rstrip());post_kind,end=kind_after(text,end,kind)
  if currency:
   if ':' in post_kind and post_kind.split(':')[1]!=currency:raise ValueError('Contradictory currency identity')
   kind=kind+':'+currency
  else:kind=post_kind
  result.append({'value':str(value.normalize()),'kind':kind,'start':m.start(),'end':end,'text':text[m.start():end]});taken.append((m.start(),end))
 tokens=list(WORD.finditer(text));i=0;allowed=set(SMALL)|set(ORD)|set(SCALE)|{'hundred','and'}
 while i<len(tokens):
  tok=tokens[i];w=tok[0].lower()
  if w not in allowed or w=='and' or any(a<=tok.start()<b for a,b in taken):i+=1;continue
  j=i+1
  while j<len(tokens) and tokens[j][0].lower() in allowed and re.fullmatch(r'[\s\-–]+',text[tokens[j-1].end():tokens[j].start()]):j+=1
  endj=j
  while endj>i:
   words=[x[0].lower() for x in tokens[i:endj]]
   if words[-1]=='and':endj-=1;continue
   value=word_value(words)
   if value is not None:break
   endj-=1
  if endj==i:i+=1;continue
  end=tokens[endj-1].end();kind,end=kind_after(text,end)
  result.append({'value':str(Decimal(value).normalize()),'kind':kind,'start':tok.start(),'end':end,'text':text[tok.start():end]});i=endj
 return sorted(result,key=lambda x:x['start'])
def numbers(text):return [(x['value'],x['kind']) for x in occurrences(text)]
