"""Deterministic, master-bound lossless ASR derivatives; no network or master edits."""
from __future__ import annotations
import re, subprocess, wave
from pathlib import Path
from .core import Blocked, file_sha

RATE = 16000
LIMIT = 25_000_000


def _ffmpeg(args):
    try:
        result = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', *args],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    except OSError:
        raise Blocked('ffmpeg is required to prepare ASR derivatives') from None
    if result.returncode:
        raise Blocked('ASR derivative preparation failed; no provider request sent')
    return result.stderr.decode('utf-8', errors='replace')


def _encode(wav, output, first, last):
    _ffmpeg(['-v', 'error', '-i', str(wav), '-af',
             f'atrim=start_sample={first}:end_sample={last},asetpts=PTS-STARTPTS',
             '-map_metadata', '-1', '-c:a', 'flac', '-y', str(output)])


def prepare(master, directory, limit=LIMIT):
    """Build a 16 kHz mono FLAC and, only if necessary, split at detected silences.

    All outputs go into a new caller-owned scratch directory. Chunk boundaries are
    exact sample offsets into the derivative; no master is rewritten or sent.
    """
    master=Path(master); directory=Path(directory)
    if not master.is_file() or master.is_symlink():
        raise Blocked('ASR master must be a regular file')
    if type(limit) is not int or limit < 1024 or limit > LIMIT:
        raise Blocked('Invalid ASR file limit')
    directory.mkdir(parents=True, exist_ok=False)
    before=file_sha(master)
    pcm=directory/'derivative.wav'; full=directory/'derivative.flac'
    _ffmpeg(['-v', 'error', '-i', str(master), '-map', '0:a:0', '-vn', '-ac', '1', '-ar', str(RATE),
             '-c:a', 'pcm_s16le', '-map_metadata', '-1', '-y', str(pcm)])
    try:
        with wave.open(str(pcm), 'rb') as w:
            if (w.getframerate(),w.getnchannels(),w.getsampwidth()) != (RATE,1,2):
                raise Blocked('Unexpected ASR derivative format')
            samples=w.getnframes()
    except (wave.Error, EOFError, OSError):
        raise Blocked('Invalid ASR derivative PCM') from None
    if samples <= 0: raise Blocked('ASR derivative is empty')
    _encode(pcm,full,0,samples)
    full_hash=file_sha(full)
    spans=[]
    if full.stat().st_size < limit:
        spans=[(0,samples,full)]
    else:
        log=_ffmpeg(['-v','info','-i',str(pcm),'-af','silencedetect=noise=-40dB:d=0.25','-f','null','-'])
        starts=[float(x) for x in re.findall(r'silence_start:\s*([0-9.]+)',log)]
        ends=[float(x) for x in re.findall(r'silence_end:\s*([0-9.]+)',log)]
        if len(ends)<len(starts):ends.append(samples/RATE)
        if len(starts)!=len(ends):raise Blocked('Could not safely locate ASR split silences')
        points=sorted({round((a+b)*RATE/2) for a,b in zip(starts,ends) if b>a})
        points=[p for p in points if 0<p<samples]
        first=0
        while first<samples:
            candidates=[p for p in points if p>first]+[samples]
            # Find the latest silence that produces a legal chunk, without
            # assuming a compressed bitrate. Every trial is local only.
            lo=0;hi=len(candidates)-1;best=None
            while lo<=hi:
                mid=(lo+hi)//2; end=candidates[mid]; trial=directory/'trial.flac'
                _encode(pcm,trial,first,end)
                if trial.stat().st_size<limit:best=end;lo=mid+1
                else:hi=mid-1
            if best is None:
                raise Blocked('No silence permits an ASR chunk under the 25 MB limit; no provider request sent')
            chunk=directory/f'chunk-{len(spans)+1:04d}.flac'
            _encode(pcm,chunk,first,best)
            if chunk.stat().st_size>=limit:raise Blocked('ASR chunk exceeds file limit')
            spans.append((first,best,chunk));first=best
    if file_sha(master)!=before:raise Blocked('Master changed during ASR derivative preparation')
    if any(file_sha(p)==before for _,_,p in spans):raise Blocked('ASR derivative is byte-identical to the master; no master upload is permitted')
    return {'master_sha256':before,'derivative_sha256':full_hash,'sample_rate':RATE,'channels':1,
            'codec':'flac','samples':samples,'chunks':[{'path':str(p),'sha256':file_sha(p),
            'start_sample':a,'end_sample':b,'offset_seconds':a/RATE,'bytes':p.stat().st_size} for a,b,p in spans]}
