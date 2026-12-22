"""Two fixed-pitch rhythmic edits using only Aura Stone audio."""
from pathlib import Path
import numpy as np
from scipy.io import wavfile

bank = Path(__file__).resolve().parent/"reference_audio"
folder = bank/"aura_stone"
folder.mkdir(exist_ok=True)
if not (folder/"after-pushing-back.wav").exists():
    rate,pcm=wavfile.read(bank/"stone.wav",mmap=True)
    assert rate==48000
    clip=pcm[2055312:2055312+148176].copy()
    for tail,n in [(False,288),(True,1680)]:
        view=clip[::-1] if tail else clip
        view[:n]=np.rint(view[:n]*np.sin(np.linspace(0,np.pi/2,n))[:,None]**2)
    wavfile.write(folder/"after-pushing-back.wav",rate,clip)
sr,original = wavfile.read(folder/"after-pushing-back.wav")
rate,score = wavfile.read(bank/"stone.wav",mmap=True)
assert sr == rate == 48000
bar = round(4*60/168*sr)
overlap = round(.014*sr)
lead = round(.006*sr)
fade = np.sin(np.linspace(0,np.pi/2,overlap))[:,None]**2
main = (original,round(.010*sr)+bar)
answer = (score,round(37.119*sr))
breakdown = (score,round(54.497*sr))

def edit(name,sections):
    # Splice before attacks. Keep the original opening and final release.
    boundary = main[1]+bar-lead
    output = original[:boundary].copy()
    for j,(track,beat) in enumerate(sections):
        start = beat-lead
        end = len(track) if j==len(sections)-1 else start+bar
        part = track[start-overlap:end].copy()
        part[:overlap] = np.rint(output[-overlap:]*(1-fade)+part[:overlap]*fade)
        output = np.concatenate((output[:-overlap],part))
    assert np.array_equal(output[:boundary-overlap],original[:boundary-overlap])
    assert len(output)==len(original)+len(sections)*bar
    wavfile.write(folder/(name+".wav"),sr,output)
    print(name,len(output)/sr)

edit("steady-grid",[main]*4)
edit("beat-variation",[answer,main,breakdown,main])
