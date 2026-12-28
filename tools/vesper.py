"""Blender detail pass: stone arcades, guild and quayside."""
from pathlib import Path
exec(Path('tools/filigree.py').read_text(encoding='utf8').split('for j in range(4):\n    x=(j-1.5)')[0])
random.seed(284)
sand=['9b8072','796967','b8a18a','8f7761','89776c']
def curve(x,y,z,radius,c,w):
    line([V((x+cos(i*pi/18)*radius,y,z+sin(i*pi/18)*radius)) for i in range(19)],w,c)
# Dark recessed shop bays. Projecting limestone jambs and leaded panes.
for side in [-1,1]:
    x=side*1.53
    box((x,.19,1.08),(1.49,.41,2.15),'352b37')
    for j in range(4):
        for i in range(3):
            box((x+(i-1)*.334,-.059,.61+j*.321),(.298,.036,.29),choice(['d7864e','bd6344','ffb054','e98a54']))
    for s in [-1,1]:
        for j in range(7):
            box((x+s*.644,-.055,.128+j*.256),(.215,.285,.243),choice(sand))
        box((x+s*.57,-.194,.994),(.061,.061,1.68),wood)
    for z in [.21,.4,1.78]:box((x,-.142,z),(1.48,.29,.097),bronze)
    curve(x,-.154,1.67,.608,oak,.093)
    curve(x,-.231,1.67,.615,gold,.021)
    for j in range(6):
        pos=V((x+r(-.46,.46),-.296,.443))
        h=r(.17,.44)
        lathe(pos,[(0,.076,ink),(h*.67,.08,choice([copper,bronze,wine])),(h*.77,.037,wood),(h,.044,gold)],7)
    for j in range(4):
        d=side*(2.47+.09*cos(j))
        box((d,0,.22+j*.42),(.301,.297,.39),choice(sand))
    for j in range(7):
        box((side*.664,-.116,j*.278+.14),(.195,.237,.266),choice(sand))
curve(0,-.112,1.74,.713,bronze,.095)
curve(0,-.193,1.74,.702,gilt,.027)
for i in range(14):
    box(((i-6.5)*.388,-.09,2.41),(.267,.34,.135),choice([wood,oak,bronze]))
finish('ApothecaryBay')
# Dormer and recessed roof edging
box((0,.29,.38),(.94,.66,.76),oak)
sash(0,-.073,.411,.55,.59,fire)
poly([(-.52,-.09,.73),(.52,-.09,.73),(0,-.09,1.23)],wood)
for side in [-1,1]:
    for j in range(4):
        box((side*(.53-.15*j),.22,.762+j*.142),(.261,1,.066),choice(slate),(0,side*.75,0))
    rod((0,-.31,1.29),(.64*side,-.31,.68),.066,.063,bronze)
ledge(0,-.07,.015,1.,.56)
finish('Skylight')
# Reticulated guild entrance
for i in range(2):
    x=(i-.5)*.69
    box((x,0,.93),(.674,.17,1.86),'542c25')
    for k in range(3):
        box((x,-.09,.35+k*.56),(.54,.09,.46),wood)
        box((x,-.156,.35+k*.56),(.46,.04,.39),oak)
    for j in range(4):
        box((x,-.204,.17+j*.52),(.66,.046,.058),bronze)
        for s in [-1,1]:bead(V((x+s*.25,-.245,.17+j*.52)),.037,gilt)
    bead(V((x*.39,-.25,.91)),.067,gold)
for s in [-1,1]:
    x=.897*s
    lathe(X*x,[(0,.21,ink),(.23,.21,gold),(.34,.13,bronze),(1.69,.133,stone[3]),(1.79,.19,gold),(1.92,.21,bronze)],8)
    for k in range(7):
        a=pi/14*(k+.5)
        box((s*.895*cos(a),0,1.84+.895*sin(a)),(.226,.31,.183),choice(sand),(0,-s*a,0))
curve(0,-.19,1.84,.807,gilt,.036)
for k in range(12):
    a=k*pi/12;b=(k+1)*pi/12
    poly([(0,-.115,1.84),(.77*cos(a),-.115,1.84+.77*sin(a)),(.77*cos(b),-.115,1.84+.77*sin(b))],fire if k%2 else 'a8602e')
band(V((0,-.217,1.24)),.295,.038,gilt,(pi/2,0,0))
for k in range(8):
    a=k*pi/4
    poly([(0,-.241,1.24),(.32*cos(a),-.241,1.24+.32*sin(a)),(.125*cos(a+.56),-.241,1.24+.125*sin(a+.56))],gold)
finish('GuildPortal')
# Rose clusters and climbing runners on an arch
for j in range(37):
    t=j/36*(4.92+pi*.85)
    a=max(0,min(pi,(t-2.46)/.85))
    p=V((.85*cos(a),-.15,2.46+.85*sin(a)-max(0,2.46-t,t-2.46-pi*.85)))
    leaves(p,.283)
    if j%2==0:
        for k in range(3):rose(p+V((r(-.135,.135),-.22,r(-.1,.13))),r(.087,.158))
    if j:rod(prev,p,.044,.044,'365038')
    prev=p
finish('Climber')
for j in range(21):
    x=r(-1.32,1.32)
    h=r(.29,1.5)
    leaves(V((x,0,.02)),.38)
    for k in range(7):
        p=V((x+.063*cos(k),-.12,-h*k/7))
        if k<4:leaves(p,.154)
        else:
            for t in range(3):
                a=t*2.1+k
                q=p+circle(a)*.063
                w=.146-.011*k
                poly([q-X*w,q-Z*w*1.91,q+X*w,q+Z*w*.51],choice(['7367bf','9576e7','d299ef','ad78d0']),.43)
finish('Wisteria')
# Windowed sea wall and piers, negative space beneath the pilasters
for j in range(7):
    for k in range(4):
        box(((j-3)*.61,0,.22+k*.44),(.604,.59,.43),choice(slate))
for i in range(3):
    x=(i-1)*1.36
    sash(x,-.37,.82,.59,.71,fire if i!=0 else '884932')
    curve(x,-.43,1.16,.43,bronze,.064)
    ledge(x,-.39,.28,.92,.39)
for side in [-1,1]:
    box((side*2.12,-.23,.89),(.23,.73,1.78),stone[0])
    for j in range(6):box((side*2.12,-.61,.16+.29*j),(.29,.16,.274),choice(stone))
ledge(0,0,1.76,4.22,.86)
finish('QuayVault')
for i in range(6):
    x=3.03*(i-2.5);h=r(4.1,8.4)
    box((x,0,h/2),(2.87,2.51,h),choice(['383555','4d425b','363756']))
    for j in range(3):
        for k in range(3):
            x1=x+(k-1)*.766
            sash(x1,-1.29,h-.69-j*1.43,.38,.73,fire if r(0,1)>.59 else '332b44')
        box((x,-1.28,h-1.24-j*1.43),(2.94,.22,.17),oak)
    for side in [-1,1]:
        box((x+side*.825,0,h+1.27),(3.35,3.2,.16),choice(slate),(0,side*1.03,0))
        rod((x,-1.52,h+2.68),(x+side*1.66,-1.52,h-.14),.09,.09,ink)
    poly([(x-1.55,-1.27,h),(x+1.55,-1.27,h),(x,-1.27,h+2.61)],'37314e')
    sash(x,-1.38,h+.73,.52,.74,fire)
    rod((x,0,h+2.47),(x,0,h+3.42),.098,.012,bronze)
finish('OldQuay')
# Moss and reeds catching the light along the waterside
for j in range(38):
    x=(j-18.5)*.066
    p=V((x,r(-.22,.22),0))
    leaves(p,.233)
    for k in range(7):
        q=p+V((r(-.17,.17),r(-.16,.16),r(.146,.49)))
        poly([p-X*.037,q,p+X*.037],choice(greens),[0,.68,0])
    if j%6==1:rose(p+Z*.26,.116)
    if j%4==2:
        for k in range(4):leaves(p-Y*.24-Z*.104*k,.173)
finish('ReedBank')
# Embroidered countercloth and brass-bound produce boxes
for j in range(3):
    x=(j-1)*.795
    for k in [-1,1]:
        box((x+k*.366,0,.447),(.069,.084,.811),bronze)
        box((x,-.037,.446+k*.362),(.761,.077,.061),gold)
    if j!=1:
        for n in range(5):
            p=V((x+(n-2)*.133,-.072,.4))
            box(p,(.125,.083,.568),choice([oak,'58312a','88563a']))
        for z in [.18,.63]:box((x,-.132,z),(.729,.072,.057),bronze)
    else:
        box((x,-.109,.467),(.986,.095,.805),blue)
        for k in range(13):
            p=V((x+(k-6)*.074,-.164,.105))
            rod(p,p-Z*.088,.017,.032,gilt)
        for k in [-1,1]:
            box((x+k*.433,-.172,.456),(.028,.034,.78),gold)
            box((x,-.173,.456+k*.337),(.95,.031,.026),gold)
        for k in range(8):
            a=pi*k/4
            p=V((x,-.177,.455))
            u=(X*cos(a)+Z*sin(a))*(.31 if k%2==0 else .204)
            v=(X*sin(a)-Z*cos(a))*.054
            poly([p,p+u*.38+v,p+u,p+u*.38-v],gilt)
for k in [-1,1]:
    for n in range(5):
        p=V((k*1.16,-.041,1.09+n*.129))
        leaves(p,.179)
        if n%2:rose(p-Y*.14,.093)
finish('Counter')
# Distant bridge silhouetted between houses
for i in range(5):
    x=(i-2)*3.64
    box((x,0,3.58),(3.68,.91,.46),'3f415b')
    for side in [-1,1]:
        box((x+side*1.69,0,1.65),(.454,.81,3.37),'414258')
    for j in range(14):
        a=(j+.5)*pi/14
        box((x+1.67*cos(a),0,1.87+1.67*sin(a)),(.4,.93,.391),choice(slate),(0,-a,0))
    for j in range(6):box((x+(j-2.5)*.586,0,3.97),(.28,.45,.48),slate[2])
    if i%2==0:bead(V((x,0,4.27)),.112,fire)
finish('Viaduct')
# Framing the outer edge of the wharf
for side in [-1,1]:
    rod((side*1.22,0,-.63),(side*1.22,0,.74),.152,.131,oak,9)
    for k in range(5):
        line([circle(n*pi/6)*.148+X*side*1.22+Z*(.43+k*.058) for n in range(13)],.032,rope)
for j in range(16):
    p=V(((j-7.5)*.151,0,.61-.55*sin(j*pi/15)))
    if j:rod(q,p,.027,.027,rope)
    if j%3==1:bead(p,.078,gold)
    q=p
finish('Hawser')
for i,obj in enumerate(bpy.context.scene.objects):obj.location=(i%4*10,i//4*10,0)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Vesper.blend'))
for obj in bpy.context.scene.objects:obj.location=(0,0,0)
bpy.ops.export_scene.gltf(filepath=str(out/'Vesper.glb'),export_format='GLB',export_vertex_color='ACTIVE',export_materials='NONE')
