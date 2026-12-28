"""Pico Glacial. Blender axes in metres, front along -Y."""
from pathlib import Path
exec(Path('tools/harbor.py').read_text(encoding='utf8').split('# Tapered')[0])
random.seed(112)
snow=['e7f4ff','c5daef','d9edfa','aac8e7']
arctic=['4777a4','77c8e0','4295bc','8fc7e8','afdaf5']
def drift(p,w,d,h):
    n=11
    rings=[]
    for j in range(3):
        ring=[]
        for i in range(n):
            a=i*tau/n
            ring.append(p+V((cos(a)*w,sin(a)*d,0))*r(.86,1.14)*[1,.86,.4][j]+Z*h*[0,.59,1][j])
        rings.append(ring)
    for i in range(n):
        for k in range(2):
            a,b=rings[k:k+2]
            poly([a[i-1],a[i],b[i],b[i-1]],choice(snow[1:] if not k else snow[:3]))
    poly(rings[2],snow[0])
drift(V(),1.68,1.12,.49)
finish('Drift')
# Layered branches under fresh snow
rod(V(),Z*5.7,.237,.071,oak)
for j in range(7):
    w=1.59-.186*j
    z=.49+.686*j
    for i in range(13):
        a=i*tau/13+j
        v=circle(a)*w;u=circle(a+.467)*w
        peak=Z*(z+1.73)
        tip=Z*(z-r(.03,.31))+(v+u)*.59
        p=Z*(z+.21)+v*.74;q=Z*(z+.21)+u*.74
        poly([p,tip,q,peak],choice(['1d4852','20404c','33635a']))
        poly([p+v*.15,tip.lerp(peak,.17)+v*.11,q+u*.15,peak+Z*.11],choice(snow))
drift(V(),.77,.76,.29)
finish('SnowFir')
# A craggy skyline and glacial veins
for j in range(7):
    p=V(((j-3)*4,r(-2,2),-.5));h=r(6.4,13.8)
    top=p+V((r(-2,2),r(-1,1),h))
    for i in range(13):
        a=p+circle(tau*i/13)*5.2;b=p+circle(tau*(i+1)/13)*5.2
        poly([a,b,top],choice(slate))
        poly([a.lerp(top,r(.37,.74))+Z*.15,b.lerp(top,r(.4,.76))+Z*.15,top+Z*.15],choice(snow))
finish('Summits')
for j in range(12):
    p=V((r(-.86,.86),r(-.43,.43),-.13));w=r(.13,.44)
    q=p+V((p.x*.64,r(-.33,.33),r(.69,3.36)))
    for i in range(6):
        a=circle(i*tau/6)*w;b=circle((i+1)*tau/6)*w
        poly([p+a,p+b,q+b*.73,q+a*.73],choice(arctic))
        poly([q+a*.73,q+b*.73,q+Z*w*1.54],choice([ice]+snow))
        if i==4:poly([p+a*1.01,q+a*.742,q+a*.66+b*.086],ice)
finish('Frost')
# Three hanging bronze bells with polished lips
for side in [-1,1]:
    x=side*.86
    box((x,0,1.28),(.172,.24,2.56),wood)
    for z in [.11,.36,2.19]:ledge(x,0,z,.24,.31)
    rod((x,0,1.62),(side*.21,0,2.43),.079,.086,bronze)
box((0,0,2.46),(2.31,.44,.19),oak)
for s in [-1,1]:
    box((s*.61,0,2.78),(1.39,.92,.19),copper,(0,s*.35,0))
    box((s*.61,0,2.89),(1.39,.94,.086),snow[0],(0,s*.35,0))
lathe(Z*.79,[(0,.69,ink),(.12,.69,gold),(.22,.56,bronze),(.28,.54,pale),(.83,.39,bronze),(1.08,.37,gold),(1.26,.18,bronze),(1.31,.01,pale)],18)
for j in range(12):bead(Z*1.24+circle(j*pi/6)*.503,.051,ice)
rod(Z*2.08,Z*2.51,.068,.062,iron)
bead(Z*.68,.16,gold)
finish('Carillon')
# Lodge and longhouse with timber framing and scalloped eaves
for small in [False,True]:
    h=2.84 if small else 3.87
    box((0,1.77,h/2),(5.66,3.59,h),'805643' if small else 'ab704b')
    for j in range(12):box((0,-.08,j*.218+.14),(5.71,.16,.198),choice([oak,wood,'875039']))
    for z in [.14,2.37,h]:ledge(0,1.65,z,5.78,3.76)
    for s in [-1,1]:
        for x in [.98,2.69]:box((x*s,-.17,h/2),(.18,.26,h),oak)
        sash(s*1.83,-.27,1.41,1.17,1.32,fire)
        if not small:
            sash(s*1.83,-.21,3.28,.94,.73,fire)
            rod((.93*s,-.32,2.67),(2.68*s,-.32,h),.084,.09,oak)
        drift(V((s*1.99,-.46,0)),1.12,.56,.46)
    for i in range(9):box(((i-4)*.168,-.19,1.08),(.157,.16,2.16),copper if not small else bronze)
    arch(0,-.23,1.67,.798,.34,stone)
    for z in [.2,1.6]:box((0,-.29,z),(1.61,.1,.094),iron)
    bead(V((.44,-.34,.97)),.091,gold)
    poly([(-2.89,-.14,h),(2.89,-.14,h),(0,-.14,h+2.47)],oak)
    sash(0,-.21,h+.87,.86,.96,fire)
    for side in [-1,1]:
        for j in range(13):
            x=(3.27-j*.252)*side
            z=h-.39+j*.217
            box((x,1.6,z),(.38,4.79,.18),choice(slate),(0,side*.71,0))
            box((x,1.6,z+.157),(.4,4.81,.21),choice(snow[:3]),(0,side*.71,0))
            if j%2==0:rod((x,-.71,z),(x,-.71,z-r(.26,.91)),.079,.008,choice(arctic))
        rod((3.39*side,-.88,h-.51),(0,-.88,h+2.43),.112,.099,wood)
    for j in range(4):
        x=1.84
        box((x,1.31,h+1.19+j*.4),(.64,.6,.383),choice(stone))
    ledge(1.84,1.31,h+2.68,.74,.77)
    finish('Lodge' if not small else 'LogHouse')
# Mountain bunks with embroidered wool blankets
for side in [-1,1]:
    for x in [-1.28,1.28]:box((x,side*.58,.96),(.126,.126,1.92),oak)
for z in [.31,1.35]:
    box((0,0,z),(2.69,1.24,.15),bronze)
    box((0,0,z+.153),(2.52,1.18,.188),cream)
    box((-.92,0,z+.303),(.44,.91,.16),snow[0])
    box((.33,0,z+.277),(1.84,1.3,.132),wine)
    for x in [-.44,-.32,1.02]:box((x,0,z+.299),(.062,1.327,.117),gold)
for i,objname in enumerate(['Bunks']):finish(objname)
# Observatory, copper dome with meridian ribs and a long brass refractor.
lathe(V(),[(0,2.32,stone[1]),(.39,2.29,stone[0]),(.48,2.41,bronze),(2.77,2.31,'3b586d'),(2.9,2.41,gold),(3.13,2.47,iron),(3.24,2.42,bronze)],24)
for j in range(16):
    a=tau*j/16;v=circle(a)
    box(v*2.337+Z*1.85,(.15,.13,2.33),bronze,(0,0,a))
    if j not in [11,12,13]:
        t=a+pi/16
        box(circle(t)*2.286+Z*1.8,(.089,.56,1.33),fire,(0,0,t))
        box(circle(t)*2.344+Z*1.85,(.048,.57,.054),iron,(0,0,t))
    for k in range(9):
        def dome(t,u):return circle(t)*2.41*cos(u*pi/18)+Z*(3.21+2.05*sin(u*pi/18))
        poly([dome(a,k),dome(a+pi/8,k),dome(a+pi/8,k+1),dome(a,k+1)],choice([copper,'386470','427682']))
        rod(dome(a,k),dome(a,k+1),.051,.048,gold,5)
bead(Z*5.32,.18,ice)
for i in range(8):box(((i-3.5)*.178,-2.31,1.07),(.171,.27,2.14),wood)
arch(0,-2.42,1.69,.82,.38,stone)
for t in [-1,1]:
    box((t*.84,-2.43,.84),(.21,.35,1.71),stone[3])
    drift(V((t*1.61,-1.93,0)),.8,.72,.47)
bead(V((.42,-2.47,1.1)),.101,gold)
def scope(p,scale):
    d=V((.62,-.73,.31)).normalized()*scale
    rod(p-d*.82,p+d*2,.23*scale,.36*scale,bronze,12)
    for k in [-.7,.1,1.14,1.82]:rod(p+d*k,p+d*(k+.16),(.35+k*.04)*scale,(.35+k*.04)*scale,gold,12)
    rod(p+d*2,p+d*2.06,.29*scale,.29*scale,ice,12)
scope(Z*3.65-Y*1.27,1.27)
finish('Dome')
for i in range(3):
    rod(circle(i*tau/3)*.86,Z*1.72,.057,.093,wood)
bead(Z*1.72,.25,gold)
scope(Z*1.95,1.08)
finish('Refractor')
for i,obj in enumerate(bpy.context.scene.objects):obj.location=(i%4*9,i//4*10,0)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Alpine.blend'))
for obj in bpy.context.scene.objects:obj.location=(0,0,0)
bpy.ops.export_scene.gltf(filepath=str(out/'Alpine.glb'),export_format='GLB',export_vertex_color='ACTIVE',export_materials='NONE')
