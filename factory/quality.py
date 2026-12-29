"""Technical diagnostics, not a substitute for human listening or viewing."""
import subprocess
import numpy as np

def audio_diagnostics(path, seconds):
    raw = subprocess.check_output(["ffmpeg","-v","error","-i",str(path),"-map","0:a:0","-vn",
        "-ac","1","-ar","16000","-t",str(seconds),"-f","f32le","pipe:1"])
    samples=np.frombuffer(raw,dtype=np.float32)
    if len(samples)<16000*(seconds-.25):raise ValueError("audio track ends before approved duration")
    if not np.isfinite(samples).all():raise ValueError("invalid audio samples")
    windows=[samples[i:i+4000] for i in range(0,len(samples),4000)]
    rms=np.array([np.sqrt(np.mean(w*w)) for w in windows])
    active=float(np.mean(rms>=.00316)) # approximately -50 dBFS, conservative silence screen
    if active<.15 or float(np.max(rms))<.01:raise ValueError("audio is silent or nearly inaudible")
    return {"coverage_seconds":round(len(samples)/16000,3),"active_window_fraction":round(active,3),
            "peak_dbfs":round(20*np.log10(max(float(np.max(np.abs(samples))),1e-9)),2),
            "human_listening_still_required":True}
