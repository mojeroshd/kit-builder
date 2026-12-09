import json, os, subprocess, sys, tempfile
from pathlib import Path

KIT = Path('/var/lib/hatch/kit-wt-e16/TOOLCHAIN/SYSTEM/scripts/python')
sys.path.insert(0, str(KIT))
from audioflow import providers

WORK = Path('/home/hatch/workspace/studio-work/runtime/e16/voice')
TAKE = sys.argv[1]
master = WORK / 'candidates' / f'P1-{TAKE}.wav'
gkey = os.environ['GROQ_API_KEY'].strip()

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

# (label, start, end, locked excerpt)
CLIPS = [
    ('A-gould-buy', 84, 94, 'Jay Gould and James Fisk set out to buy it all'),
    ('B-vault-dollars', 143, 152, "about one hundred million dollars in gold, sold regularly by Secretary George Boutwell"),
    ('C-gould-swore', 247, 257, 'Gould later swore that Grant answered there was a fictitiousness'),
    ('D-corbin-dollars', 264, 276, "fifteen thousand dollars to that account for every point the price rose"),
    ('E-that-letter', 330, 340, 'That letter is where the corner began to die'),
    ('F-gold-room', 375, 384, "Thursday, September 23, was the Gold Room's heaviest day yet"),
    ('G-usual-seventy', 384, 393, 'against a usual seventy. Gold closed at one forty-four and a half'),
    ('H-key-figure', 407, 417, 'the Treasury would sell four million dollars of gold'),
    ('I-gould-fisk-held', 449, 459, 'Gould and Fisk between them held fifty to sixty million dollars of gold'),
    ('J-stake', 302, 313, "Gould's stake climbed from ten million dollars toward eighteen million"),
    ('K-profit-dollars', 505, 515, 'his profit is commonly estimated at eleven to twelve million dollars'),
    ('L-corner', 583, 592, 'The question outlived the corner and the committee'),
]
out = []
for label, a, b, locked in CLIPS:
    clip = WORK / f'clip-{TAKE}-{label}.flac'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(a), '-to', str(b),
                    '-i', str(master), '-ac', '1', '-ar', '16000', str(clip)], check=True)
    import hashlib
    clip_sha = hashlib.sha256(clip.read_bytes()).hexdigest()
    master_sha = hashlib.sha256(master.read_bytes()).hexdigest()
    ws = providers.groq_words(str(clip), {'model': 'whisper-large-v3'}, 'en', gkey, curl_send,
                              master_sha256=master_sha, derivative_sha256=clip_sha)
    heard = ' '.join(w['word'] for w in ws)
    print(f'--- {label} [{a}-{b}s]')
    print('LOCKED:', locked)
    print('HEARD :', heard)
    out.append({'clip': label, 'window': [a, b], 'locked': locked, 'heard': heard})
(WORK / f'clipcheck-{TAKE}.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
