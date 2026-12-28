"""Working shopfronts, hand tools and furniture. Front faces -Y."""
from pathlib import Path
exec(Path('tools/harbor.py').read_text(encoding='utf8').split('# Tapered')[0])
random.seed(300)
def dial(p,w):
    rod(p+Y*.06,p-Y*.06,w,w,cream,32)
    for j in range(12):
        a=j*pi/6
        box(p+V((cos(a),-.13,sin(a)))*w,(w*.17,.09,w*.051),bronze,(0,-a,0))
    for d in [V((.54,0,.37)),V((-.29,0,.79))]:
        rod(p-Y*.13,p+d*w-Y*.13,.038,.021,ink)
    bead(p-Y*.14,.068,gold)
def bottle(p,w,c):
    lathe(p,[(0,w*.7,c),(.03,w,bronze),(w*2.1,w,c),(w*2.6,w*.44,c),(w*3.1,w*.44,cream),(w*3.4,w*.43,wood)],8)
for k,name in enumerate(['ClockHouse','GreenHouse','PilotHouse','WeaverHouse']):
    wall=['ab7354','52817a','547193','a96051'][k]
    cloth=[wine,'33745a','264c79','a13a65'][k]
    h=[4.22,3.54,4.47,3.69][k]
    box((0,1.68,h/2),(5.38,3.32,h),wall)
    for z in [.14,2.44,h]:ledge(0,1.56,z,5.51,3.32)
    for s in [-1,1]:
        for x in [.85,2.57]:
            box((s*x,-.08,h*.5),(.167,.22,h),oak)
        sash(s*1.73,-.143,1.33,1.24,1.28,fire)
        sash(s*1.73,-.143,(h+2.61)/2,1.08,h-2.96,fire)
        if k in [0,2]:rod((s*.89,-.24,2.61),(s*2.58,-.24,h),.074,.076,wood)
        for j in range(3):
            box((s*1.74,-.46,.59+.08*j),(1.52,.43,.076),choice([wood,bronze]))
        for j in range(4):tuft((s*1.74+(j-1.5)*.39,-.52,.74),r(.21,.44),11)
        for j in range(8):
            x=s*1.73+(j-3.5)*.209;c=cloth if j%2==0 else cream
            box((x,-.49,2.31),(.209,.94,.06),c,(.26,0,0))
            poly([(x-.104,-.94,2.21),(x+.104,-.94,2.21),(x+.104,-.94,2.06),(x,-.94,1.99),(x-.104,-.94,2.06)],c)
    for i in range(9):
        x=(i-4)*.148
        box((x,-.12,1.03),(.143,.25,2.09),choice([oak,wood,'633732']))
    arch(0,-.18,1.78,.77,.33,stone)
    for i in range(6):
        for s in [-1,1]:box((s*.787,-.2,i*.297+.14),(.26,.32,.285),choice(stone))
    for z in [.32,1.34,1.79]:box((0,-.26,z),(1.37,.065,.088),iron)
    bead(V((.38,-.34,1)),.094,gold)
    for i in range(2):box((0,-.33-i*.26,.06-i*.024),(1.67+i*.21,.5,.12-i*.045),stone[3])
    for j in range(10):
        for i in range(16):
            box(((i-7.5)*.368,-.49+.375*j,h+.19+j*.143),(.361,.45,.102),choice(slate if k%2==0 else ['2e5457','467073','396265'] ),(.365,0,0))
    box((1.92,2,h+1.22),(.56,.57,1.96),stone[0])
    ledge(1.92,2,h+2.14,.62,.62)
    if k==0:dial(V((0,-.35,3.48)),.66)
    elif k==1:
        for i in range(5):tuft(((i-2)*.34,-.32,2.63),.52,16)
    elif k==2:
        for j in range(8):
            a=j*pi/4
            rod((0,-.27,3.46),(.68*cos(a),-.27,3.46+.68*sin(a)),.122,.021,gold)
        bead(V((0,-.37,3.46)),.17,ice)
    else:
        for j in range(7):box(((j-3)*.203,-.25,3.17),(.197,.08,1.03),choice([wine,cream,cloth]))
    finish(name)
# Workbenches and wares
def bench():
    for x in [-1.31,1.31]:
        for y in [-.44,.44]:box((x,y,.48),(.146,.14,.96),oak)
    for j in range(5):box((0,(j-2)*.234,.96),(3.08,.231,.156),choice([bronze,wood]))
    for z in [.25,.76]:box((0,-.48,z),(2.8,.077,.12),bronze)
bench()
for i in range(12):bottle(V((r(-1.31,.38),r(-.41,.38),1.04)),r(.069,.139),choice([ice,'85bf64','813080','e96747','ddb347']))
lathe(V((.85,0,1.04)),[(0,.25,ink),(.24,.39,bronze),(.47,.34,copper),(.49,.32,gold)],12)
tuft((.85,0,1.51),.58,33)
finish('Remedies')
bench()
box((0,0,1.07),(2.24,.94,.046),cream)
for s in [-1,1]:rod((s*1.13,-.52,1.15),(s*1.13,.52,1.15),.101,.101,pale,10)
for i in range(32):
    a=tau*i/32
    box((cos(a)*.64,sin(a)*.31,1.103),(.16,.082,.015),copper,(0,0,a))
for i in range(5):rod((-.72,.34,1.12),(.32+i*.11,-.39,1.12),.009,.008,bronze)
p=V((1.16,0,1.81))
bead(p,.43,'437d98')
for i in range(13):
    a=tau*i/13
    bead(p+circle(a)*.39+Z*r(-.13,.16),.084,'899d62')
band(p,.53,.048,pale,(pi/2,.55,0))
rod(p-Z*.79,p-Z*.43,.18,.056,bronze)
finish('Chart')
for i in range(3):
    x=(i-1)*1.04
    h=2.56+.59*(i==1)
    box((x,0,h*.5),(.96,.62,h),oak)
    box((x,-.33,1.01),(.68,.086,1.49),ink)
    for z in [.08,1.69,h]:ledge(x,0,z,.97,.69)
    dial(V((x,-.4,h-.45)),.38)
    rod((x,-.41,1.68),(x,-.41,.59),.024,.03,pale)
    bead(V((x,-.42,.6)),.187,gold)
finish('Clocks')
for s in [-1,1]:
    box((s*1.18,0,1.34),(.166,.46,2.68),oak)
    box((s*1.18,0,.1),(.35,1.38,.2),wood)
for z in [.47,1.09,2.41]:rod((-1.41,0,z),(1.41,0,z),.114,.114,bronze,10)
for i in range(28):
    x=(i-13.5)*.074
    rod((x,0,2.47),(x,-.41,1),.014,.014,cream,4)
    for j in range(10):
        col=gold if (i+j)%7==0 or (i-j)%7==0 else ('a92948' if i%7 else 'fead54')
        box((x,-.423,1.04+j*.094),(.074,.063,.094),col)
    rod((x,-.42,1),(x,-.42,.83+r(-.08,.08)),.017,.013,pale)
finish('Loom')
for i,obj in enumerate(bpy.context.scene.objects):obj.location=(i%4*7,i//4*7,0)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Lanes.blend'))
for obj in bpy.context.scene.objects:obj.location=(0,0,0)
bpy.ops.export_scene.gltf(filepath=str(out/'Lanes.glb'),export_format='GLB',export_vertex_color='ACTIVE',export_materials='NONE')
