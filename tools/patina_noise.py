"""Seamless material maps, all channels in linear space."""
from pathlib import Path
import numpy as np
rng=np.random.default_rng(567)
N=512
y,x=np.indices((N,N))/N
def field(w,h):
    v=rng.standard_normal((h,w))
    u=x*w;t=y*h
    a=u.astype(int);b=t.astype(int)
    f=u-a;g=t-b
    f=f*f*(3-2*f);g=g*g*(3-2*g)
    return sum(v[(b+j)%h,(a+i)%w]*(f if i else 1-f)*(g if j else 1-g) for j in (0,1) for i in (0,1))
rock=sum(field(4<<j,4<<j)*.79**j for j in range(7))
grain=field(31,5)+.42*field(88,12)
fibres=np.sin(2*np.pi*(59*x+.48*grain+.09*rock))*.38+grain
pits=np.maximum(0,field(170,170)-.88)
oxide=field(12,9)+rock*.42+field(109,97)*.19
data=np.stack([.5+rock*.169,.5+fibres*.204,.5+oxide*.21,.91-pits*.63],axis=-1)
np.uint8(np.clip(data,0,1)*255).tofile(Path('tools/patina_noise.rgba'))
