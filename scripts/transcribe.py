"""Optional word timing review using local weights only."""
from pathlib import Path
import sys
model=Path.home()/'.cache/whisper/base.pt'
if not model.is_file():raise SystemExit('Missing local Whisper base.pt. Skipping without downloading.')
import torch,whisper
torch.set_num_threads(3)
audio=Path(sys.argv[1]).resolve(strict=True)
result=whisper.load_model(str(model),device='cpu').transcribe(str(audio),fp16=False,language='en',word_timestamps=True)
for segment in result['segments']:
    print([(round(w['start']*30),w['word']) for w in segment['words']])
