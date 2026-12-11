import base64,json,os,subprocess,sys
from pathlib import Path
WORK=Path('/home/hatch/workspace/studio-work/runtime/e19/voice')
master=WORK/'candidates/P1-main.wav'
CLIPS=[('except',124,137),('loss',190,203),('upperbound',275,289),('names',69,83),('volcker',626,636.2)]
out=[]
for label,a,b in CLIPS:
    clip=WORK/f'clip-main-{label}.flac'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-to',str(b),'-i',str(master),'-c:a','flac',str(clip)],check=True)
    body={'contents':[{'parts':[{'text':"Transcribe the spoken narration in this audio verbatim, word for word, including numbers as spoken. Output only the transcript."},{'inlineData':{'mimeType':'audio/flac','data':base64.b64encode(clip.read_bytes()).decode()}}]}]}
    p=WORK/'gclip-body.json'; p.write_text(json.dumps(body))
    done=subprocess.run(['curl','-sS','-X','POST','https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent','-H','Content-Type: application/json','-H','x-goog-api-key: '+os.environ['GEMINI_API_KEY'].strip(),'--data-binary','@'+str(p)],stdout=subprocess.PIPE,timeout=300)
    payload=json.loads(done.stdout)
    text=''.join(x.get('text','') for x in payload['candidates'][0]['content']['parts'])
    print(label,'GEMINI:',text); out.append({'clip':label,'heard':text})
(WORK/'gemini-clipcheck-main.json').write_text(json.dumps(out,indent=1))
