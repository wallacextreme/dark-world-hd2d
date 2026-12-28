"""Run in Blender after relief_atlas.tscn -- export. Coordinates in Godot X,Y,Z."""
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from math import cos,sin
import numpy as np
import json
root=Path('tools/relief_data')
bounds={'OutskirtsRoad':(-19,-9,56,18,9),'MagitekRuins':(-8,-24,16,42,10),
'ColosseumArena':(-13,-11,26,22,12),'TerroSanctuary':(-11,-11,22,22,12),
'Cistern':(-24,-24,48,48,8),'BellGrotto':(-38,-24,54,40,8),'GlacialPeak':(-28,-9,56,42,8)}
sky=[V((cos(i*2.4),.33+.19*i,sin(i*2.4))).normalized() for i in range(6)]
sun=[V((-.53+.14*cos(i*2.094),1,.55+.14*sin(i*2.094))).normalized() for i in range(3)]
meta={}
for f in sorted(root.glob('*.bin')):
    x0,z0,w,h,d=bounds.get(f.stem,(-6,-5,12,10,18))
    W,H=w*d,h*d
    xyz=np.fromfile(f,dtype='<f4').reshape(-1,3,3)
    xyz=xyz[xyz[:,:,1].max(axis=1)>.105]
    verts=xyz.reshape(-1,3).tolist()
    tree=BVHTree.FromPolygons(verts,[(i,i+1,i+2) for i in range(0,len(verts),3)],all_triangles=True)
    cast=tree.ray_cast
    lamps=[list(map(float,line.split())) for line in f.with_suffix('.txt').read_text().splitlines()]
    lights=[V(row[:3]) for row in lamps]
    out=np.ones((H,W,3),np.float32)
    xs=x0+(np.arange(W)+.5)/d
    for j in range(H):
        z=z0+(j+.5)/d
        if lamps: nearest=np.argmin([(xs-x)**2+(z-zl)**2+y*y for x,y,zl,r in lamps],axis=0)
        for i,x in enumerate(xs):
            p=V((x,.072,z))
            ao=1.
            for v in sky:
                t=cast(p,v,2.4)[3]
                if t is not None: ao-=(1-t/2.4)**2/6
            direct=1-sum(cast(p,v,10)[0] is not None for v in sun)/3
            local=1.
            if lamps:
                k=nearest[i]
                ray=lights[k]-p
                dist=ray.length
                strength=min(1,max(0,(lamps[k][3]-dist)*.54))
                if strength:
                    for dx in [-.15,.15]:
                        if cast(p,(ray+V((dx,0,-dx))).normalized(),max(.01,dist-.34))[0] is not None: local-=.5*strength
            out[j,i]=(ao,direct,local)
    for step in range(3):
        t=out[:,:,int(step>0):]
        for axis in [0,1]:
            t[:]=(np.roll(t,-1,axis)+2*t+np.roll(t,1,axis))*.25
    np.uint8(np.clip(out,0,1)*255).tofile(f.with_suffix('.rgb'))
    meta[f.stem]=[x0,z0,w,h,W,H]
    print(f.stem,len(lamps),out.mean((0,1)),flush=True)
assert len(meta)==20
(root/'maps.json').write_text(json.dumps(meta))

