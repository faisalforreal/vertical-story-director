"""Full decode and sample the encoded delivery, never the source raster stream."""
import os,json,subprocess as sp,sys
from pathlib import Path
import cv2 as cv
import numpy as np
os.chdir(Path(__file__).parent)
path=str(Path('reel.mp4').resolve())
def command(args):
    return sp.run(args,capture_output=True,text=True,check=True)
streams=json.loads(command(['ffprobe','-loglevel','error','-protocol_whitelist','file','-show_format','-show_streams','-of','json',path]).stdout)
v,a=streams['streams']
print({k:v[k] for k in ['codec_name','width','height','pix_fmt','avg_frame_rate','r_frame_rate','duration','time_base','nb_frames','start_time']})
print({k:a[k] for k in ['codec_name','sample_rate','channels','duration','start_time']})
assert (v['width'],v['height'],v['avg_frame_rate'],v['nb_frames'])==(720,1280,'30/1','900')
assert abs(float(streams['format']['duration'])-30)<.001 and a['channels']==2
meter=command(['ffmpeg','-xerror','-nostdin','-hide_banner','-nostats','-protocol_whitelist','file','-i',path,'-map','0:v','-map','0:a','-af','ebur128=peak=true','-f','null','-'])
print(meter.stderr.split('Summary:')[-1])
selected=[0,29,68,96,136,165,211,236,250,278,312,371,402,449,485,509,529,556,569,583,601,638,665,707,741,755,787,805,824,835,845,858,868,882,897]
caps=cv.VideoCapture(path)
means=[];motion=[];cells=[];details=[]
detail_frames=[*range(241,255,2),*range(519,526),*range(555,569),*range(667,695,2),*range(822,878,4)]
i=0
while True:
    ok,p=caps.read()
    if not ok:break
    gray=cv.cvtColor(cv.resize(p,(180,320),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)
    means.append(gray.mean())
    motion.append(cv.absdiff(gray,last).mean() if i else 0)
    last=gray
    if i in detail_frames:
        thumb=cv.resize(p,(126,224),interpolation=3)
        cv.putText(thumb,str(i),(4,15),0,.47,(30,40,60),3)
        cv.putText(thumb,str(i),(4,15),0,.47,(255,255,255),1)
        details.append(thumb)
    if i in selected:
        pic=cv.resize(p,(270,480),interpolation=cv.INTER_AREA)
        bar=np.full((27,270,3),(32,19,16),'u1')
        cv.putText(bar,f'{i//30:02d}s + {i%30:02d}f     /     {i:03d}',(9,19),cv.FONT_HERSHEY_SIMPLEX,.49,(228,229,239),1,cv.LINE_AA)
        cells.append(np.vstack([pic,bar]))
    i+=1
caps.release()
cv.imwrite('Motion.jpg',np.vstack([np.hstack(details[j:j+7]) for j in range(0,len(details),7)]))
assert i==900 and max(means[-2:])<1.5 and min(means[:-2])>10
print('Decoded',i,'frames. Near-black',np.where(np.array(means)<5)[0])
print('Mean absolute image changes above 36',np.where(np.array(motion)>36)[0])
print('Adjacent luma jumps above 35',np.where(abs(np.diff(means))>35)[0]+1)
print('Impact means',np.int32(means[553:566]))
print('Identical frame pairs ending on',np.where(np.array(motion)<.001)[0][1:])
cv.imwrite('Review.jpg',np.vstack([np.hstack(cells[j:j+5]) for j in range(0,len(cells),5)]),[cv.IMWRITE_JPEG_QUALITY,93])
audio=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',path,'-map','0:a','-ac','1','-ar','48000','-f','f32le','-']),'<f4')[:1440000]
rms=np.sqrt((audio.reshape(900,-1)**2).mean(1))
print('Decoded mono RMS dBFS per region')
for a,b in [(0,84),(87,148),(207,219),(246,251),(287,332),(346,417),(418,493),(500,517),(522,555),(555,590),(677,716),(737,794),(844,886),(898,900)]:
    print(a,b,round(20*np.log10(max(1e-8,np.sqrt(np.mean(rms[a:b]**2)))),1))




