"""World detail kit. Z up, plant bend weights stored in UV.x."""
from pathlib import Path
exec(Path('tools/vesper.py').read_text(encoding='utf8').split('# Dark recessed')[0])
random.seed(731)
def blade(p,u,h,w,col):
    side=V((-u.y,u.x,0)).normalized()*w
    m=p+u*.46+Z*h*.82
    end=p+u+Z*h*.54
    ridge=m+Z*w*.44
    poly([p,m+side,end,ridge],col,[0,.36,.85,.36])
    poly([p,ridge,end,m-side],choice([col,'47875b','628648']),[0,.36,.85,.36])
def tuft(p,cold=False):
    for i in range(27):
        u=circle(i*2.4)*r(.28,.76)
        blade(p+u*.08,u,r(.21,.88),r(.046,.117),choice(['26647b','169987','386a83'] if cold else ['285345','427338','87a758','224939']))
def flowers(p,colors):
    for i in range(9):
        u=circle(i*2.4)*r(.09,.51)
        top=p+u+Z*r(.52,1.08)
        rod(p,top,.015,.008,'4f7734',4)
        for j in range(4):
            q=top-Z*.075*j+circle(i+j*2.4)*.048
            rod(q+Z*.04,q-Z*.033,.019,.068,choice(colors),6)
            rod(q-Z*.032,q-Z*.046,.07,.041,choice(colors),6)
tuft(V())
flowers(V(),['cb6696','fa8c73','ffcf87','bb4672'])
finish('Foxglove')
tuft(V(),True)
flowers(V(),['5beccf','6cb5ff','51ffff','796bd4'])
finish('Ghostbell')
for i in range(28):
    u=circle(i*2.4)*r(.16,.5)
    top=u+Z*r(.63,1.09)
    rod(u*.52,top,.014,.009,'be9048',4)
    blade(u*.6,u*.74,.58,.034,'a6a24d')
    for j in range(5):
        q=top-Z*.047*j
        rod(q,q+Z*.102+circle(j*3.14+i)*.05,.031,.004,choice(['dfa240','f2cb73','ffe585']),4)
finish('Barley')
for name,c in [('JadeUrn','135361'),('ClayUrn','963e2f')]:
    lathe(V(),[(0,.24,bronze),(.075,.29,c),(.13,.23,gold),(.34,.37,c),(.48,.37,c),(.55,.26,bronze),(.6,.3,gold),(.655,.31,c)],12)
    for i in range(12):
        a=i*tau/12;u=circle(a);t=circle(a+pi/2)
        q=u*.373+Z*.404
        poly([q-Z*.069,q+t*.068,q+Z*.069,q-t*.068],gilt)
    tuft(Z*.59,name=='JadeUrn')
    flowers(Z*.59,['fff9bd','ffd189','f9986a'] if name=='ClayUrn' else ['9a85e0','73daef','f3ddfa'])
    finish(name)
for name,c in [('SunCage','ffab48'),('MoonCage','56ffff')]:
    lathe(V(),[(0,.055,bronze),(.12,.24,gold),(.16,.26,c),(.58,.208,c),(.61,.29,gold),(.72,.169,bronze),(.79,.079,ink)],8)
    for i in range(8):
        u=circle(i*pi/4)
        rod(u*.261+Z*.145,u*.217+Z*.61,.022,.025,bronze,5)
        bead(u*.255+Z*.156,.04,gilt)
    rod(Z*.72,Z*1.66,.026,.019,iron)
    for z in [.86,1.07,1.28,1.49]:bead(Z*z,.043,gold)
    finish(name)
for i in range(11):
    p=V(((i-5)*.19,0,0))
    n=random.randint(4,12)
    for j in range(n):
        q=p+V((r(-.058,.058),r(-.05,.04),-.098))
        rod(p,q,.012,.009,'395a35',4)
        u=V(((-1)**j*.144,-.071,-.141))
        poly([p,p+u*.5+Z*.095,q+u,p+u*.5-Z*.086],choice(['29664c','82ab52','5b963b','34603d']),j/n*.58)
        if j==n-1:bead(q,.034,'ffd689')
        p=q
finish('Tendril')

# Interlaced willow strands and bowed vertical stakes.
for j in range(9):
    z=.048+j*.042
    a=[]
    for i in range(49):
        u=circle(i*tau/48)
        a.append(u*(.303+z*.25+.013*cos(i*pi/2+j*pi))+Z*z)
    line(a,.024,choice(['975933','b97e42','825033','ad7744']),4)
for i in range(24):
    u=circle(i*tau/24)
    rod(u*.306,u*.407+Z*.42,.019,.019,'6c3e23',5)
for z in [.032,.407,.439]:
    band(Z*z,.305+z*.25,.027,'deaf68',n=32)
rod(Z*.304,Z*.33,.38,.38,'3b271c',24)
finish('Willow')
for i,obj in enumerate(bpy.context.scene.objects):obj.location=((i%4)*2.4,(i//4)*2.4,1.5)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Understory.blend'))
for obj in bpy.context.scene.objects:obj.location=(0,0,0)
bpy.ops.export_scene.gltf(filepath=str(out/'Understory.glb'),export_format='GLB',export_vertex_color='ACTIVE',export_materials='NONE')

