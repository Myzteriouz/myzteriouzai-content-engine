"""Offline, deterministic speech fallback for an approved episode script.
Requires FFmpeg with libflite, NumPy. No music, network, or publishing.
"""
import argparse, json, subprocess, tempfile, wave
from pathlib import Path
import numpy as np

def render(episode, output, voice="slt"):
    sr=48000; duration=episode["duration"]
    mix=np.zeros(round(sr*duration),dtype=np.float32)
    with tempfile.TemporaryDirectory() as folder:
        t=Path(folder)
        for i,b in enumerate(episode["beats"]):
            p=t/f"line{i}.txt";p.write_text(b["caption"].replace("AI","A.I."),encoding="utf-8")
            raw=p.with_suffix(".wav");fit=t/f"fit{i}.wav"
            subprocess.run(["ffmpeg","-v","error","-y","-f","lavfi","-i",f"flite=textfile={p}:voice={voice}","-af","highpass=f=90,lowpass=f=8000","-ar",str(sr),"-ac","1",str(raw)],check=True)
            with wave.open(str(raw)) as w:dur=w.getnframes()/w.getframerate()
            slot=b["end"]-b["start"]-.25
            if slot<=0:raise ValueError("Narration slot too short")
            speed=max(.9,min(1.9,dur/slot))
            subprocess.run(["ffmpeg","-v","error","-y","-i",str(raw),"-af",f"atempo={speed},acompressor=threshold=0.12:ratio=2.5:attack=12:release=90","-ar",str(sr),"-ac","1",str(fit)],check=True)
            with wave.open(str(fit)) as w:a=np.frombuffer(w.readframes(w.getnframes()),dtype="<i2").astype(np.float32)/32768
            start=round((b["start"]+.08)*sr);end=start+len(a)
            if end>round(b["end"]*sr):raise ValueError(f"Speech overflow at beat {i}; shorten the caption")
            mix[start:end]+=a
    peak=float(np.max(np.abs(mix)))
    if peak<.001:raise ValueError("Voice synthesis produced silence")
    mix*=.85/peak
    with wave.open(str(output),"wb") as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((mix*32767).astype("<i2").tobytes())
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("episode");p.add_argument("output");p.add_argument("--voice",choices=["slt","rms","awb","kal","kal16"],default="slt");a=p.parse_args()
    render(json.loads(Path(a.episode).read_text()),Path(a.output),a.voice)
