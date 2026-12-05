import base64, hashlib, json, os, subprocess, sys, tempfile
from pathlib import Path

KIT = Path('/home/hatch/workspace/studio-work/kit-wt-e15/TOOLCHAIN/SYSTEM/scripts/python')
sys.path.insert(0, str(KIT))
from audioflow import providers

WORK = Path('/home/hatch/workspace/studio-work/runtime/e15/voice')
TAKE = 'r2'
master = WORK / 'candidates' / f'P1-{TAKE}.wav'
gkey = os.environ['GROQ_API_KEY'].strip()
gemkey = os.environ['GEMINI_API_KEY'].strip()

def curl_send(url, headers, body):
    fd, path = tempfile.mkstemp(prefix='clip-body-')
    try:
        with os.fdopen(fd, 'wb') as f: f.write(body)
        args = ['curl', '-sS', '--fail-with-body', '-X', 'POST', '--data-binary', '@' + path]
        for k, v in headers.items(): args += ['-H', f'{k}: {v}']
        args.append(url)
        done = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
        if done.returncode != 0:
            raise RuntimeError(f'curl transport rc={done.returncode}: ' + done.stderr.decode('utf-8', 'replace')[:300])
        return done.stdout
    finally:
        os.unlink(path)

PROMPT = ("Transcribe the spoken narration in this audio verbatim, word for word, including numbers as spoken. "
          "Output only the transcript of the narration voice: no timestamps, no speaker labels, no commentary, "
          "no music or sound-effect descriptions.")

def gemini_transcribe(clip):
    body = {'contents': [{'parts': [
        {'text': PROMPT},
        {'inlineData': {'mimeType': 'audio/flac',
                        'data': base64.b64encode(clip.read_bytes()).decode('ascii')}}]}]}
    path = str(WORK / 'gclip-body.json')
    Path(path).write_text(json.dumps(body), encoding='utf-8')
    done = subprocess.run(['curl', '-sS', '-X', 'POST',
                           'https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent',
                           '-H', 'Content-Type: application/json',
                           '-H', f'x-goog-api-key: {gemkey}',
                           '--data-binary', '@' + path],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
    if done.returncode != 0:
        raise RuntimeError('curl rc=' + str(done.returncode) + ': ' + done.stderr.decode('utf-8', 'replace')[:300])
    payload = json.loads(done.stdout.decode('utf-8'))
    return ''.join(p.get('text', '') for p in payload['candidates'][0]['content']['parts'])

CLIPS = [
    ('A-alone', 129, 138, 'to sign, and to sign alone'),
    ('B-treasurer', 242, 251, 'The Treasury read the lists and issued licenses'),
    ('C-keyfig', 445, 456, "the Treasury's own count stood at twelve thousand, seven hundred and thirty-seven banks open again"),
    ('D-that', 494, 502, 'That one sentence merges two different counts'),
    ('E-forty', 331, 339, 'gold reserve fell below the forty percent the law required'),
    ('F-scrip', 206, 218, "ten million dollars' worth of emergency scrip ... Secretary Woodin"),
    ('G-7p5', 307, 316, 'some seven and a half million dollars — behind the other creditors'),
    ('H-1p8', 320, 329, 'the public pulled one point eight billion dollars in gold and currency'),
    ('I-1p2', 458, 467, 'By March 31, one point two billion dollars of deposits had returned'),
    ('J-echo630', 566, 576, 'six hundred and thirty million dollars of it, across the same counters'),
]
out = []
msha = hashlib.sha256(master.read_bytes()).hexdigest()
for label, a, b, locked in CLIPS:
    clip = WORK / f'clip-{TAKE}-{label}.flac'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(a), '-to', str(b),
                    '-i', str(master), '-ac', '1', '-ar', '16000', str(clip)], check=True)
    ws = providers.groq_words(str(clip), {'model': 'whisper-large-v3'}, 'en', gkey, curl_send,
                              master_sha256=msha,
                              derivative_sha256=hashlib.sha256(clip.read_bytes()).hexdigest())
    groq = ' '.join(w['word'] for w in ws)
    gem = gemini_transcribe(clip)
    print(f'--- {label} [{a}-{b}s]\nLOCKED: {locked}\nGROQ  : {groq}\nGEMINI: {gem}')
    out.append({'clip': label, 'window': [a, b], 'locked': locked, 'groq_clip': groq, 'gemini_clip': gem})
(WORK / f'dual-clipcheck-{TAKE}.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
