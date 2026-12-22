"""Zero-width evaluation bypasses rasterization and outputs sole centres."""
import numpy as np, os, subprocess as sp
from pathlib import Path
os.chdir(Path(__file__).parent)
d=np.fromstring(sp.check_output(['./square.exe','0']).decode(),sep=' ').reshape(-1,6)
for id in range(1,10):
    for side in (-1,1):
        body=d[(d[:,1]==id)&(d[:,2]==side)]
        f,x,y,z=body[:,[0,3,4,5]].T
        planted=(y<=.001)
        if id==3:planted&=((f<567)|(f>=634))
        active=(np.diff(f)==1)&planted[1:]&planted[:-1]
        slide=np.hypot(np.diff(x),np.diff(z))[active]
        print(id,side,'samples',len(f),'height',y.min(),y.max(),'planted pairs',len(slide),'max change',slide.max())
        assert y.min()>=-.001 and slide.max()<.001


