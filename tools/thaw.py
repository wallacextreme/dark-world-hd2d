"""Bairro dos Moinhos and Jardim das Raízes. Run with Blender from project root."""
from pathlib import Path
exec(Path('tools/harbor.py').read_text(encoding='utf8').split('# Tapered')[0])
random.seed(432)
# Crooked rowan, with wind weights on the tips of each spray.
def canopy(p,w,palette):
    for j in range(108):
        a=r(0,tau)
        d=circle(a)
        t=r(.03,1)**.5
        q=p+w*(d*t+Z*(.42*(1-t*t)+r(-.24,.22)))
        u=circle(a+pi*.5)*w*r(.07,.19)
        v=(d-Z*r(.38,1.43))*w*r(.14,.34)
        poly([q-v*.41,q+u,q+v,q-u],choice(palette),[.13,.43,.79,.45])
def rowan(palette,bark):
    for i in range(9):
        d=circle(i*2.4)
        rod(d*1.16-Z*.08,d*.31+Z*.49,.063,.22,bark)
    p=V()
    for j in range(4):
        q=p+Z*.8+circle(j*2.1)*.29
        rod(p-Z*.09,q,.45-.072*j,.38-.07*j,bark,9)
        for k in range(3):
            d=circle(j*2.3+k*2.1)
            b=q+d*(1.51-j*.31)+Z*r(.32,.92)
            rod(q,b,.155,.062,bark)
            for s in [-1,1]:
                tip=b+circle(j*2.3+k*2.1+s)*.52+Z*r(.36,.89)
                rod(b,tip,.072,.019,oak)
                canopy(tip,r(.76,1.29),palette)
        p=q
rowan(['883321','b34421','e47123','ed9a29','ffcd55','f7aa3d'],oak)
finish('Rowan')
rowan(['16524a','277458','569845','89b557','a4c552'], '44353a')
finish('WildAsh')
for i in range(12):
    d=circle(i*2.4)
    tip=d*r(.19,.86)+Z*r(.29,1.12)
    rod(V(),tip,.036,.012,oak,4)
    canopy(tip,.34,greens)
    for j in range(4):bead(tip+circle(j*1.57)*.17,.054,choice(['ff6746','b82c37','f89036']))
finish('Holly')
for j in range(13):
    a=tau*j/13
    d=circle(a);side=circle(a+pi/2)
    def stem(t):return d*t*.87+Z*(1.91*t-1.47*t*t)*(1+.35*sin(j))
    for k in range(1,9):
        t=k/9;q=stem(t)
        rod(stem(t-1/9),q,.012,.011,'72a565',3)
        for s in [-1,1]:
            tip=q+side*s*.31*(1-t)+d*.16+Z*.046
            mid=q.lerp(tip,.5)
            poly([q,mid+d*.055,tip,mid-d*.055],choice(greens),[.06,.19,.38,.19])
finish('FernFan')
# Masonry windmill with a timber catwalk. Sail hub is separate.
lathe(V(),[(0,1.92,ink),(4.54,1.27,'a78c74'),(4.81,1.72,wood),(6.58,.13,'376777')],16)
for j in range(14):
    w=1.93-j*.046
    for i in range(24):
        a=(i+.5*(j%2))*tau/24
        box(circle(a)*w+Z*(.16+.32*j),(.115,w*.252,.305),choice(stone if j<3 else ['c49577','cba583','ddb78f','e8be91']),(0,-.14,a))
for h,w in [(.33,2.06),(2.58,1.72),(4.44,1.86),(4.67,1.83),(6.47,.31)]:
    lathe(Z*h,[(0,w,oak),(.13,w,bronze),(.17,w,gold)],24)
for s in [-1,1]:
    sash(s*.82,-1.58,1.54,.54,.96,fire)
    sash(s*.73,-1.37,3.43,.46,.79,fire)
box((0,-1.93,.94),(.89,.23,1.88),oak)
arch(0,-2.02,1.69,.48,.21,[bronze])
for j in range(6):box(((j-2.5)*.132,-2.06,.82),(.116,.04,1.58),wood)
bead(V((.28,-2.16,.92)),.071,gold)
rod((0,-1.31,4.6),(0,-2.36,4.6),.28,.2,oak)
finish('Mill')
for j in range(4):
    a=j*pi/2
    d=V((cos(a),0,sin(a)));u=V((-sin(a),0,cos(a)))
    rod(V(),d*3.14,.113,.059,oak)
    for t in range(10):
        q=d*(.69+t*.24)
        poly([q,q+.23*d,q+.23*d+u*.69,q+u*.69],wine if t in [0,8,9] else cream)
        rod(q,q+u*.72,.027,.017,bronze,4)
    rod(d*.69+u*.68,d*3.12+u*.68,.04,.028,wood)
rod(Y*.21,-Y*.24,.36,.27,bronze,12)
bead(-Y*.29,.18,gold)
finish('Sails')
# Leaded glass winter garden
for j in range(3):
    x=(j-1)*1.84
    box((x,0,1.33),(1.83,2.67,2.66),'224751')
    for i in range(4):
        sash(x+(i-1.5)*.405,-1.39,1.54,.36,1.86,fire if (i+j)%3 else '56af96')
    for i in range(9):
        a=i*pi/9;b=a+pi/9
        p=V((x+cos(a)*.94,-1.42,2.66+sin(a)*1.13))
        q=V((x+cos(b)*.94,-1.42,2.66+sin(b)*1.13))
        poly([p,q,q+Y*2.94,p+Y*2.94],choice(['38877d','509e96','59aaa6']))
        poly([p,q,(x,-1.42,2.66)],fire)
        rod(p,p+Y*2.94,.043,.043,bronze)
        rod(p,q,.073,.072,gold)
        rod(p,(x,-1.43,2.66),.029,.019,oak)
    for s in [-1,1]:box((x+.91*s,-1.47,1.33),(.12,.24,2.71),bronze)
    for k in range(6):tuft((x+(k-2.5)*.29,-1.72,.39),r(.28,.63),16)
ledge(0,0,.22,5.71,3.58)
ledge(0,0,2.54,5.6,3.03)
finish('GlassArcade')
for i,obj in enumerate(bpy.context.scene.objects):obj.location=(i%4*9,i//4*10,0)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Thaw.blend'))
for obj in bpy.context.scene.objects:obj.location=(0,0,0)
bpy.ops.export_scene.gltf(filepath=str(out/'Thaw.glb'),export_format='GLB',export_vertex_color='ACTIVE',export_materials='NONE')
