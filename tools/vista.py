"""Build reusable vista modules in Blender. Front is -Y."""
from pathlib import Path
exec(Path('tools/artisan.py').read_text(encoding='utf8').split('# A hillside')[0])
random.seed(314)
stone=['85776c','6c6871','918480','aea18c','777182']
slate=['314366','37395c','3f5075','293957']
def ledge(x,y,z,w,d):
    for k,c in enumerate([ink,bronze,pale]):
        box((x,y,z+k*.075),(w+k*.086,d+k*.08,.078),c)
def arch(x,y,z,radius,d,colors):
    for i in range(15):
        a=(i+.5)*pi/15
        box((x+radius*cos(a),y,z+radius*sin(a)),(.37 if i==7 else .27,d+r(0,.05),radius*.204),choice(colors),(0,-a,0))
def sash(x,y,z,w,h,c):
    box((x,y,z),(w+.12,.16,h+.12),oak)
    box((x,y-.095,z),(w,.05,h),c)
    for j in [-1,0,1]:
        box((x+w*j/2,y-.14,z),(.054,.08,h+.07),ink)
    for j in [-1,0,1]:
        box((x,y-.14,z+h*j/2),(w,.09,.056),ink)
# Jettied timber bay, shingled gable and window boxes
box((0,0,1.82),(3.32,2.13,3.64),'bd926c')
for level in [0,1]:
    for j in range(3):
        x=(j-1)*1.04
        sash(x,-1.13,1.03+level*1.67,.65,.95,choice([fire,fire,'854443']))
        if level:tuft((x,-1.54,2.13),.37,16)
    ledge(0,-.15,level*1.67+.17,3.39,2.51)
    for x in [-1.58,-.52,.52,1.58]:
        box((x,-1.14,level*1.67+1.04),(.118,.21,1.65),oak)
for s in [-1,1]:
    for i in range(10):
        for j in range(9):
            box((s*(1.91-.19*i),-1.32+.33*j,3.57+.19*i),(.321,.32,.086),choice(slate),(0,s*.78,0))
    rod((0,-1.52,5.41),(s*1.91,-1.52,3.51),.105,.105,bronze)
poly([(-1.8,-1.1,3.57),(1.8,-1.1,3.57),(0,-1.1,5.38)],wood)
sash(0,-1.24,4.2,.62,.66,fire)
finish('Gable')
# Open bell chamber
box((0,0,2.5),(2.35,2.35,5),ink)
for i in range(13):
    for j in range(4):
        box(((j-1.5)*.6,-1.18,i*.38+.19),(.582,.15,.365),choice(stone))
for x in [-1,1]:
    for y in [-1,1]:box((x,y,6),(.27,.27,2.27),bronze)
arch(0,-1,6,.98,.3,stone)
for z in [2.53,4.87,7.11]:ledge(0,0,z,2.6,2.6)
lathe(V((0,0,5.42)),[(0,.74,gold),(.14,.68,gold),(.46,.45,bronze),(1.03,.31,gold),(1.26,.05,bronze)])
bead(V((0,0,5.35)),.16,fire)
lathe(V((0,0,7.28)),[(0,1.94,ink),(.6,1.23,'347072'),(2.8,.08,'355470'),(3.4,.001,gold)],8)
finish('Belfry')
# Viaduct with alternating voussoirs and draped greenery
for x in [-2.12,2.12]:
    for j in range(8):
        box((x,0,.215+j*.43),(.76+r(0,.08),1,.412),choice(stone))
    ledge(x,0,3.32,1.04,1.13)
arch(0,0,3.16,2.11,1.01,stone)
ledge(0,0,5.4,4.24,1.29)
for i in range(12):
    x=r(-2,2)
    tuft((x,-.61,5.54),r(.28,.61),9)
    for j in range(int(r(2,14))):
        box((x+.07*sin(j),-.77,5.5-.122*j),(.12,.05,.158),choice(greens),(0,r(-.8,.8),0))
finish('Aqueduct')
for i in range(12):
    x=(i-5.5)*1.02;y=r(-1.3,1.3);h=r(4.6,9.2)
    rod((x,y,0),(x,y,h),.19,.05,'403042')
    for j in range(6):
        z=h*(.19+j*.123)
        rad=(h-z)*.28
        for k in range(12):
            a=k*tau/12+j
            p=V((x,y,z))
            poly([p+circle(a-.41)*rad*.8,p+circle(a)*rad-Z*r(.2,.7),p+circle(a+.41)*rad*.8,p+Z*rad*1.72],choice(['133340','1d4a52','234d57','1e354b','315c60']))
finish('FirRidge')
# Oak cask pyramid
for j in range(3):
    for i in range(3-j):
        p=V(((i-1+.5*j)*.71,0,.35+j*.618))
        for k in range(14):
            a=k*tau/14
            box(p+V((.32*cos(a),0,.32*sin(a))),(.15,.82,.063),choice([wood,oak,bronze]),(0,pi/2-a,0))
        rod(p+Y*.36,p-Y*.38,.31,.31,oak,14)
        for z in [-.33,.26]:rod(p+Y*z,p+Y*(z+.054),.366,.366,iron,14)
        rod(p-Y*.38,p-Y*.42,.054,.054,gold)
finish('Cellar')
# Tall cabinet with gilt tooling on the spines
box((0,0,1.63),(1.68,.33,3.26),ink)
for j in range(6):
    z=.12+j*.52
    box((0,-.21,z),(1.82,.46,.078),oak)
    for i in range(12):
        h=r(.27,.451);x=(i-5.5)*.133
        box((x,-.235,z+.04+h/2),(.12,.29,h),choice(['c67848','487271','8e3046','554672','326388']))
        for t in [.23,.86]:box((x,-.389,z+.04+h*t),(.093,.021,.019),gold)
for x in [-.87,.87]:box((x,-.22,1.64),(.135,.42,3.28),bronze)
ledge(0,0,3.27,1.91,.84)
finish('Folio')
for j in range(6):
    w=2.56-j*.29
    box((0,0,j*.197),(w,1.22-j*.103,.198),choice(['37374b','424151','535062']))
    box((0,-.61+j*.051,j*.197),(w+.02,.067,.042),bronze)
    for x in [-.41,0,.41]:bead(V((w*x,-.67+j*.051,j*.197)),.045,gold)
box((0,0,1.84),(.89,.75,1.83),iron)
finish('Hood')
# Fan vault of basalt shards
for i in range(13):
    p=V((r(-.96,.96),r(-.45,.45),-.29))
    h=r(1.15,3.48);d=r(.17,.47)
    q=p+Z*h+X*(p.x*.31)
    for j in range(6):
        a=circle(j*tau/6)*d;b=circle((j+1)*tau/6)*d
        poly([p+a,p+b,q+b,q+a],choice(['283553','3c4972','314666','475782']))
        poly([q+a,q+b,q+Z*d*1.4],choice(['547592','435372','7284af']))
        if random.random()<.15:poly([q+a,q+a*.94+b*.06,p+a],ice)
finish('Basalt')
# Monumental recess with fluted columns and stained lancet
for s in [-1,1]:
    x=.83*s
    for j in range(9):
        a=tau*j/9
        rod((x+.173*cos(a),.173*sin(a),.31),(x+.173*cos(a),.173*sin(a),2.61),.065,.058,choice(stone))
    for z in [.04,.25,2.49]:ledge(x,0,z,.49,.5)
arch(0,0,2.66,.83,.39,stone)
for j in range(7):
    h=2.29-.16*abs(j-3)
    box(((j-3)*.15,.071,.62+h/2),(.126,.07,h),choice(['348994','6c527a','32709e',fire]))
for z in [.54,1.18,2.56]:box((0,0,z),(1.33,.12,.074),gold)
finish('Lancet')
# Coliseum limestone seating
for i in range(7):
    for j in range(6):
        box(((j-2.5)*.69,i*.54,.164+i*.327),(.677,.57,.317),choice(stone))
    box((0,i*.54-.28,i*.327+.285),(4.13,.09,.071),bronze)
    if i%2:
        for x in [-1.38,.69]:box((x,i*.54,i*.327+.335),(.64,.53,.035),'922f3e')
finish('Tribune')
for i,obj in enumerate(bpy.context.scene.objects):obj.location=(i%4*10,i//4*7,0)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Vista.blend'))
for obj in bpy.context.scene.objects:obj.location=(0,0,0)
bpy.ops.export_scene.gltf(filepath=str(out/'Vista.glb'),export_format='GLB',export_vertex_color='ACTIVE',export_materials='NONE')
