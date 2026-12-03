import hashlib, json, os, subprocess, sys, tempfile
from pathlib import Path
KIT = Path('/home/hatch/workspace/studio-work/kit-wt-e13/TOOLCHAIN/SYSTEM/scripts/python')
sys.path.insert(0, str(KIT))
from audioflow import providers

WORK = Path('/home/hatch/workspace/studio-work/runtime/e13/voice')
master = WORK / 'narration_master.wav'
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
            raise RuntimeError(f'curl rc={done.returncode}: ' + done.stderr.decode('utf-8','replace')[:200])
        return done.stdout
    finally:
        os.unlink(path)

LOCI = [
 (154.9, 'hundred-dollars: "could keep up to one hundred dollars in gold coin"'),
 (138.7, 'staircase: "the third step of the same staircase"'),
 (500.5, 'bullion-depository: "The United States Bullion Depository"'),
 (511.4, 'mints-own: "The Mint\'s own history describes"'),
]
outdir = WORK / 'clipcheck'; outdir.mkdir(exist_ok=True)
for t, label in LOCI:
    start = max(0.0, t - 3.5)
    flac = outdir / f'clip-{int(t)}.flac'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(start), '-t', '7',
                    '-i', str(master), '-ar', '16000', '-ac', '1', str(flac)], check=True)
    msha = hashlib.sha256(master.read_bytes()).hexdigest()
    dsha = hashlib.sha256(flac.read_bytes()).hexdigest()
    ws = providers.groq_words(str(flac), {'model': 'whisper-large-v3'}, 'en', gkey, curl_send,
                              master_sha256=msha, derivative_sha256=dsha)
    text = ' '.join(w['word'] for w in ws)
    print(f'--- t={t} {label}\n    HEARD: {text}', flush=True)
