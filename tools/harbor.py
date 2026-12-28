"""Porto de Cinzas. Local Z is up and -Y faces the player."""
from pathlib import Path
exec(Path('tools/vista.py').read_text(encoding='utf8').split('# Jettied')[0])
random.seed(560)
copper='448581';cream='ffdfa0';wine='aa3140';rope='c59360'
# Tapered clinker hull, rigging and curved sails
def hull(t,h):
    return V((3.95*t,(.17+.95*(1-t*t))*h,.55*t*t))
for side in [-1,1]:
    for j in range(12):
        a=j/6-1;b=a+1/6
        for k in range(7):
            def v(t,n):return hull(t,side*(.33+.107*n))+Z*(n*.19-.68)
            poly([v(a,k),v(b,k),v(b,k+1),v(a,k+1)],choice([oak,wood,'603930']) if k<6 else gold)
        poly([v(a,7),v(b,7),hull(b,0)+Z*.65,hull(a,0)+Z*.65],bronze)
        if j%2:bead(hull(a,side*1.06)+Z*.19,.097,fire)
    rod((3.87*side,0,1.15),(.05,0,5.43),.022,.019,rope)
    rod((2.83*side,-.59,.9),(0,0,4.23),.021,.015,rope)
for t in [-1,1]:rod((3.9*t,0,.16),(3.9*t,0,1.52),.19,.07,bronze)
rod((0,0,.57),(0,0,5.94),.128,.051,oak)
for h,w in [(1.52,2.1),(3.89,1.83),(5.36,1.38)]:
    rod((-w,0,h),(w,0,h),.066,.065,wood)
for z,h,w in [(1.52,2.32,1.76),(3.99,1.32,1.29)]:
    for j in range(12):
        for i in range(8):
            def sail(u,t):return V(((u-6)*w/6*(1.09-.12*t),-.11-.72*sin(t*pi),z+t*h-.12*sin(u*pi/12)))
            poly([sail(j,i/8),sail(j+1,i/8),sail(j+1,(i+1)/8),sail(j,(i+1)/8)],wine if j in [0,1,5,6,10,11] else cream)
poly([(0,0,5.95),(1.67,0,5.81),(0,0,5.55)],wine,[0,1,0])
finish('Cutter')
# Beacon tower
lathe(V(),[(0,1.38,ink),(.44,1.26,stone[0]),(1.9,1.03,stone[3]),(2.79,.94,wine),(4.13,.82,stone[3]),(4.27,1.25,bronze),(4.42,1.25,iron),(4.51,.71,gold),(5.72,.71,fire),(5.87,1.03,ink),(6.94,.06,copper)],12)
for i in range(12):
    d=circle(i*tau/12)
    rod(d*.75+Z*4.45,d*.75+Z*5.76,.068,.064,iron)
    rod(d*1.17+Z*4.41,d*1.17+Z*5,.039,.033,bronze)
for z in [.36,1.88,2.79,4.42,5]:
    a=1.18 if z>=4 else 1.33-z*.129
    lathe(V((0,0,z)),[(0,a,ink),(.058,a,gold)],12)
sash(0,-1.08,1.12,.53,.72,fire)
sash(0,-.86,3.41,.42,.57,fire)
bead(Z*6.94,.131,gold)
finish('Beacon')
# Cargo crate with braces and nail heads
def cargo(p,w):
    box(p,(w,w,w),wood)
    for side in [-1,1]:
        for k in [-1,1]:
            box(p+V((k*.438*w,side*.502*w,0)),(.107*w,.08*w,w),oak)
            box(p+V((0,side*.502*w,k*.432*w)),(w,.09*w,.116*w),oak)
            box(p+V((k*.44*w,0,side*.502*w)),(.09*w,w,.06*w),bronze)
        box(p+Y*side*.52*w,(.105*w,.06*w,w*1.15),bronze,(0,.78,0))
cargo(Z*.48,.96)
finish('Freight')
for j in range(4):cargo(V(((j%2-.5)*.85,0,.41+(j//2)*.84)),.8)
rod((0,.05,0),(0,.05,4.25),.215,.146,oak)
rod((0,0,1.2),(2.85,0,4.17),.144,.105,wood)
rod((-.84,0,3.8),(3.23,0,4.25),.147,.12,bronze)
for x,z in [(0,4.06),(3,4.2)]:
    rod((x,-.21,z),(x,.21,z),.29,.29,iron,12)
    bead(V((x,-.24,z)),.103,gold)
for side in [-1,1]:
    rod((3,side*.18,4.2),(3,side*.18,2.48),.027,.027,rope)
    for x in [2.5,3.5]:rod((3,side*.18,2.48),(x,side*.47,1.88),.022,.022,rope)
cargo(V((3,0,1.44)),1)
finish('Derrick')
# Planked jetty with tarred pilings, mooring lines and oil lamps
for i in range(22):
    box((0,(i-10.5)*.36,-.127),(r(4.09,4.22),.355,.252),choice([bronze,wood,'895037','965e48']))
    for side in [-1,1]:box((side*1.72,(i-10.5)*.36,.003),(.055,.055,.013),iron)
for side in [-1,1]:
    for j in range(5):
        p=V((side*1.96,j*1.88-3.76,0))
        rod(p-Z*1.41,p+Z*.59,.163,.13,oak,9)
        for z in [.27,.35,.54]:rod(p+Z*z,p+Z*(z+.043),.15,.15,rope,9)
        if j in [0,4]:bead(p+Z*.716,.134,fire)
        if j<4:
            for k in range(6):
                def line(t):return p+Y*t*1.88+Z*(.44-.25*sin(pi*t))
                rod(line(k/6),line((k+1)/6),.028,.028,rope,4)
finish('Jetty')
# Triangular festival garland
for side in [-1,1]:
    x=side*3.5
    rod((x,0,0),(x,0,4.02),.1,.067,bronze)
    bead(V((x,0,4.02)),.134,fire)
for i in range(19):
    def cable(k):return V((-3.5+7*k/19,0,3.98-.82*sin(k*pi/19)))
    a=cable(i);b=cable(i+1)
    rod(a,b,.019,.019,rope,4)
    poly([a,b,(a+b)*.5-Z*r(.35,.61)],choice([wine,copper,gold,cream]),[0,0,1.36])
finish('Pennants')
for i,obj in enumerate(bpy.context.scene.objects):obj.location=(i%3*10,i//3*10,0)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Harbor.blend'))
for obj in bpy.context.scene.objects:obj.location=(0,0,0)
bpy.ops.export_scene.gltf(filepath=str(out/'Harbor.glb'),export_format='GLB',export_vertex_color='ACTIVE',export_materials='NONE')
