#!/usr/bin/env python3
"""Groq whisper-large-v3 word timestamps for E30 pair candidates
P1A/P2A/P1B/P2B -> runtime/e30/voice/asr-P{1,2}{A,B}.json.
Prints prompt-leak check (style text must be absent) + head/tail."""
import json, os, pathlib, subprocess, urllib.request, uuid
for line in (pathlib.Path.home()/"workspace/studio-work/.kit-builder-secrets/api-keys.env").read_text().splitlines():
    if "=" in line:
        k,v=line.split("=",1); os.environ.setdefault(k.strip(),v.strip())
V=pathlib.Path.home()/"workspace/studio-work/kit-wt-e30/runtime/e30/voice"
for name in ("P1A","P2A","P1B","P2B"):
    wav=V/"candidates"/f"{name}.wav"
    out=V/f"asr-{name}.json"
    if out.exists():
        d=json.loads(out.read_text()); print(name,"exists words",len(d.get("words",[]))); continue
    mp3=V/"candidates"/f"{name}.asr.mp3"
    subprocess.run(["ffmpeg","-y","-v","error","-i",str(wav),"-ac","1","-ar","16000","-b:a","64k",str(mp3)],check=True)
    boundary=uuid.uuid4().hex; body=b""
    for k,val in [("model","whisper-large-v3"),("response_format","verbose_json"),("timestamp_granularities[]","word"),("language","en")]:
        body+=f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{val}\r\n".encode()
    body+=(f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{mp3.name}\"\r\nContent-Type: audio/mpeg\r\n\r\n").encode()+mp3.read_bytes()+f"\r\n--{boundary}--\r\n".encode()
    bf=V/f".asr-body-{name}.bin"; bf.write_bytes(body)
    data=subprocess.check_output(["curl","-sS","--retry","3","-X","POST","https://api.groq.com/openai/v1/audio/transcriptions","-H","Authorization: Bearer "+os.environ["GROQ_API_KEY"],"-H",f"Content-Type: multipart/form-data; boundary={boundary}","--data-binary",f"@{bf}"],timeout=300)
    bf.unlink()
    out.write_bytes(data)
    d=json.loads(data); txt=d.get("text","")
    leak=[w for w in ("investigative","conversational") if w in txt.lower()]
    print(name,"words",len(d.get("words",[])),"dur",d.get("duration"),"PROMPT-LEAK",leak or "none",flush=True)
    print(txt[:400]); print("...TAIL...",txt[-300:])
