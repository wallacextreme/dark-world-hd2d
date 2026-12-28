"""Dark World. Three local visual studies interpreted as new modular geometry."""
from pathlib import Path
exec(Path('tools/harbor.py').read_text(encoding='utf8').split('# Tapered')[0])
random.seed(66)
blue='213b77'; gilt='ffbc54'
def line(points,w,c,n=5):
    for a,b in zip(points,points[1:]):rod(a,b,w,w,c,n)
def rose(p,w):
    for j in range(2):
        for i in range(6):
            a=i*pi/3+j*.49
            u=V((cos(a),-.36,sin(a)))*w*(1-.41*j)
            t=V((-u.z,0,u.x))*.58
            q=p-Y*j*w*.31
            poly([q,q+u*.74+t,q+u*1.12,q+u*.74-t],choice(['ce1339','a61932','ff5346','f12e46']),.22)
    bead(p-Y*w*.62,w*.27,gold)
def leaves(p,w):
    for i in range(12):
        a=r(0,tau);u=V((cos(a),r(-.6,.65),sin(a)))*w*r(.5,1.3)
        t=V((-u.z,0,u.x))*.29
        poly([p,p+u*.46+t,p+u,p+u*.47-t],choice(greens),[0,.31,.56,.31])
def swag(p,width,drop):
    for j in range(2):
        line([p+X*width*i/16-Z*(drop+j*.076)*sin(i*pi/16) for i in range(17)],.021,gilt if not j else wine)
    for q in [p,p+X*width]:
        bead(q,.077,gold)
        rod(q-Z*.1,q-Z*.37,.041,.095,gilt)
        bead(q-Z*.12,.065,bronze)
for j in range(4):
    x=(j-1.5)*1.32
    swag(V((x-.66,0,0)),1.32,.22)
    for i in range(8):
        p=V((x+(i-3.5)*.14,-.04,-1.32+r(-.06,.05)))
        leaves(p,.19)
        rose(p-Y*.15,r(.075,.134))
    for k in range(4):leaves(V((x+.43,-.09,-1.44-.105*k)),.135)
finish('Festoon')
for j in range(3):
    for side in [-1,1]:
        p=V((side*.89,0,.29+j*.39))
        rod((side*.89,.1,0),(side*.89,.1,1.39),.056,.058,oak)
        bead(p,.09,gold)
    for i in range(4):
        p=V(((i-1.5)*.435,-.22+j*.15,.32+j*.39))
        rod(p-X*.215,p+X*.215,.191,.191,[wine,blue,'367677','d36545'][(j+i)%4],12)
        for k in [-.15,.15]:
            rod(p+X*k,p+X*(k+.028),.198,.198,gilt,12)
    box((0,j*.15-.22,.115+j*.39),(1.97,.52,.076),wood)
finish('Brocade')
for s in [-1,1]:
    rod((s*.85,0,0),(s*.85,0,2.62),.047,.047,gold)
    for j in range(9):leaves(V((s*.85,0,j*.27+.16)),.26)
for i in range(19):
    a=i*pi/18
    q=Z*2.59+V((cos(a),0,sin(a)))*.85
    if i:rod(prev,q,.046,.046,gold)
    leaves(q,.29)
    if i%2==0:rose(q-Y*.22,.167)
    prev=q
for j in range(6):
    p=V((.85+.11*sin(j*3),-.21,.45+j*.36))
    rose(p,.144)
finish('RoseArch')
# Octagonal pool, enamel relief and tiny lily pads
for i in range(8):
    a=(i+.5)*tau/8
    d=circle(a);u=circle(a+pi/2)
    for z in [.12,.53]:rod(d*1.726-u*.716+Z*z,d*1.726+u*.716+Z*z,.032,.032,gilt)
    for k in [-1,0,1]:
        p=d*1.735+u*k*.435+Z*.326
        line([p+v*.169 for v in [Z,u,-Z,-u,Z]],.027,gilt)
        bead(p,.069,bronze)
    p=d*r(.91,1.22)+Z*.61
    for k in range(3):
        q=p+u*.17*k+Z*k*.008
        poly([q+circle(j*tau/10)*.146 for j in range(10)],choice(greens))
    if i%2:
        for k in range(9):
            e=circle(k*tau/9)*.155
            v=circle(k*tau/9+1.57)*.054
            poly([p,p+e*.6+v+Z*.033,p+e+Z*.119,p+e*.6-v+Z*.033],'ffd5d5')
        bead(p+Z*.079,.051,gilt)
finish('Lilies')
for i in range(3):
    x=(i-1)*.79
    swag(V((x-.395,0,0)),.79,.16)
    poly([(x-.37,.015,0),(x+.37,.015,0),(x,.015,-.31)],blue)
    bead(V((x,-.015,-.106)),.037,gilt)
for s in [-1,1]:
    p=X*s*1.14-Z*.54
    rod(p,p+Z*.47,.018,.018,bronze)
    lathe(p,[(0,.05,oak),(.066,.124,bronze),(.288,.117,fire),(.39,.014,ink)],8)
finish('Valance')
def cord(t):return V((t*2.55-1.275,-.134*sin(pi*t),-.44*sin(pi*t)))
line([cord(i/20) for i in range(21)],.029,rope)
for j in range(11):
    p=cord(j/10)
    if j%2==1:bead(p,.092,gold)
    for k in range(5):
        for s in [-1,1]:
            t=(j+.5*s*(k%2))/10
            if t<0 or t>1:continue
            q=cord(t)-Z*k*.131
            w=cord(t+.05*s*(1-2*(k%2)))-Z*(k+1)*.131
            rod(q,w,.009,.009,'b39268',3)
finish('Seine')
for j in range(7):
    line([circle(i*tau/22)*(.47-.036*j)+Z*(.047*j+.066) for i in range(23)],.045,rope)
finish('Coil')
for s in [-1,1]:
    rod((s*.52,0,0),(s*.52,0,4.97),.074,.036,wood)
    line([V((s*.52,0,4.67)),V((s*1.53,0,.17))],.019,rope)
    for z in [2.32,3.65]:
        rod((s*.52-1,0,z),(s*.52+1,0,z),.052,.042,oak)
    poly([(s*.52,0,4.96),(s*.52+.94,.12,4.81),(s*.52,0,4.56)],wine,[0,1,0])
finish('Rigging')
for i,obj in enumerate(bpy.context.scene.objects):obj.location=(i%4*7,i//4*6,1.7)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Filigree.blend'))
for obj in bpy.context.scene.objects:obj.location=(0,0,0)
bpy.ops.export_scene.gltf(filepath=str(out/'Filigree.glb'),export_format='GLB',export_vertex_color='ACTIVE',export_materials='NONE')
