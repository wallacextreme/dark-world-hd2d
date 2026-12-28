"""Mill district kit, Blender. Run from the game root."""
from pathlib import Path
exec(Path('tools/harbor.py').read_text(encoding='utf8').split('# Tapered')[0])
random.seed(83)
# Timber spur gear, axle normal to the front
for i in range(24):
    a=tau*i/24
    u=V((cos(a),0,sin(a)))
    box(u*1.06,(.26,.28,.153),bronze,(0,-a,0))
    box(u*.91,(.19,.21,.251),wood,(0,-a,0))
    if i%3==0:
        rod(V(),u*.92,.12,.074,oak)
        bead(u*.89-Y*.127,.063,gold)
rod(Y*.18,-Y*.19,.29,.29,bronze,12)
bead(-Y*.21,.139,gold)
finish("Spur")
# Millstones, grain hopper, chute
lathe(V(),[(0,1.07,oak),(.19,1.07,bronze),(.24,.97,ink),(.59,.97,stone[2]),(.64,.94,oak),(.86,.94,stone[3]),(.91,.04,stone[1])],24)
for i in range(18):
    a=tau*i/18
    rod(circle(a)*.96+Z*.87,circle(a+.45)*.27+Z*.91,.018,.01,ink)
for s in [-1,1]:
    box((s*.99,.25,1.28),(.17,.24,2.56),oak)
    rod((s*.99,.26,1.47),(s*.32,.26,2.34),.06,.086,wood)
box((0,.25,2.42),(2.42,.31,.24),bronze)
lathe(V(),[(1,.15,oak),(1.86,.84,wood),(1.94,.86,gold),(1.95,.01,'eeb969')],8)
for i in range(72):
    bead(circle(r(0,tau))*r(0,.77)+Z*r(1.94,2.04),.046,choice([gold,cream,pale]))
box((0,-1.16,.37),(.54,.84,.1),wood,(.37,0,0))
finish('Hopper')
# Boiler and riveted copper conduits
lathe(V(),[(0,.83,ink),(.25,.89,bronze),(.34,.81,gold),(1.48,.81,copper),(1.59,.86,gold),(2.04,.46,bronze),(2.15,.22,gold),(3.22,.22,bronze)],16)
for s in [-1,1]:
    for j in range(6):
        bead((circle(j*.52)*.84)+Z*(1.5 if s>0 else .31),.063,gold)
    rod((0,0,2.57),(s*1.52,0,2.57),.118,.118,bronze)
    bead(V((s*1.52,0,2.57)),.19,gold)
    rod((s*1.52,0,2.57),(s*1.52,0,0),.14,.14,copper)
    for j in range(5):
        lathe(X*s*1.52+Z*(j*.54+.19),[(0,.18,ink),(.086,.18,gold)])
rod((0,-.73,1),(0,-.89,1),.42,.42,bronze,16)
rod((0,-.9,1),(0,-.92,1),.34,.34,fire,16)
rod((0,-.95,1),(.18,-.95,1.19),.042,.018,ink)
finish("Boiler")
# Raised planters and climbing flowers
for i in range(6):
    box(((i-2.5)*.38,0,.38),(.369,.94,.74),choice([wood,oak,bronze]))
    tuft(((i-2.5)*.38,0,.77),r(.45,.96),34)
for z in [.1,.66]:
    box((0,0,z),(2.38,1.01,.092),gold)
for s in [-1,1]:
    rod((s*1.06,.3,.65),(s*1.06,.3,2.49),.051,.039,oak)
    for j in range(6):tuft((s*1.06,.3,.94+.29*j),.32,14)
rod((-1.16,.3,2.4),(1.16,.3,2.4),.064,.064,wood)
finish('Trellis')
for k,col in enumerate([wine,copper,'376040']):
    for s in [-1,1]:
        box((s*.54,0,.96),(.14,.28,1.92),bronze)
        for z in [.13,1.76]:box((s*.54,0,z),(.22,.32,.14),gold)
        for j in range(3):box((s*(.082+j*.16),-.02,.92),(.147,.18,1.84),choice([oak,wood]))
        bead(V((s*.11,-.185,.91)),.058,gold)
        for z in [.31,1.45]:box((s*.31,-.13,z),(.48,.058,.088),iron)
    arch(0,0,1.77,.558,.29,[bronze,gold])
    for j in range(11):
        x=(j-5)*.144
        box((x,-.26,2.04),(.144,.79,.063),col if j%3 else cream,(.33,0,0))
        box((x,-.64,1.87),(.144,.055,.14),col if j%3 else cream)
    finish(['RedEntry','BlueEntry','LeafEntry'][k])
for i,obj in enumerate(bpy.context.scene.objects):obj.location=(i%4*5,i//4*6,0)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Loft.blend'))
for obj in bpy.context.scene.objects:obj.location=(0,0,0)
bpy.ops.export_scene.gltf(filepath=str(out/'Loft.glb'),export_format='GLB',export_vertex_color='ACTIVE',export_materials='NONE')
