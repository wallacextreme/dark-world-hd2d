"""Blender background build. Coordinates in metres, front toward -Y."""
from pathlib import Path
exec(Path('tools/valenfort.py').read_text(encoding='utf8').split('# Gallery with')[0])
random.seed(843)
Z=V((0,0,1));X=V((1,0,0));Y=V((0,1,0))
ink='202139'; bronze='9c6139'; pale='e9c886'; fire='ffb054'; ice='6cfcfe'
def circle(a):return V((cos(a),sin(a),0))
def band(p,R,t,c,tilt=(0,0,0),n=24):
    M=Euler(tilt).to_matrix()
    for j in range(n):
        a=tau*j/n; u=M@circle(a);v=M@circle(a+tau/n)
        poly([p+u*(R-t),p+v*(R-t),p+v*R,p+u*R],c)
def lathe(p,profile,n=10):
    for (h,a,_),(z,b,c) in zip(profile,profile[1:]):
        for i in range(n):
            s=circle(i*tau/n);t=circle((i+1)*tau/n)
            poly([p+s*a+Z*h,p+t*a+Z*h,p+t*b+Z*z,p+s*b+Z*z],c)
def bead(p,radius,c):
    lathe(p,[(-radius,.001,c),(-radius*.42,radius*.87,c),(radius*.42,radius,c),(radius,.001,c)],6)
# A hillside roofline broken by chimneys, spires and recessed, lit bays.
for i in range(7):
    x=(i-3)*2.32;y=r(-.65,.7);h=r(3.75,6.5)
    box((x,y,h/2),(2.2,1.9,h),choice(['403956','3b4366','453958']))
    for j in range(3):
        for k in range(3):
            a=x+(j-1)*.57; z=h-.67-k*1.17
            box((a,y-1,z),(.32,.089,.69),ink)
            if random.random()>.39:
                for dx in [-.071,.071]:box((a+dx,y-1.053,z),(.109,.021,.46),fire)
    for j in range(3):box((x,y,h-.081-1.18*j),(2.29,2.04,.097),ink)
    lathe(V((x,y,h)),[(0,1.63,ink),(r(1.1,2.92),.163,'273252'),(3.09,.02,bronze)],6)
    box((x+.72,y,h+.63),(.26,.32,1.72),'353451')
finish('Roofline')
# Market with scalloped striped cloth, three produce crates and hanging lanterns.
for s in [-1,1]:
    for y in [-.43,.39]:
        box((s*1.19,y,1.05),(.076,.078,2.11),oak)
        box((s*1.19,y,1.96),(.136,.13,.093),gold)
    rod((s*1.18,.31,1.84),(s*1.18,-.81,2.04),.06,.06,wood)
    bead(V((s*1.16,-.53,1.62)),.126,fire)
    rod((s*1.16,-.53,1.73),(s*1.16,-.53,2.11),.016,.016,iron)
for j in range(13):
    x=(j-6)*.218;c='a73442' if j%2==0 else 'f0c079'
    for k in range(6):
        y=.58-k*.243;u=y-.243
        def row(a):return [V((x+dx,a,2.06+.34*cos((a-.13)*1.78))) for dx in [-.109,.109]]
        poly(row(y)+row(u)[::-1],c)
    a,b=row(u)
    poly([a,b,b-Z*.17,(a+b)/2-Z*.24,a-Z*.17],c)
for j in range(5):box((0,0,.1+j*.137),(2.49,.99,.128),choice([wood,oak,bronze]))
for j in range(3):
    x=(j-1)*.785
    for d in [-1,1]:box((x,.42*d,.79),(.746,.062,.22),wood)
    for k in range(18):
        p=V((x+((k%4)-1.5)*.16,-.28+((k//4)%4)*.174,.88+r(0,.158)))
        bead(p,.101,choice([['d3442a','892e2e'],['9bb849','63783b'],['ffad32','dc6433']][j]))
finish('Market')
# Star chart and cast brass orrery, pivot at centre, locally animated in Godot.
for j in range(4):
    tilt=(.89+j*.24,j*.37,j*1.12)
    band(V(),.66+j*.097,.038,choice([gold,pale,bronze]),tilt,40)
    M=Euler(tilt).to_matrix()
    for k in range(12):
        p=M@circle(k*tau/12)*(.65+j*.097)
        bead(p,.069 if k%3==0 else .028,fire if (k+j)%4==0 else gold)
bead(V(),.28,ice)
band(V(),.385,.017,gold,(pi/2,0,0))
finish('Orrery')
lathe(V(),[(0,.55,iron),(.1,.55,bronze),(.162,.34,gold),(.3,.24,ink),(.8,.114,bronze),(.885,.36,bronze),(.92,.36,pale),(.93,.002,oak)])
finish('Plinth')
# Still life for counters and side tables.
for i in range(4):
    h=.036+i*.079
    box((-.29,0,h),(.397,.32,.075),'c8a879',(0,0,.062*i))
    box((-.29,0,h+.034),(.429,.346,.026),choice(['623047','322d49','395855']),(0,0,.062*i))
for x,y,h in [(.08,0,.39),(.263,.1,.53),(.345,-.106,.231)]:
    lathe(V((x,y,0)),[(0,.109,gold),(.045,.114,bronze),(.079,.065,gold),(h,.058,'f6d99a'),(h+.04,.024,oak),(h+.092,.044,fire),(h+.19,.003,fire)],7)
finish('Candles')
# Hammer and tongs rack. Axe heads and hilts have individual bevel profiles.
for h in [.32,1.12]:box((0,0,h),(1.75,.143,.117),oak)
for j in range(5):
    x=(j-2)*.34;h=.11*r(0,2)
    rod((x,-.13,h),(x,-.13,1.23+h),.038,.042,wood)
    for z in [.14,1.08]:box((x,-.135,h+z),(.102,.105,.063),gold)
    if j%2==0:
        box((x,-.13,h+1.22),(.293,.169,.19),'69758a')
        box((x,-.227,h+1.22),(.217,.024,.12),'adbacb')
    else:
        for sign in (-1,1):
            rod((x,-.13,.98),(x+sign*.116,-.13,1.36),.042,.031,'b8bdc6',5)
finish('Tools')
# Mossy outcrop with stratified faces and shadows at the base.
for i in range(10):
    p=V((r(-1.11,1.11),r(-.44,.44),-.09)); rad=r(.22,.59);h=r(.18,.78)
    rocks=['374256','535769','645e64','484956']
    lathe(p,[(0,rad,ink),(.7*h,.91*rad,choice(rocks)),(h,.56*rad,choice(rocks)),(h+.026,.51*rad,'4c623e'),(h+.075,.012,'567448')],7)
    for j in range(12):
        a=j*2.4;q=p+circle(a)*rad*.44+Z*h; b=circle(a+pi/2)*.042
        poly([q-b,q+b,q+circle(a)*.109+Z*r(.1,.307)],choice(['59824a','779543','86a863']),[0,0,.82])
finish('Outcrop')
# Wind-bent panicles and scattered copper leaves.
for i in range(17):
    p=V((r(-1.17,1.17),r(-.38,.38),0)); a=r(0,tau); d=circle(a); side=circle(a+pi/2)
    q=p+d*.11+Z*r(.21,.61)
    poly([p-X*.012,p+X*.012,q+X*.01,q-X*.01],'607744',[0,0,.51,.51])
    for j in range(6):
        u=q+Z*.038*j; v=u+Z*.081+side*.052*(-1)**j
        poly([u-side*.027,v+Z*.03,v+side*.032,u+side*.031],choice(['f4e391','d8844a','ffad72']),.52+.038*j)
finish('Flax')
for i in range(43):
    p=V((r(-1.65,1.65),r(-.68,.68),r(.008,.019)));d=circle(i*2.4)*r(.049,.119);w=V((-d.y,d.x,0))*.39
    poly([p-d,p+w,p+d*1.19,p-w+Z*.016],choice(['bb7135','ae4727','bc9e57','866237','ead886']))
finish('LeafFall')
# A fluted marble fan, raised sunburst and sculpted bronze laurel.
for s in [-1,1]:
    for j in range(9):
        a=j*.15+.093
        p=V((s*sin(a),0,cos(a))); w=V((cos(a),0,-s*sin(a)))*.117
        poly([p*.44,p*1.36-w,p*1.64,p*1.36+w],choice([bronze,gold,pale]))
    for j in range(12):
        a=j*.202
        p=V((s*1.58*sin(a),-.161,-1.07*cos(a)))
        d=V((s*cos(a),0,sin(a)))
        for t in [-1,1]:
            q=p+d*.263+V((-s*sin(a),0,cos(a)))*.184*t
            poly([p,p.lerp(q,.46)+Z*.085,q,p.lerp(q,.43)-Z*.091],choice([bronze,gold]))
band(V(),.65,.11,gold,(pi/2,0,0))
bead(V(),.457,fire)
finish('Laurel')
# Cavern shelves with glowing gills, leaning caps and root tendrils.
for i in range(9):
    p=V((r(-.67,.67),r(-.41,.36),0));h=r(.42,1.58);w=r(.18,.39)
    q=p+V((r(-.11,.11),0,h))
    rod(p,q,.078,.043,'796294',6)
    lathe(q,[(-.081,.047,ink),(0,w,ice),(.066,w*1.02,'4385b4'),(.184,.68*w,'364280'),(.247,.029,'7c67aa')],9)
    for j in range(5):
        bead(q+circle(1.26*j)*w*.68+Z*.18,.024,ice)
finish('Mycelium')
# Inlaid compass, eight tapered points with alternating stones.
for j in range(8):
    d=circle(j*pi/4); u=circle(j*pi/4+pi/2)
    for s in [-1,1]:
        poly([d*.17,d*.4+u*.124*s,d*(.97 if j%2==0 else .65)],pale if s==1 else bronze)
for j in range(48):
    d=circle(j*tau/48)
    box(d*.795,(.132 if j%6==0 else .077,.021,.004),gold,(0,0,j*tau/48))
for rad in [.19,.72,.878,1.006]:band(V(),rad,.018,bronze,n=48)
finish('Compass')
for i,obj in enumerate(bpy.context.scene.objects):obj.location=(i%4*6,i//4*5,1.1 if obj.name=='Orrery' else 0)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Artisan.blend'))
for obj in bpy.context.scene.objects:obj.location=(0,0,0)
bpy.ops.export_scene.gltf(filepath=str(out/'Artisan.glb'),export_format='GLB',export_vertex_color='ACTIVE',export_materials='NONE')
