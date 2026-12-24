import re,json,hashlib,pathlib
ROOT=pathlib.Path.home()/"workspace/studio-work/kit-wt-e27"; P=ROOT/"docs/ledger/task/e27-1929-crash"
narr=(P/"narration.md").read_text()
work=ROOT/"runtime/e27/voice"; (work/"candidates").mkdir(parents=True,exist_ok=True)
parts=[]; sections=[]; part=None; sec=None; buf=[]
def flush_sec():
    global buf
    if sec and part:
        body="\n\n".join(x.strip() for x in buf if x.strip())
        sections.append({"section":sec,"words":len(body.split()),"chars":len(body),"sentences":len(re.findall(r'[.!?](?:\s|$)',body))})
        part["texts"].append(body)
    buf=[]
for line in narr.splitlines():
    if line.startswith("## Part "):
        flush_sec(); sec=None; part={"part":int(line.split()[-1]),"texts":[]}; parts.append(part); continue
    if line.startswith("### "): flush_sec(); sec=line[4:].strip(); continue
    if line.startswith("[SEAM"): continue
    if sec: buf.append(line)
flush_sec()
SUBS=[("In 1929, one banker","In nineteen twenty-nine, one banker"),("Ferdinand Pecora","FER-di-nand peh-KOR-ah"),("Glass-Steagall","Glass STEE-gall"),("Anaconda","an-uh-KON-duh"),("encouraging investors to purchase","encouraging in-VEST-ers to purchase"),("disclosure for new issues","disclosure for new ISH-ooz"),("bid for large blocks of shares","bid for large blocks of shares")]
out=[]
for p in parts:
    text="\n\n".join(p["texts"]); delivery=text
    for a,b in SUBS: delivery=delivery.replace(a,b)
    out.append({"part":p["part"],"style":"Investigative, conversational","delivery":delivery,"text":text,"words":len(delivery.split()),"chars":len(delivery),"sentences":len(re.findall(r'[.!?](?:\s|$)',text))})
spec={"episode":27,"model":"gemini-3.8-flash-tts","voice":"Charon","provider":"gemini_interactions_tts","mode":"two-part-owner-verdict-2026-12-12","flat_style":"Investigative, conversational","locked_sha256":hashlib.sha256((P/"narration.md").read_bytes()).hexdigest(),"split":"The borrowed-money machine -> Black October (seam chapter card BLACK OCTOBER)","max_characters_per_request":16000,"sections":sections,"parts":out,"delivery_substitutions":SUBS}
(work/"spec.json").write_text(json.dumps(spec,indent=1))
print([(p["part"],p["words"],p["chars"],p["sentences"]) for p in out]); print(sections)
