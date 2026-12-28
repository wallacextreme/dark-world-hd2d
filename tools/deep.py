"""Tidal masonry and moving machinery for Dark World."""
from pathlib import Path
exec(Path('tools/harbor.py').read_text(encoding='utf8').split('# Tapered')[0])
random.seed(413)
rock=['314057','444a63','465368','5e6478','383750']
# Arched portal with dressed stone, salt-stained bases and carved ribs
for side in [-1,1]:
    x=side*2.17
    for j in range(8):
        box((x,0,.181+j*.371),(.87+r(-.04,.04),.99,.359),choice(rock))
    for z in [.08,.36,2.51]:ledge(x,0,z,1.04,1.04)
    for k in [-1,0,1]:
        rod((x+k*.192,-.49,.58),(x+k*.192,-.49,2.53),.09,.074,copper,8)
    for j in range(4):
        p=V((x+r(-.6,.6),-.61,2.77))
        for k in range(int(r(4,16))):
            q=p-Z*k*.096+X*.061*sin(k)
            poly([q,q+X*.133-Z*.12,q-Z*.26,q-X*.14-Z*.12],choice(greens),.15)
for i in range(23):
    a=(i+.5)*pi/23
    box((cos(a)*2.17,0,2.69+sin(a)*2.17),(.69 if i==11 else .53,1.05,.289),choice(rock),(0,-a,0))
    box((cos(a)*2.17,-.55,2.69+sin(a)*2.17),(.39,.092,.251),copper,(0,-a,0))
    if i%2:bead(V((cos(a)*2.17,-.63,2.69+sin(a)*2.17)),.078,ice)
finish('FloodArch')
# Portcullis 3.6m wide
for j in range(11):
    x=(j-5)*.334
    box((x,0,2.26),(.118,.17,3.93),iron)
    rod((x,0,.46),(x,0,0),.162,.008,bronze)
for h in [.58,1.99,3.41,4.11]:
    box((0,0,h),(3.62,.29,.169),bronze)
    for j in range(11):bead(V(((j-5)*.334,-.16,h)),.052,pale)
for i in range(8):
    a=pi*i/4
    rod((0,-.21,2),(.96*cos(a),-.21,2+.96*sin(a)),.142,.033,gold)
bead(V((0,-.28,2)),.24,ice)
finish('Sluice')
# Paddle wheel pivots on its axle
for s in [-1,1]:
    band(Y*s*.32,1.54,.169,bronze,(pi*.5,0,0),36)
    band(Y*s*.332,1.45,.043,gold,(pi*.5,0,0),36)
for j in range(18):
    a=tau*j/18;d=V((cos(a),0,sin(a)))
    box(d*1.54,(.36,.8,.11),choice([wood,oak,copper]),(0,-a,0))
    if j%2==0:rod(V(),d*1.45,.125,.061,bronze)
    bead(d*1.442-Y*.35,.068,fire)
rod(Y*.7,-Y*.5,.363,.295,iron,12)
bead(-Y*.52,.187,ice)
finish('Turbine')
# A luminous kelp garden
for i in range(19):
    p=V((r(-.86,.86),r(-.48,.48),0));h=r(.35,1.76);a=r(0,tau)
    for j in range(5):
        q=p+circle(a+.63*j)*.17+Z*h/5
        rod(p,q,.054-j*.008,.046-j*.008,choice(['295575','2a758c','4b7798']),5)
        u=circle(a+j*3.14)
        poly([p,q+u*.34,q+u*.14+Z*.18,q],choice(['309489','28847c','67c9ae']),[0,.46,.61,0])
        p=q
    bead(p,.071,ice)
finish('SeaBloom')
# Mosaic of bronze discs with a luminous wave crest
for rad,col in [(1,bronze),(.91,pale),(.62,copper),(.21,gold)]:
    band(V(),rad,.026,col,n=64)
for j in range(12):
    a=tau*j/12;d=circle(a);t=circle(a+pi/2)
    poly([d*.24,d*.46+t*.094,d*.86-t*.11,d*.61],gold if j%2 else ice)
    poly([d*.72+t*.17,d*.85+t*.11,d*.84+t*.25],copper)
finish('TideRose')
# Lacquered iron steps along the wall with hanging votives
for j in range(9):
    x=(j-4)*.42;h=1.16+(4-abs(j-4))*.297
    rod((x,0,0),(x,0,h),.151,.14,copper,8)
    for t in [.14,h-.19,h]:rod((x,0,t),(x,0,t+.077),.17,.17,gold,8)
    bead(V((x,0,h+.16)),.123,fire)
for z in [.24,.84]:box((0,0,z),(3.93,.35,.113),bronze)
finish('Chimes')
for i,obj in enumerate(bpy.context.scene.objects):obj.location=(i%3*7,i//3*6,2 if obj.name=='Turbine' else 0)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Deep.blend'))
for obj in bpy.context.scene.objects:obj.location=(0,0,0)
bpy.ops.export_scene.gltf(filepath=str(out/'Deep.glb'),export_format='GLB',export_vertex_color='ACTIVE',export_materials='NONE')
