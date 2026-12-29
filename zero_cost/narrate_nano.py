"""Local reference-conditioned Chatterbox Nano. No generic voice fallback.
Use a separate Python 3.11 environment and the archived pinned source revision.
"""
import argparse, hashlib, json, pathlib, subprocess, tempfile, wave
PIN="cc812d31d4a9b05452a1b906b086f5417a4cbd4a"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument("--episode",required=True,type=pathlib.Path);p.add_argument("--reference",required=True,type=pathlib.Path);p.add_argument("--out",required=True,type=pathlib.Path);p.add_argument("--source",required=True,type=pathlib.Path);p.add_argument("--reference-start",type=float,default=0)
    a=p.parse_args()
    if not a.reference.is_file() or a.out.exists() or a.out.suffix!=".wav":raise SystemExit("Reference required and output must be new WAV")
    if subprocess.check_output(["git","-C",str(a.source),"rev-parse","HEAD"],text=True).strip()!=PIN:raise SystemExit("Wrong Chatterbox source revision")
    import torch, torchaudio
    from chatterbox.tts_turbo import ChatterboxTurboTTS
    torch.set_num_threads(2)
    e=json.loads(a.episode.read_text());model=ChatterboxTurboTTS.from_pretrained(device="cpu",nano=True)
    # Keep long-form continuity, exact words; no generated music or synthetic filler.
    text=" ".join(b["caption"] for b in e["beats"])
    with tempfile.TemporaryDirectory() as tmp:
        ref=pathlib.Path(tmp)/"reference.wav";raw=pathlib.Path(tmp)/"raw.wav"
        subprocess.run(["ffmpeg","-v","error","-ss",str(a.reference_start),"-i",str(a.reference),"-t","10","-ac","1","-ar","24000",str(ref)],check=True)
        with wave.open(str(ref)) as w:
            if w.getnframes()/w.getframerate()<8:raise ValueError("reference clip too short")
        audio=model.generate(text,audio_prompt_path=str(ref))
        torchaudio.save(str(raw),audio.cpu(),model.sr)
        with wave.open(str(raw)) as w:duration=w.getnframes()/w.getframerate()
        # Small tempo correction only. Do not cut speech, wildly speed up or fill with fake content.
        ratio=duration/(e["duration"]-.3)
        if not .90<=ratio<=1.15:raise ValueError(f"Take requires new direction; duration={duration:.2f}s. No forced retiming.")
        a.out.parent.mkdir(parents=True,exist_ok=True)
        subprocess.run(["ffmpeg","-v","error","-i",str(raw),"-af",f"atempo={ratio},apad,atrim=duration={e['duration']}",
             "-ar","48000","-ac","1",str(a.out)],check=True)
    a.out.with_suffix(".review.json").write_text(json.dumps({"sha256":sha(a.out),"episode_sha256":sha(a.episode),"reference_sha256":sha(a.reference),
          "model":"Chatterbox Nano","revision":PIN,"source":"directed_synthetic","human_listening_review":"pending",
          "timing_alignment_review":"pending","voice_profile":e["voice_direction"]["voice_profile"],"publish_allowed":False},indent=2)+"\n")
if __name__=="__main__":main()
