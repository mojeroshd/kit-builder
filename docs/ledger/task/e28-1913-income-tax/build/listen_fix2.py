#!/usr/bin/env python3
"""Groq whisper-large-v3 word timestamps for E28 fix2 parts."""
import json, os, pathlib, subprocess, urllib.request, uuid
for line in (pathlib.Path.home()/"workspace/studio-work/.kit-builder-secrets/api-keys.env").read_text().splitlines():
    if "=" in line:
        k,v=line.split("=",1); os.environ.setdefault(k.strip(),v.strip())
V=pathlib.Path.home()/"workspace/studio-work/kit-wt-e28/runtime/e28/voice"
for part in (1,2):
    wav=V/"candidates"/f"P{part}-fix2.wav"
    mp3=wav.with_suffix(".asr.mp3")
    subprocess.run(["ffmpeg","-y","-v","error","-i",str(wav),"-ac","1","-ar","16000","-b:a","64k",str(mp3)],check=True)
    boundary=uuid.uuid4().hex; body=b""
    for name,val in [("model","whisper-large-v3"),("response_format","verbose_json"),("timestamp_granularities[]","word"),("language","en")]:
        body+=f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{val}\r\n".encode()
    body+=(f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{mp3.name}\"\r\nContent-Type: audio/mpeg\r\n\r\n").encode()+mp3.read_bytes()+f"\r\n--{boundary}--\r\n".encode()
    req=urllib.request.Request("https://api.groq.com/openai/v1/audio/transcriptions",data=body,headers={"Authorization":"Bearer "+os.environ["GROQ_API_KEY"],"Content-Type":f"multipart/form-data; boundary={boundary}","User-Agent":"kit-builder/e28"})
    data=urllib.request.urlopen(req,timeout=300).read()
    out=V/f"asr-P{part}-fix2.json"; out.write_bytes(data)
    d=json.loads(data); print(out.name,"words",len(d.get("words",[])),"dur",d.get("duration"))
    print(d.get("text","")[:400])
