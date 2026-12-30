#!/usr/bin/env python3
"""Groq whisper-large-v3 word timestamps for E36 parts."""
import json, os, pathlib, subprocess, sys, urllib.request, uuid
for line in (pathlib.Path.home()/"workspace/studio-work/.kit-builder-secrets/api-keys.env").read_text().splitlines():
    if "=" in line:
        k,v=line.split("=",1); os.environ.setdefault(k.strip(),v.strip())
V=pathlib.Path.home()/"workspace/studio-work/kit-wt-e36/runtime/e36/voice"
for part in ([int(sys.argv[1])] if len(sys.argv)>1 else (1,2)):
    wav=V/"candidates"/f"P{part}.wav"
    mp3=wav.with_suffix(".asr.mp3")
    subprocess.run(["ffmpeg","-y","-v","error","-i",str(wav),"-ac","1","-ar","16000","-b:a","64k",str(mp3)],check=True)
    boundary=uuid.uuid4().hex; body=b""
    for name,val in [("model","whisper-large-v3"),("response_format","verbose_json"),("timestamp_granularities[]","word"),("language","en")]:
        body+=f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{val}\r\n".encode()
    body+=(f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{mp3.name}\"\r\nContent-Type: audio/mpeg\r\n\r\n").encode()+mp3.read_bytes()+f"\r\n--{boundary}--\r\n".encode()
    bf=V/f".asr-body-{part}.bin"; bf.write_bytes(body)
    data=subprocess.check_output(["curl","-sS","--retry","3","-X","POST","https://api.groq.com/openai/v1/audio/transcriptions","-H","Authorization: Bearer "+os.environ["GROQ_API_KEY"],"-H",f"Content-Type: multipart/form-data; boundary={boundary}","--data-binary",f"@{bf}"],timeout=300)
    bf.unlink()
    out=V/f"asr-P{part}.json"; out.write_bytes(data)
    d=json.loads(data); print(out.name,"words",len(d.get("words",[])),"dur",d.get("duration"))
    print(d.get("text","")[:500])
    print("...TAIL...",d.get("text","")[-300:])
