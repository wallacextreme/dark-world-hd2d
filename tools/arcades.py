"""Arcaded dyeworks and lunar cloister. Blender 5.3, project root."""
from pathlib import Path
exec(Path('tools/harbor.py').read_text(encoding='utf8').split('# Tapered')[0])
random.seed(410)
indigo=['202c52','253667','315589','427897']
paint=['883450','ba4055','d45658','e8aa68','337f85','358491']
def post(x,y,h):
    lathe(V((x,y,0)),[(0,.39,ink),(.21,.39,stone[2]),(.33,.29,bronze),(.45,.23,gold),(h-.34,.20,stone[3]),(h-.25,.26,gold),(h-.13,.31,bronze),(h,.36,stone[3])],8)
    for k in range(8):
        q=V((x,y,0))+circle(k*pi/4)*.213
        rod(q+Z*.46,q+Z*(h-.35),.032,.024,stone[0],4)
def cloth(x,y,z,w,h,c):
    for j in range(9):
        for i in range(6):
            def p(a,b):return V((x+w*(a/6-.5),y+.06*cos(a*2.4)-.09*sin(b*.42),z-h*b/9-.045*sin(a*1.7)*b/9))
            poly([p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1)],gold if j in [1,7] or (j==4 and i in [2,3]) else c,[j*.055]*2+[(j+1)*.055]*2)
# Two storeys, stone arcade below, projecting upper storey with timber brackets.
for variant in range(2):
    box((0,.45,2.29),(5.52,2.32,4.58),'b98b65' if not variant else '8e7672')
    box((0,-.86,3.65),(5.79,1.64,2.05),'daa77b' if not variant else '8eb8ac')
    for j in range(8):
        for k in range(10):
            x=(k-4.5)*.55
            if abs(x)>.63:box((x,-.746,j*.31+.155),(.537,.12,.299),choice(stone))
    for x in [-2.65,0,2.65]:
        box((x,-1.72,3.67),(.156,.18,2.06),oak)
        rod((x,-.77,1.86),(x,-1.75,2.72),.083,.126,wood)
    for x in [-1.98,-.66,.66,1.98]:
        sash(x,-1.76,3.63,.81,1.19,fire if x!=.66 else '965152')
        box((x,-1.94,2.99),(1.06,.37,.13),bronze)
        for i in range(4):tuft((x+(i-1.5)*.24,-1.98,3.02),.26,10)
    for z in [2.49,4.56]:ledge(0,-.09,z,5.78,3.68)
    for s in [-1,1]:
        post(s*2.46,-1.81,2.49)
        sash(s*1.53,-.91,1.35,.92,1.29,fire)
        for i in range(8):
            for j in range(17):
                box(((j-8)*.36,s*(1.99-i*.25),4.78+i*.184),(.352,.345,.092),choice(indigo if not variant else ['813950','a34448','ae5547','763949']),(-s*.636,0,0))
        for j in range(3):
            cloth(s*(.81+j*.55),-2.02,2.61,.51,r(.75,1.45),paint[(j+3*variant)%6])
    rod((-3,0,6.24),(3,0,6.24),.104,.104,bronze)
    for j in range(2 if variant else 1):
        x=(-1.48 if j else 1.6)
        box((x,.23,6.16),(.51,.61,1.86),stone[0])
        ledge(x,.23,7.01,.64,.71)
    if variant:
        for x in [-2.1,0,2.1]:
            lathe(V((x,-1.03,4.85)),[(0,.73,ink),(1.15,.67,bronze),(1.24,.83,gold),(2.36,.02,copper)],8)
            sash(x,-1.66,5.52,.51,.68,fire)
    finish('Dyers' if not variant else 'SilkHall')
# Coopered dye vats with brass bands and suspended skeins.
for j in range(3):
    x=(j-1)*1.63
    lathe(X*x,[(0,.61,oak),(.11,.68,bronze),(.17,.69,gold),(.81,.69,wood),(.88,.71,bronze),(.96,.69,gold),(.97,.59,oak),(.89,.55,oak),(.89,.01,paint[j*2])],16)
    for k in range(16):
        d=circle(k*tau/16)*.685+X*x
        rod(d+Z*.16,d+Z*.82,.018,.018,oak,4)
    rod((x,0,.84),(x+.53,.18,1.59),.045,.039,bronze)
    for i in range(3):cloth(x+(i-1)*.45,.58,3.21,.42,r(1.23,2.01),choice(paint))
for x in [-2.45,2.45]:box((x,.6,1.68),(.15,.17,3.36),oak)
rod((-2.66,.58,3.24),(2.66,.58,3.24),.078,.078,gold)
finish('DyeVats')
# Moon gate with two concentric archivolts, voussoirs and star motifs.
for s in [-1,1]:
    post(s*2.17,0,2.67)
    post(s*2.66,.21,2.67)
    for j in range(6):
        box((s*2.43,.42,.23+j*.43),(.78,.42,.411),choice(slate))
    ledge(s*2.43,.06,2.56,.99,.95)
for i in range(25):
    a=pi*(i+.5)/25
    u=V((cos(a),0,sin(a)))
    for w,d,c in [(2.14,.17,gold),(2.42,.39,choice(slate)),(2.71,.18,stone[1])]:
        box(Z*2.69+u*w,(d,.76,w*.122),c,(0,-a,0))
    bead(Z*2.69+u*2.42-Y*.42,.092,ice if i%2==0 else gold)
bead(Z*5.21-Y*.39,.34,bronze)
bead(Z*5.21-Y*.64,.19,ice)
finish('MoonGate')
for i in range(32):
    a=tau*i/32
    u=V((cos(a),0,sin(a)))
    box(u*1.24,(.12,.24,.24),gold if i%4==0 else copper,(0,-a,0))
    if i%4==0:
        d=V((-sin(a),0,cos(a)))
        poly([u*.22,u*.58+d*.14,u*1.16,u*.58-d*.14],ice if i%8==0 else pale)
bead(V(),.29,gold)
bead(-Y*.17,.19,ice)
finish('Aster')
for i,obj in enumerate(bpy.context.scene.objects):obj.location=(i%3*8,i//3*7,0)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Arcades.blend'))
for obj in bpy.context.scene.objects:obj.location=(0,0,0)
bpy.ops.export_scene.gltf(filepath=str(out/'Arcades.glb'),export_format='GLB',export_vertex_color='ACTIVE',export_materials='NONE')
