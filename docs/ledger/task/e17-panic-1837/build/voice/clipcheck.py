import json, os, subprocess, sys, tempfile
from pathlib import Path

KIT = Path('/home/hatch/workspace/studio-work/kit-wt-e17/TOOLCHAIN/SYSTEM/scripts/python')
sys.path.insert(0, str(KIT))
from audioflow import providers

WORK = Path('/home/hatch/workspace/studio-work/runtime/e17/voice')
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
    ('A-key-figure', 6, 20, 'thirty-seven million, four hundred sixty-eight thousand, eight hundred fifty-nine dollars and ninety-seven cents'),
    ('B-transfer-that', 214, 224, 'Every transfer that moved a balance out of New York, to coin with it'),
    ('C-correspondents', 346, 357, 'Their New York correspondents failed as the news arrived'),
    ('D-deposite', 404, 414, 'as usual, in payment of debts, and in deposite'),
    ('E-stopped', 414, 424, 'And stopped with it, mid-flight, was the distribution itself'),
    ('F-thinned', 544, 554, 'while its coin thinned to barely four percent of its assets'),
    ('G-dollars', 22, 31, "New York's share alone ran to more than five million dollars"),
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
