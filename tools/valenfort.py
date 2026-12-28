"""Blender 5.x, run from project root. X right, -Y toward the plaza, Z up."""
import bpy, random
from math import sin,cos,pi,tau
from mathutils import Vector as V, Euler
from pathlib import Path
random.seed(180)
r=random.uniform
choice=random.choice
bpy.ops.wm.read_factory_settings(use_empty=True)
out=Path.cwd()/'tools'
verts=[]; faces=[]; colors=[]; wind=[]
oak='6c382a'; gold='e4a34c'; wood='a15c39'; iron='29304a'
greens=['226753','275845','42855c','639849','97b959','487f76']
petals=['ff9655','ffd981','ff7281','b69aff','f3c5cd']
def poly(points,col,w=0):
    faces.append(tuple(range(len(verts),len(verts)+len(points))))
    verts.extend(points)
    colors.append(tuple((int(col[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,))
    wind.extend(w if isinstance(w,list) else [w]*len(points))
def box(pos,size,c,rot=(0,0,0)):
    m=Euler(rot).to_matrix()
    p=[V(pos)+m@V((a*size[0]/2,b*size[1]/2,d*size[2]/2)) for d in (-1,1) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
        poly([p[i] for i in f],c)
def rod(a,b,r1,r2,col,n=6):
    a,b=V(a),V(b); z=(b-a).normalized(); x=z.orthogonal().normalized(); y=z.cross(x)
    ring=[x*cos(i*tau/n)+y*sin(i*tau/n) for i in range(n)]
    for i,v in enumerate(ring):
        u=ring[i-1];poly([a+r1*u,a+r1*v,b+r2*v,b+r2*u],col)
    poly([b+r2*u for u in ring],col)
def tuft(p,s,count=32):
    p=V(p)
    for _ in range(count):
        a=r(0,tau); e=V((cos(a),sin(a),0)); side=V((-sin(a),cos(a),0))*s*r(.09,.24)
        base=p+e*s*r(0,.42)
        tip=base+(e*r(.25,.85)+V((0,0,r(.15,1.2))))*s
        mid=base.lerp(tip,.58)+V((0,0,.16*s))
        poly([base,mid-side,tip,mid+side],choice(greens),[.03,.35,.8,.35])
    for _ in range(max(1,count//9)):
        q=p+V((r(-.55,.55),r(-.42,.42),r(.65,1.23)))*s
        c=choice(petals)
        for i in range(5):
            a=tau*i/5; d=V((cos(a),.35*sin(a),sin(a)))*.155*s
            b=V((-d.z,0,d.x))*.51
            poly([q,q+d*.72-b,q+d,q+d*.72+b],c,.64)
        poly([q+V(t)*s*.063 for t in [(-1,-.6,-1),(1,-.6,-1),(0,-.6,1)]],'fff092',.64)
def finish(name):
    m=bpy.data.meshes.new(name); m.from_pydata(verts,[],faces);m.update()
    col=m.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='CORNER')
    uv=m.uv_layers.new()
    for f,c in zip(m.polygons,colors):
        for i in f.loop_indices:
            col.data[i].color=c
            uv.data[i].uv=(wind[m.loops[i].vertex_index],0)
    obj=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(obj)
    verts.clear();faces.clear();colors.clear();wind.clear()
# Gallery with brass rails, flower boxes, projecting tiled canopy and corbels.
for x in [-1.93,-.67,.67,1.93]:
    box((x,-.39,1.92),(.114,.84,.16),oak)
    box((x,-.76,2.32),(.092,.092,.84),wood)
    box((x,-.76,2.76),(.14,.14,.105),gold)
    rod((x,0,1.43),(x,-.69,1.95),.085,.06,oak)
for h in [2.12,2.65]:
    box((0,-.76,h),(4.08,.1,.073),gold)
for i in range(19):
    x=(i-9)*.207
    box((x,-.76,2.38),(.042,.042,.49),iron)
    box((x,-.76,2.39),(.104,.055,.104),gold,(0,pi/4,0))
box((0,-.42,2.02),(4.12,.84,.13),oak)
for sign in (-1,1):
    x=sign*1.32
    box((x,-.86,2.2),(1.08,.34,.23),wood)
    for i in range(5):tuft((x-.41+i*.2,-.9,2.29),.235,14)
    for i in range(7):
        box((x+(i-3)*.18,-.38,1.73),(.176,.75,.07),choice(['396678','395471','477d87']),(.37,0,0))
    box((x,-.74,1.59),(1.31,.07,.065),gold)
for i in range(11):
    a=(i-5)*.254
    box((.594*sin(a),-.19,1.29+.58*cos(a)),(.135,.18,.18),choice(['ad8a67','997963','c8aa85']),(0,a,0))
for sign in (-1,1):
    box((sign*.53,-.2,.74),(.13,.17,1.4),oak)
    for h in (.2,1.24,1.47):box((sign*.53,-.2,h),(.17,.2,.076),gold)
finish('Gallery')
# Heraldic pointed banner with a stitched border and an eight-point star.
rod((-.53,0,0),(.53,0,0),.035,.035,gold)
def silk(x,t):
    return (x,-.05+.045*sin(12*x),-t*(1.32-.35*abs(x)/.42))
xs=[-.42,-.38,-.32,-.30,-.2,-.1,0,.1,.2,.30,.32,.38,.42]
for i,(a,b) in enumerate(zip(xs,xs[1:])):
    for j in range(12):
        t=j/12;u=t+1/12
        poly([silk(a,t),silk(a,u),silk(b,u),silk(b,t)],gold if i in [0,2,9,11] or j in (0,11) else 'a42042',[t,u,u,t])
for i in range(16):
    def star(k):
        a=k*pi/8; rad=[.255,.074,.17,.074][k%4]
        return (rad*cos(a),-.107,-.53+rad*1.45*sin(a))
    pts=[(0,-.11,-.53),star(i),star(i+1)]
    poly(pts,'ffda70',[-p[2]/1.23 for p in pts])
finish('Banner')
# Tapered octagonal planters and a branching flowering tree.
for z,h,a,b,c in [(.08,.16,.42,.38,iron),(.31,.32,.34,.46,'ac5030'),(.5,.08,.48,.48,gold),(.55,.045,.43,.43,'31262a')]:
    rod((0,0,z-h/2),(0,0,z+h/2),a,b,c,10)
for i in range(7):tuft((.29*cos(i),.29*sin(i),.55),r(.31,.53))
finish('Urn')
for i in range(10):tuft((r(-.73,.73),r(-.26,.26),0),r(.26,.57),21)
finish('Herbs')
base=V((0,0,0))
for end in [(-.16,0,1.25),(.12,0,2.04),(-.17,.04,3.16)]:
    rod(base,end,.24-base.z*.06,.24-end[2]*.06,oak,8);base=V(end)
for i in range(13):
    a=i*2.4; d=V((cos(a),sin(a),0))
    b=V((.03,0,1.28+i*.128));m=b+d*r(.52,.92)+V((0,0,.47))
    q=m+d*.48+V((0,0,r(.32,.91)))
    rod(b,m,.1,.065,oak);rod(m,q,.068,.021,wood)
    for j in range(9):
        p=q+V((r(-.57,.57),r(-.54,.54),r(-.34,.32)))
        tuft(p,r(.32,.65),16)
finish('Linden')
# Fitted octagonal stone and bronze courses for the fountain.
for i in range(8):
    a=(i+.5)*pi/4
    for j in range(4):
        t=(j-1.5)*.343
        for h,rad,c,depth,thick in [(.37,1.686,choice(['746c79','817785','655f72']),.13,.34),(.58,1.55,'b7a399',.205,.096),(.51,1.65,gold,.064,.048)]:
            box((rad*cos(a)-t*sin(a),rad*sin(a)+t*cos(a),h),(depth,.336,thick),c,(0,0,a))
    box((1.78*cos(a),1.78*sin(a),.347),(.08,.182,.182),gold,(pi/4,0,a))
for h,radius in [(1.49,.67),(1.23,.43),(1.96,.17)]:
    rod((0,0,h-.046),(0,0,h+.03),radius+.04,radius,gold,8)
finish('Crown')
for i,o in enumerate(bpy.context.scene.objects):o.location.x=i*5
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Valenfort.blend'))
for o in bpy.context.scene.objects:o.location.x=0
bpy.ops.export_scene.gltf(filepath=str(out/'Valenfort.glb'),export_format='GLB',export_vertex_color='ACTIVE',export_materials='NONE')
