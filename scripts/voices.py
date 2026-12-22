"""Gemini-only voicing and local re-render for Staring Contest."""
import base64,http.client,json,os,re,subprocess,sys,time,wave
from pathlib import Path
os.chdir(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parent)
story=json.loads(Path('story.json').read_text(encoding='utf8'))
cast=story['cast']
lines=[(x['role'],x['text'],x['delivery']) for x in story['lines']]
def key_prompt():
    key=os.getenv('GEMINI_API_KEY','').strip()
    if key:return key
    import tkinter as tk
    from tkinter import simpledialog
    root=tk.Tk()
    root.withdraw()
    root.attributes('-topmost',True)
    try:
        return (simpledialog.askstring('Vertical Story Director | Gemini TTS',
          f'Enter Gemini API key for {len(lines)} voice lines. Used in memory only.\nOnly sent to generativelanguage.googleapis.com.',show='*',parent=root) or '').strip()
    finally:root.destroy()
def api(key,path,data=None):
    for attempt in range(3):
        c=http.client.HTTPSConnection('generativelanguage.googleapis.com',timeout=90)
        try:
            c.request('POST' if data else 'GET','/v1beta/'+path,json.dumps(data) if data else None,
                      {'Content-Type':'application/json','x-goog-api-key':key})
            r=c.getresponse()
            blob=r.read()
            if r.status==200:return json.loads(blob)
            if r.status not in (429,500,502,503,504) or attempt==2:
                raise SystemExit(f'Gemini HTTP {r.status}. Completed takes preserved.')
        finally:c.close()
        time.sleep(32)
def make():
    pending=[i for i in range(len(lines)) if not Path(f'{i}.wav').exists()]
    if not pending:return
    key=key_prompt()
    if not key:raise SystemExit('No key entered.')
    models={m['name'] for m in api(key,'models?pageSize=1000')['models']}
    model=next((m for m in ['models/gemini-3.1-flash-tts-preview','models/gemini-2.5-flash-preview-tts'] if m in models),None)
    if not model:raise SystemExit('No supported Gemini Flash TTS model listed.')
    print(model,flush=True)
    for i in pending:
        role,line,cue=lines[i]
        voice,style=cast[role]
        prompt=f'Perform as {style}. Use a natural General American accent. {cue} In a quick animated short, say only the following dialogue exactly once:\n{line}'
        data={'contents':[{'parts':[{'text':prompt}]}],'generationConfig':{'responseModalities':['AUDIO'],'speechConfig':{'voiceConfig':{'prebuiltVoiceConfig':{'voiceName':voice}}}}}
        response=api(key,model+':generateContent',data)
        audio=next(p['inlineData'] for p in response['candidates'][0]['content']['parts'] if 'inlineData' in p)
        pcm=base64.b64decode(audio['data'])
        rate=int(re.search(r'rate=(\d+)',audio['mimeType'])[1])
        if len(pcm)<rate*.3 or len(pcm)>rate*14 or len(pcm)%2:raise SystemExit(f'Check take {i}')
        with wave.open('current.tmp','wb') as out:
            out.setparams((1,2,rate,0,'NONE',''));out.writeframes(pcm)
        Path('current.tmp').replace(f'{i}.wav')
        print(i,voice,round(len(pcm)/(2*rate),2),flush=True)
if __name__=='__main__':make()
