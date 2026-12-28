"""Local architectural modules. Mirror pairs face the central aisle."""
from pathlib import Path
exec(Path('tools/vesper.py').read_text(encoding='utf8').split('# Dark recessed')[0])
random.seed(852)
# Each bracket has its foot at the origin and reaches right over the room.
for style in ['OakBrace','CopperBrace','PearlBrace','ChapelBrace','IceBrace']:
    timber=style=='OakBrace'
    cold=style in ['PearlBrace','IceBrace']
    stone=style in ['ChapelBrace','IceBrace']
    trim='95c9db' if cold else 'de9f49'
    core={'OakBrace':'5a3028','CopperBrace':'226164','PearlBrace':'3f6762','ChapelBrace':'79666c','IceBrace':'345071'}[style]
    if stone:
        for j in range(9):
            box((0,0,.155+.321*j),(.48,.46,.307),choice([core,core,'596477' if cold else '92776a']))
    else:
        box((0,0,1.46),(.31,.33,2.92),core)
        for s in [-1,1]:box((.15*s,-.18,1.46),(.04,.06,2.9),bronze)
    for z,w,h,c in [(.16,.57,.32,core),(.38,.49,.077,trim),(.48,.39,.089,bronze),(2.51,.46,.09,trim),(2.63,.51,.12,core),(2.77,.59,.12,trim),(2.94,.62,.19,core)]:
        box((0,0,z),(w,w,h),c)
    box((.91,0,3.14),(2.24,.44,.22),core)
    box((.91,-.205,3.04),(2.26,.06,.044),trim)
    if timber:
        for s in [-1,1]:
            rod((0,s*.12,1.64),(1.42,s*.12,3.1),.116,.138,oak,6)
        for j in range(6):
            bead(V((.22+j*.19,-.24,1.89+j*.195)),.038,gold)
        rod((.58,0,2.31),(.58,0,3.13),.069,.08,bronze)
    else:
        for j in range(11):
            a=j*pi/20
            p=V((1.52-1.42*cos(a),0,1.61+1.42*sin(a)))
            if stone:box(p,(.25,.44,.207),core,(0,a,0))
            elif j>0:
                rod(prev,p,.071,.071,core)
                rod(p,(p.x,0,3.12),.025,.026,trim,5)
            bead(p-Y*.235,.042,trim)
            if j:rod(prev-Y*.227,p-Y*.227,.031,.031,trim)
            prev=p
    for s in [-1,1]:
        q=V((0,s*.253,2.14))
        band(q,.155,.023,trim,(pi/2,0,0))
        bead(q,.091,'58ffff' if cold else 'ffab48')
    finish(style)
# Narrow lancets with paired shutters and stone voussoirs
for cold in [False,True]:
    for s in [-1,1]:
        box((s*.57,0,1.02),(.12,.22,2.04),oak)
        for i in range(9):box((s*.77,0,.27+i*.177),(.31,.146,.144),choice([wood,oak]))
    for j in range(4):
        x=(j-1.5)*.239
        for i in range(7):
            box((x,0,.28+.273*i),(.213,.08,.24),choice(['5690b0','78c3c8','446486'] if cold else ['ea9543','ffae4a','9a5639']))
    for i in range(11):
        a=i*pi/10
        box((.559*cos(a),0,1.97+.55*sin(a)),(.197,.231,.16),choice(sand),(0,-a,0))
    for s in [-1,1]:
        rod((s*.47,-.09,.24),(-s*.47,-.09,1.74),.022,.022,bronze)
    box((0,-.03,.1),(1.88,.41,.16),bronze)
    finish('DawnWindow' if not cold else 'TideWindow')
# Long-distance roofs with chimney stacks, lit slit windows and ridge finials
for i in range(5):
    x=(i-2)*2.76;h=r(2.45,5.11)
    box((x,0,h*.5),(2.62,2.32,h),choice(['24304c','292f40','333c53']))
    for s in [-1,1]:
        box((x+s*.752,0,h+.54),(2.04,2.71,.18),'263156',(0,s*.737,0))
        for j in range(int(h)-1):
            box((x+s*.58,-1.18,1.+j),(.182,.062,.44),choice(['c68643','795337','41527b']))
    box((x+.78,.47,h+1.),(.336,.47,1.68),'342d41')
    rod((x,0,h),(x,0,h+2.17),.09,.022,bronze)
finish('SpireRow')
for i,obj in enumerate(bpy.context.scene.objects):obj.location=((i%3)*5,(i//3)*5,0)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Lumen.blend'))
for obj in bpy.context.scene.objects:obj.location=(0,0,0)
bpy.ops.export_scene.gltf(filepath=str(out/'Lumen.glb'),export_format='GLB',export_vertex_color='ACTIVE',export_materials='NONE')

