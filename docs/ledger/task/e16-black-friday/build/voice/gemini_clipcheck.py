import base64, json, os, subprocess, sys
from pathlib import Path

WORK = Path('/home/hatch/workspace/studio-work/runtime/e16/voice')
TAKE = sys.argv[1]
KEY = os.environ['GEMINI_API_KEY'].strip()
MODEL = 'gemini-3.5-flash-lite'
PROMPT = ("Transcribe the spoken narration in this audio verbatim, word for word, including numbers as spoken. "
          "Output only the transcript of the narration voice: no timestamps, no speaker labels, no commentary, "
          "no music or sound-effect descriptions.")

CLIPS = ['A-gould-buy', 'B-vault-dollars', 'C-gould-swore', 'D-corbin-dollars', 'E-that-letter', 'F-gold-room', 'G-usual-seventy', 'H-key-figure', 'I-gould-fisk-held', 'J-stake', 'K-profit-dollars', 'L-corner']
out = []
for label in CLIPS:
    clip = WORK / f'clip-{TAKE}-{label}.flac'
    body = {'contents': [{'parts': [
        {'text': PROMPT},
        {'inlineData': {'mimeType': 'audio/flac',
                        'data': base64.b64encode(clip.read_bytes()).decode('ascii')}}]}]}
    fd, path = tempfile.mkstemp(prefix='gclip-') if False else (None, str(WORK / 'gclip-body.json'))
    Path(path).write_text(json.dumps(body), encoding='utf-8')
    done = subprocess.run(['curl', '-sS', '-X', 'POST',
                           f'https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent',
                           '-H', 'Content-Type: application/json',
                           '-H', f'x-goog-api-key: {KEY}',
                           '--data-binary', '@' + path],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
    if done.returncode != 0:
        raise RuntimeError('curl rc=' + str(done.returncode) + ': ' + done.stderr.decode('utf-8', 'replace')[:300])
    payload = json.loads(done.stdout.decode('utf-8'))
    try:
        text = ''.join(p.get('text', '') for p in payload['candidates'][0]['content']['parts'])
    except Exception:
        print(label, 'RAW:', json.dumps(payload)[:500]); raise
    print(f'--- GEMINI {label}\nHEARD: {text}')
    out.append({'clip': label, 'engine': MODEL, 'heard': text})
(WORK / f'gemini-clipcheck-{TAKE}.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
