"""Original decorative kit for the three nocturnal town views. Blender 5.3."""
from pathlib import Path
exec(Path('tools/filigree.py').read_text(encoding='utf8').split('for j in range(4):\n    x=(j-1.5)')[0])
random.seed(890)
# Each bough has a dark leaf mass and individually wind-weighted leaf sprays.
def tree(colors):
    p=V()
    for j in range(5):
        q=p+Z*.46+circle(j*2.7)*.13
        rod(p-Z*.046,q,.214-j*.026,.19-j*.026,choice([oak,'4d3029']),8)
        p=q
        if j<2:continue
        for k in range(4):
            a=j*2.31+k*pi/2
            u=circle(a)
            fork=q+u*(1.4-j*.24)+Z*.48
            rod(q,fork,.105,.067,oak)
            for s in [-1,1]:
                center=fork+circle(a+s*.65)*(.92-.125*j)+Z*r(.27,.75)
                rod(fork,center,.066,.027,wood)
                w=r(.61,.93)
                for i in range(10):
                    e=circle(i*tau/10)*w;f=circle((i+1)*tau/10)*w
                    poly([center+e*.78,center+f*.78,center+Z*w*.39],choice(colors[1:3]))
                    poly([center+f*.78,center+e*.78,center-Z*w*.31],colors[0])
                for i in range(76):
                    b=r(0,tau);d=circle(b);side=circle(b+pi/2)
                    t=r(.04,1)**.5
                    o=center+(d*t+Z*(.53-t*t*.61+r(-.16,.11)))*w
                    c=min(4,max(0,int(4.4-t*2.88+r(-1.4,1.5))))
                    for m in [-1,1]:
                        h=(d+side*m*.73-Z*r(.28,1.32))*r(.09,.22)
                        mid=o+h*.48+Z*.041
                        poly([o,mid-side*.071,o+h,mid+side*.071],colors[c],[.08,.25,.57,.25])
    for j in range(7):rod(circle(j*.89)*.65,Z*.5,.023,.143,oak)
tree(['243436','23513c','407642','82ad45','c7d854'])
finish('LimeCrown')
tree(['4e2331','862433','be3425','ed5b22','ffad34'])
finish('EmberCrown')
# Flower clumps with vertical clusters, four sizes of ground cover and curling leaves.
for j in range(22):
    p=X*r(-.98,.98)+Y*r(-.28,.28)
    leaves(p+Z*.21,.31)
    q=p+V((r(-.19,.19),r(-.19,.19),r(.29,.83)))
    rod(p,q,.017,.009,'4c832f',3)
    if j%2:rose(q,.114)
    else:
        c=choice(['fffbd2','e294ff','ffbf46','7c9df6'])
        for k in range(5):bead(q+circle(k*2.4)*.067+Z*.067*k,.066-k*.006,c)
finish('BorderFlowers')
# Cast bronze gas lamp cage with a luminous heart.
lathe(V(),[(-.59,.09,ink),(-.42,.13,bronze),(-.34,.28,ink),(-.29,.29,gilt),(.19,.37,fire),(.25,.39,bronze),(.29,.42,gilt),(.47,.18,ink),(.56,.08,gold)],8)
for j in range(8):
    u=circle(j*pi/4)
    rod(u*.29-Z*.31,u*.39+Z*.23,.024,.029,ink)
    bead(u*.41+Z*.26,.047,gold)
bead(Z*.61,.082,gilt)
finish('GasLamp')
# Deep-set window arches and paneled shop front.
for j in range(4):
    x=(j-1.5)*1.32
    for s in [-1,1]:
        box((x+s*.45,0,3.49),(.091,.14,1.06),oak)
        box((x+s*.45,0,3.79),(.15,.19,.073),bronze)
    for k in range(12):
        a=k*pi/12;b=a+pi/12
        def point(t,w):return V((x+w*cos(t),-.066,3.79+w*sin(t)))
        poly([point(a,.403),point(a,.52),point(b,.52),point(b,.403)],choice([oak,'653825',bronze]))
        rod(point(a,.425),point(b,.425),.018,.018,gold)
    box((x,-.075,3.78),(.92,.094,.054),iron)
    for k in [-1,1]:rod((x,-.1,3.77),(x+.29*k,-.1,4.08),.022,.022,oak)
    bead(V((x,-.12,4.27)),.057,gilt)
    for k in range(3):
        p=V((x+(k-1)*.275,-.17,3.15))
        leaves(p,.236)
        for s in [-1,1]:rose(p+X*s*.092-Y*.14+Z*r(.03,.16),.115)
for s in [-1,1]:
    box((s*2.76,0,3.61),(.16,.31,1.98),oak)
    for i in range(5):
        box((s*2.76,-.18,2.74+i*.4),(.225,.19,.11),stone[2])
    for i in range(9):leaves(V((s*2.72,-.2,2.59+i*.18)),.172)
finish('Fanlights')
for s in [-1,1]:
    box((s*.246,0,.842),(.481,.112,1.64),'80242b')
    for z in [.43,1.2]:
        box((s*.246,-.064,z),(.389,.05,.63),'b13a32')
        for k in [-1,1]:
            box((s*.246+k*.178,-.094,z),(.025,.03,.64),bronze)
            box((s*.246,-.094,z+k*.29),(.373,.03,.025),bronze)
    bead(V((s*.159,-.14,.97)),.061,gilt)
    band(V((s*.159,-.164,.884)),.095,.026,gilt,(pi/2,0,0),14)
    box((s*.578,0,1.02),(.122,.29,2.04),oak)
    for z in [.16,.31,1.79,1.93]:box((s*.58,0,z),(.195,.33,.077),gold)
box((0,-.16,.052),(1.47,.51,.105),stone[3])
finish('ScarletDoor')
# Fine ring of mosaic curves and inset lozenges
for w in [.69,.76,.95,.99]:band(V(),w,.011,gilt,n=96)
for k in range(48):
    a=k*tau/48;u=circle(a);v=circle(a+pi*.5)
    p=u*.855
    for s in [-1,1]:
        poly([p-u*.076,p+v*.046*s,p+u*.076,p+v*.021*s],gold if s>0 else pale)
    if k%3==0:poly([u*.64-v*.019,u*.74,u*.64+v*.019],pale)
finish('Damascene')
# Dock braces, wrapped hemp and a crate of hand-painted fish.
for s in [-1,1]:
    for j in range(5):
        box((s*.56,0,.114+j*.18),(1.09,.9,.172),choice(['90512e','734137','61301f']))
    for k in [-1,1]:
        box((s*.56+k*.47,-.49,.48),(.092,.096,.97),bronze)
        box((s*.56,-.49,.49+k*.413),(1.09,.1,.091),wood)
        for t in [-1,1]:bead(V((s*.56+k*.47,-.553,.49+t*.412)),.041,gold)
    box((s*.56,-.51,.49),(.108,.086,1.14),(wood),(0,s*.86,0))
for j in range(6):
    line([circle(i*tau/12)*.215+Z*(1.87+.062*j) for i in range(13)],.037,rope)
for s in [-1,1]:
    for j in range(4):
        q=V((s*(.27+j*.14),-.59,1.12+r(0,.47)))
        rod(Z*1.89,q,.017,.017,rope)
        bead(q,.099,gold)
finish('Tackle')
for j in range(7):
    line([circle(i*tau/16)*(.401+.013*j)+Z*(.054+j*.062) for i in range(17)],.037,choice([wood,bronze,rope]))
for j in range(7):
    q=V((r(-.26,.26),r(-.21,.21),.41+j*.024));u=circle(j*1.54)
    rod(q-u*.24,q,.02,.091,'7b99a7')
    rod(q,q+u*.23,.09,.034,'b7c6ca')
    bead(q+u*.14+Z*.066,.022,ink)
    poly([q-u*.18,q-u*.33+Z*.089,q-u*.33-Z*.085],slate[1])
finish('Catch')
# Uneven, overlapping slate courses with a fine bright lower lip.
for name,palette in [('IndigoSlate',['394c70','374769','465981','344572']),('ClaySlate',['843846','974431','773241','a8473a'])]:
    for row in range(8):
        for j in range(19):
            x=(j-9)*.337+(.084 if row%2 else -.084)
            if abs(x)>3.06:continue
            y=-2.013+row*.25
            z=4.875+row*.184+r(-.012,.012)
            w=r(.314,.331)
            c=choice(palette)
            box((x,y,z),(w,.384,.062),c,(.527,0,0))
            box((x,y-.168,z-.086),(w,.026,.035),ink,(.527,0,0))
    rod((-3.16,-2.21,4.699),(3.16,-2.21,4.699),.064,.064,bronze)
    finish(name)
# Riveted plinth and brass rings for the pennant poles.
lathe(V(),[(0,.214,ink),(.085,.221,bronze),(.15,.184,gold),(.47,.122,oak),(.53,.158,gold),(.58,.118,bronze),(3.77,.086,ink),(3.84,.15,bronze),(3.95,.126,gold)],12)
for z in [.23,1.14,2.7,3.43]:
    lathe(Z*z,[(0,.129,oak),(.033,.129,gold),(.085,.114,bronze)],12)
finish('LampStandard')
# Timber footbridge inlays and pulley bosses.
for j in range(2):
    p=Y*(-.031*j)
    rod(p,p-Y*.037,.31-.07*j,.31-.07*j,bronze if j else iron,16)
for k in range(8):
    a=k*pi/4
    bead(V((cos(a)*.19,-.084,sin(a)*.19)),.034,gilt)
bead(-Y*.089,.093,ink)
finish('Boss')
for i,obj in enumerate(bpy.context.scene.objects):obj.location=(i%4*7,i//4*6,0)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Gilded.blend'))
for obj in bpy.context.scene.objects:obj.location=(0,0,0)
bpy.ops.export_scene.gltf(filepath=str(out/'Gilded.glb'),export_format='GLB',export_vertex_color='ACTIVE',export_materials='NONE')
