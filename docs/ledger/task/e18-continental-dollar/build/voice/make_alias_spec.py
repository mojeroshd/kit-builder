import json, hashlib
from pathlib import Path
work=Path('/home/hatch/workspace/studio-work/runtime/e18/voice')
spec=json.loads((work/'spec.json').read_text())
d=spec['parts'][0]['delivery']
fixes=[]
def rep(old,new,label):
    global d
    assert old in d,(label,old)
    d=d.replace(old,new); fixes.append(label)
d=d.replace('"',''); fixes.append('quotation marks removed in synthesis input only')
rep('the 200,000,000 of Dollars now in circulation\ninto a real debt of 5,000,000 by establishing the\nexchange at 40 for 1.','the two hundred million of Dollars now in circulation into a real debt of five million by establishing the exchange at forty for one.','Madison figures spelled as words')
rep('and emit bills','and ee-mit bills','emit bills respelled')
rep('emit Bills of Credit','ee-mit Bills of Credit','emit Bills respelled')
rep('deemed, published, and treated','deemed, pub-lished, and treated','published respelled')
rep('Price\nof the Paper per Ream','Price of the Paper per Reem','ream respelled')
rep('January 1780','January seventeen eighty','January 1780 spelled')
rep('in the 1780 vote','in the seventeen eighty vote','1780 vote spelled')
rep('not worth\na continental','not worth ay continental','continental phrase joined, a stressed')
rep('and a smaller new currency','and ay smaller new currency','a smaller stressed')
rep('obligations in cheapened paper','obligations in, cheapened paper','in cheapened separated')
rep('face value in paper worth','face value in, paper worth','in paper separated')
rep('trap these tender laws','trap these ten-der laws','tender laws respelled')
rep('colonies in confederation','colonies inn confederation','in confederation stressed')
rep('paid by everyone in the\ndrop','paid by everyone inn the drop','in the drop stressed')
rep('face value in, paper worth','face value inn, paper worth','in paper stressed')
d=d.replace('1790','seventeen ninety'); fixes.append('1790 spelled in synthesis input')
spec['parts'][0]['delivery']=d; spec['parts'][0]['text']=d
spec['parts'][0]['words']=len(d.split()); spec['parts'][0]['chars']=len(d)
spec['lint']['fixes_applied_to_tts_input']=fixes
(work/'spec.json').write_text(json.dumps(spec,indent=2),encoding='utf-8')
(work/'delivery.txt').write_text(d,encoding='utf-8')
print('alias spec sha256',hashlib.sha256((work/'spec.json').read_bytes()).hexdigest(),'chars',len(d),'words',len(d.split()))
print(fixes)
