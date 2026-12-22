"""Offline source preservation, analysis and selected excerpt extraction."""
import argparse
from scipy.signal import correlate
import json
import subprocess
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

ROOT = Path(__file__).resolve().parent
BANK = ROOT / "reference_audio"
TRACKS = {"quiet":"*Keep it down*", "future":"He could*", "stone":"It took*",
          "toll":"Pip paid*", "race":"Renn had*", "catch":"Rubi was*"}


def save(path, obj):
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding="utf8")


def extract():
    BANK.mkdir(exist_ok=True)
    index = {}
    for key,pattern in TRACKS.items():
        source, = ROOT.parent.glob(pattern+".mp4")
        track = BANK/(key+".m4a")
        pcm = BANK/(key+".wav")
        for inp,out,codec in [(source,track,"copy"),(track,pcm,"pcm_s16le")]:
            if not out.exists():
                tmp = out.with_suffix(".part"+out.suffix)
                subprocess.run(["ffmpeg","-v","error","-nostdin","-y","-i",str(inp),
                                "-map","0:a:0","-vn","-c:a",codec,str(tmp)],check=True)
                tmp.replace(out)
        sr,x = wavfile.read(pcm,mmap=True)
        assert sr==48000 and x.ndim==2 and x.shape[1]==2
        index[key] = dict(source=source.name,seconds=len(x)/sr,rate=sr,channels=2)
        print(key,round(len(x)/sr,2),flush=True)
    save(BANK/"sources.json",index)


def speech():
    # Supplying a local checkpoint path avoids model hub resolution.
    import whisper
    import torch
    model = Path.home()/".cache/whisper/base.pt"
    if not model.is_file():
        raise FileNotFoundError(model)
    torch.set_num_threads(4)
    engine = whisper.load_model(str(model),device="cpu")
    for key in TRACKS:
        result = engine.transcribe(str(BANK/(key+".wav")),language="en",fp16=False,
                                   word_timestamps=True,temperature=0,condition_on_previous_text=False)
        words = [w for seg in result["segments"] for w in seg["words"]]
        save(BANK/(key+".words.json"),words)
        print(key,result["text"],flush=True)


def scan():
    for key in TRACKS:
        sr,x = wavfile.read(BANK/(key+".wav"))
        x = x.astype(float)/32768
        mid = x.mean(axis=1)
        side = (x[:,0]-x[:,1])/2
        def rms(a):
            return np.sqrt(np.mean(a[:len(a)//480*480].reshape(-1,480)**2,axis=1))
        print(key,"side/mid dB",round(20*np.log10((np.linalg.norm(side)+1e-9)/np.linalg.norm(mid)),1))
        for label,a in [("low",sosfilt(butter(4,100,fs=sr,output="sos"),mid)),
                        ("high",sosfilt(butter(4,5200,fs=sr,output="sos",btype="high"),mid)),("side",side)]:
            scores = rms(a)
            times = []
            for _ in range(7):
                i = int(scores.argmax())
                times.append(i/100)
                scores[max(0,i-65):i+65]=0
            print(label,times)


def reduce_repeat(x,reference,rate):
    """Subtract only a correlated mono component from a second mix."""
    a = x.mean(1)
    b = reference.mean(1)
    power = np.cumsum(np.r_[0,b*b])
    energy = power[len(a):]-power[:-len(a)]
    cross = correlate(b,a,mode="valid")
    score = cross/np.sqrt(1e-12+energy*np.dot(a,a))
    i = int(score.argmax())
    if score[i]<.5:
        raise ValueError("weak match; keep original instead")
    return a-(cross[i]/energy[i])*b[i:i+len(a)],dict(match_seconds=i/rate,correlation=float(score[i]))


def cuts():
    folder = BANK/"effects"
    folder.mkdir(exist_ok=True)
    entries = json.loads((ROOT/"cuts.json").read_text())
    report = {}
    for tag,(key,start,end,low,high,method) in entries.items():
        sr,pcm = wavfile.read(BANK/(key+".wav"),mmap=True)
        raw = pcm[round(start*sr):round(end*sr)]
        assert 0<=start<end<=len(pcm)/sr
        wavfile.write(folder/(tag+".raw.wav"),sr,raw)
        x = raw.astype(float)/32768
        meta = {}
        if method.startswith("subtract"):
            _,other,at,stop = method.split()
            ref = wavfile.read(BANK/(other+".wav"),mmap=True)[1]
            ref = ref[round(float(at)*sr):round(float(stop)*sr)].astype(float)/32768
            signal,meta = reduce_repeat(x,ref,sr)
            meta["match_seconds"]+=float(at)
        elif method=="side":
            signal = (x[:,0]-x[:,1])/2
        else:
            signal = x.mean(1)
        signal = sosfilt(butter(3,[low,high],fs=sr,btype="bandpass",output="sos"),signal)
        for a,ms in [(signal,3),(signal[::-1],22)]:
            n = min(len(a)//2,round(ms*sr/1000))
            a[:n]*=np.linspace(0,1,n)
        out = signal/max(1e-6,np.max(abs(signal)))
        wavfile.write(folder/(tag+".wav"),sr,(out*28000).astype("<i2"))
        words = BANK/(key+".words.json")
        if words.exists():
            meta["possible_words"] = [w["word"] for w in json.loads(words.read_text(encoding="utf8"))
                                      if w["start"]<end and w["end"]>start]
        report[tag] = dict(source=key,start=start,end=end,method=method,band=[low,high],**meta)
        save(folder/"report.json",report)
        print(tag,meta,flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=["extract","speech","scan","cuts"])
    globals()[parser.parse_args().action]()
