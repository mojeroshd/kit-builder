import json, math, re, subprocess, sys
from pathlib import Path
import numpy as np

WORK = Path('/home/hatch/workspace/studio-work/runtime/e14/voice')
master = WORK / 'narration_master.wav'
words = json.loads((WORK / 'asr-words.json').read_text(encoding='utf-8'))
spec = json.loads((WORK / 'spec.json').read_text(encoding='utf-8'))
delivery = spec['parts'][0]['delivery']

DUR = 645.05
SR = 24000
# Decode full PCM once for pitch windows.
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(master),
                      '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                     stdout=subprocess.PIPE, check=True).stdout
audio = np.frombuffer(pcm, dtype=np.float32)
assert abs(len(audio) / SR - DUR) < 1.0, len(audio) / SR

def pitch_median(seg, sr=SR):
    # Autocorrelation F0 over voiced frames; returns median Hz or None.
    frame = int(0.04 * sr); hop = int(0.02 * sr)
    f0s = []
    for i in range(0, len(seg) - frame, hop):
        f = seg[i:i + frame]
        if np.sqrt(np.mean(f * f)) < 0.01: continue
        f = f - f.mean()
        ac = np.correlate(f, f, 'full')[len(f) - 1:]
        if ac[0] <= 0: continue
        lo, hi = int(sr / 300), int(sr / 60)
        seg_ac = ac[lo:hi]
        if len(seg_ac) == 0: continue
        k = int(np.argmax(seg_ac)) + lo
        if ac[k] / ac[0] > 0.3:
            f0s.append(sr / k)
    return float(np.median(f0s)) if f0s else None

WIN = 30.0
rows = []
nwin = math.ceil(DUR / WIN)
for w in range(nwin):
    t0, t1 = w * WIN, min(DUR, (w + 1) * WIN)
    ws = [x for x in words if t0 <= x['start'] < t1]
    seg = audio[int(t0 * SR):int(t1 * SR)]
    rms = float(np.sqrt(np.mean(seg * seg))) if len(seg) else 0.0
    rows.append({'window': w, 't0': t0, 't1': t1, 'words': len(ws),
                 'wpm': round(len(ws) / (t1 - t0) * 60, 1),
                 'rms_db': round(20 * math.log10(rms), 2) if rms > 0 else None,
                 'pitch_hz': (round(pitch_median(seg), 1)
                              if pitch_median(seg) else None)})
    r = rows[-1]
    print(f"win {w:2d} {t0:6.1f}-{t1:6.1f}s words {r['words']:3d} "
          f"wpm {r['wpm']:6.1f} rms {r['rms_db']} dB pitch {r['pitch_hz']}")

# Long silences: ASR word gaps.
gaps = []
for a, b in zip(words, words[1:]):
    g = b['start'] - a['end']
    if g > 2.0:
        gaps.append({'after': a['word'], 'before': b['word'],
                     't': round(a['end'], 2), 'gap_s': round(g, 2)})
print('ASR gaps > 2.0 s:', len(gaps))
for g in gaps: print('  GAP', g)

sd = subprocess.run(['ffmpeg', '-i', str(master), '-af',
                     'silencedetect=noise=-45dB:d=1.2', '-f', 'null', '-'],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE).stderr.decode()
sil = re.findall(r'silence_start: ([\d.]+).*?silence_end: ([\d.]+) \| silence_duration: ([\d.]+)', sd, re.S)
print('ffmpeg silences > 1.2 s @ -45 dB:', len(sil))
for s in sil: print('  SIL', s)

eb = subprocess.run(['ffmpeg', '-i', str(master), '-af', 'ebur128=framelog=verbose', '-f', 'null', '-'],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE).stderr.decode()
m = re.findall(r'Integrated loudness:\s*\n\s*I:\s*(-?[\d.]+) LUFS', eb)
tp = re.findall(r'True peak:\s*\n\s*Peak:\s*(-?[\d.]+) dBFS', eb)
print('integrated loudness:', m, 'true peak:', tp)

# Truncation / end coverage.
last_locked = delivery.split()[-2:]
last_heard = [w['word'] for w in words[-3:]]
print('last locked words:', last_locked, '| last heard words:', last_heard)
print('last heard word end:', words[-1]['end'], 'of', DUR)

out = {'windows': rows, 'asr_gaps_over_2s': gaps,
       'ffmpeg_silences': [{'start': float(a), 'end': float(b), 'dur': float(c)} for a, b, c in sil],
       'integrated_lufs': float(m[0]) if m else None,
       'true_peak_dbfs': float(tp[0]) if tp else None,
       'last_locked_words': last_locked, 'last_heard_words': last_heard,
       'last_heard_end_s': words[-1]['end']}
(WORK / 'drift-integrity.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
print('drift-integrity.json written')
