"""Blender background bake: contact occlusion, soft moon visibility, local lantern visibility."""
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from pathlib import Path
from math import cos,sin,sqrt,pi
import numpy as np
out=Path("tools")
W,H=512,288
lamps=[
 [(3.4,4.13,3.43),(1.13,1.63,-3.9),(5.46,1.91,-3.48)],
 [(3.05,2.6,-3.64),(5.21,1.7,-1.85),(3.42,2.78,1.7)],
 [(4.25,2.39,-3.04),(8.27,1.76,-2.27),(1.29,1.16,4.78),(2.57,2.61,-3.1)]]
atlas=np.zeros((3,H,W,3),np.float32)
sun=[V((-.49+.108*cos(i*1.571),1,.68+.108*sin(i*1.571))).normalized() for i in range(4)]
sky=[V((cos(i*2.4),.31+.142*i,sin(i*2.4))).normalized() for i in range(7)]
for area in range(3):
    xyz=np.fromfile(out/f'patina{area}.bin',dtype='<f4').reshape(-1,3,3)
    xyz=xyz[xyz[:,:,1].max(axis=1)>.095]
    verts=xyz.reshape(-1,3).tolist()
    bvh=BVHTree.FromPolygons(verts,[(i,i+1,i+2) for i in range(0,len(verts),3)],all_triangles=True)
    cast=bvh.ray_cast
    lights=[V((side*x,y,z)) for side in [-1,1] for x,y,z in lamps[area]]
    for j in range(H):
        z=(j+.5-H*.5)/20
        for i in range(W):
            x=(i+.5-W*.5)/20
            p=V((x,.062,z))
            ao=1.
            for d in sky:
                distance=cast(p,d,2.15)[3]
                if distance is not None:ao-=(1-distance/2.15)**2/7
            moon=sum(cast(p,d,11)[0] is not None for d in sun)*.25
            lamp=min(lights,key=lambda q:(q-p).length_squared)-p
            reach=lamp.length
            local=0.
            if reach<7:
                for k in (-.14,0,.14):
                    v=lamp+V((k,0,-k*.6))
                    if cast(p,v.normalized(),reach-.45)[0] is not None:local+=min(1.,(7-reach)*.45)/3.
            atlas[area,j,i]=(ao,1-moon,1-local)
    print('Baked',area,len(xyz),atlas[area].mean((0,1)),flush=True)
# Separable tent blur. Keep tight contacts; widen penumbra along the cast shadow.
def soften(arr):
    for axis in [1,2]:
        arr=(np.roll(arr,-1,axis)+2*arr+np.roll(arr,1,axis))*.25
    return arr
soft=soften(atlas)
soft[:,:,:,1:]=soften(soften(soft))[:,:,:,1:]
np.uint8(np.clip(soft,0,1)*255).tofile(out/'patina_shadow.rgb')

