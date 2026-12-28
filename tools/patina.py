"""Patina: bronze chasing, slate caps, quatrefoil tracery and dock timbers."""
from pathlib import Path
exec(Path('tools/vesper.py').read_text(encoding='utf8').split('# Dark recessed')[0])
random.seed(531)
# Flat radial enamel with hand-set bands and alternating chips.
for i in range(96):
    a=i*tau/96;b=(i+1)*tau/96
    u=circle(a);v=circle(b)
    poly([u*.777,v*.777,v*.937,u*.937],choice(['443438','453e47','372c31','43363c']))
    q=circle((a+b)*.5)
    poly([u*.947,v*.947,q*.982],choice([gold,bronze,pale]))
for i in range(32):
    a=i*tau/32
    d=circle(a);u=circle(a+pi*.5)
    p=d*.858+Z*.002
    poly([p-u*.075,p+d*.061,p+u*.075,p-d*.061],bronze)
    poly([p-u*.045+Z*.001,p+d*.036+Z*.001,p+u*.045+Z*.001,p-d*.036+Z*.001],gold if i%2 else blue)
for rad in [.225,.751,.782,.932,.994]:band(Z*.004,rad,.011,gilt,n=96)
for i in range(8):
    d=circle(i*pi/4);u=circle(i*pi/4+pi/2)
    for s in [-1,1]:
        poly([d*.095,d*.27+u*.104*s,d*(.743 if i%2==0 else .556)],choice([pale,gold]) if s==1 else '853f27')
        poly([d*.286+u*.126*s,d*.279+u*.115*s,d*(.743 if i%2==0 else .556)],ink)
finish('Enamel')
# Independent trim for the guild fanlight. Stained walnut and turned brass.
for s in [-1,1]:
    rod((s*1.23,.03,0),(0,.03,1.09),.098,.092,oak)
    rod((s*1.22,-.052,.014),(0,-.052,1.11),.037,.037,gold)
    for j in range(7):
        x=s*(1.17-.159*j)
        box((x,.13,.086+.14*j),(.274,.71,.093),choice(slate),(0,s*.725,0))
        bead(V((x,-.241,.06+.14*j)),.038,bronze)
    rod((s*.91,0,-.86),(s*.91,0,.24),.076,.116,oak)
    for z in [-.8,-.65,.05]:box((s*.91,0,z),(.239,.27,.072),bronze)
for j in range(7):
    a=(j-3)*.227
    rod((a,0,.095),(a,0,1.-abs(a)*.83),.037,.037,bronze)
ledge(0,0,-.98,2.23,.51)
bead(Z*1.14,.107,gilt)
finish('Pediment')
# Riveted casement hood, two folding slatted shutters and drip mould.
for s in [-1,1]:
    for i in range(8):
        box((s*.553,0,.077+i*.114),(.194,.105,.089),choice([oak,wood,'754132']),(.28,0,0))
    for z in [.075,.9]:box((s*.548,-.059,z),(.228,.089,.047),bronze)
    box((s*.446,0,.475),(.041,.088,.941),ink)
    for j in range(7):
        a=(j+.5)*pi/14
        box((s*.476*cos(a),0,.92+.476*sin(a)),(.097,.157,.099),choice(sand),(0,-s*a,0))
    bead(V((s*.55,-.148,.113)),.037,gold)
curve(0,-.076,.92,.437,bronze,.022)
box((0,-.061,1.411),(.122,.19,.154),gold)
finish('Casement')
# Low coping stones along the waterline with iron studs and gold edge lichen
for i in range(7):
    x=(i-3)*.362
    for j in range(3):
        box((x,0,-.104-.189*j),(.352,.34,.185),choice(['594d52','5e5860','474451','5d5052']))
    box((x,0,.029),(.353,.47,.087),choice(stone))
    for j in range(5):
        p=V((x+r(-.17,.17),-.191,r(-.55,-.37)))
        poly([p-X*.053,p+Z*.064,p+X*.092,p-Z*.052],choice(['325349','355341','517046']))
for x in [-1.19,1.19]:
    rod((x,0,-.65),(x,0,.11),.094,.119,iron)
    for z in [-.48,-.19,.044]:
        bead(V((x,-.215,z)),.052,bronze)
finish('SeaWall')
# Swung brass shop signs, perforated spokes and diamond-shaped bits of enamel.
for j in range(12):
    u=V((cos(j*pi/6),0,sin(j*pi/6)))
    rod(u*.27,u*.38,.021,.031,bronze,4)
    bead(u*.387,.031,gold)
rod(Y*.06,-Y*.06,.318,.318,blue,20)
band(-Y*.071,.311,.031,gold,(pi/2,0,0))
for j in range(8):
    a=j*pi/4; u=V((cos(a),0,sin(a)))
    v=V((u.z,0,-u.x))
    p=-Y*.08
    poly([p,p+u*.09+v*.04,p+u*.269,p+u*.09-v*.04],gilt)
for s in [-1,1]:rod((s*.163,0,.29),(s*.163,0,.61),.017,.017,bronze)
rod((-.53,0,.6),(.53,0,.6),.04,.04,iron)
finish('MakerSign')
for i,obj in enumerate(bpy.context.scene.objects):obj.location=(i*4,0,1)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Patina.blend'))
for obj in bpy.context.scene.objects:obj.location=(0,0,0)
bpy.ops.export_scene.gltf(filepath=str(out/'Patina.glb'),export_format='GLB',export_vertex_color='ACTIVE',export_materials='NONE')
