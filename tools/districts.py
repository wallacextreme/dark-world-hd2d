"""Run with Blender in background mode from the project root."""
from pathlib import Path
# Reuse the low poly modeling functions, without running the village export.
exec(Path("tools/valenfort.py").read_text(encoding="utf8").split("# Gallery with")[0])
stone="69667c"; marble="b6b7c5"; ink="181b35"; teal="32e4ea"; ember="ffab49"
def ring(x,y,z,rad,w,c,n=24):
    for i in range(n):
        a=i*tau/n
        box((x+rad*sin(a),y,z+rad*cos(a)),(rad*tau/n*1.015,w,w),c,(0,a,0))
def pillar(x,h):
    for z,d,w,c in [(.14,.28,.54,stone),(.34,.12,.44,gold),(h/2,h-.76,.33,marble),(h-.33,.14,.45,gold),(h-.16,.24,.53,stone)]:
        box((x,0,z),(w,w,d),c)
    for dx in [-.105,0,.105]:
        box((x+dx,-.172,h/2),(.035,.035,h-.92),gold if dx else ink)
# Gilded tracery, divided glass panes and radial leading.
for j in range(16):
    a=j*pi/8;b=a+pi/8
    poly([(0,0,0),(.88*sin(a),0,.88*cos(a)),(.88*sin(b),0,.88*cos(b))],['3181be','7f55a3','2abdbc','4266c4'][j%4],1)
    rod((0,-.035,0),(.88*sin(a),-.035,.88*cos(a)),.018,.03,ink,4)
    if j%2==0:
        ring(.55*sin(a),-.07,.55*cos(a),.18,.027,gold,10)
        box((.55*sin(a),-.1,.55*cos(a)),(.102,.03,.102),ember,(0,pi/4,0))
for rad,w,c in [(.19,.058,gold),(.3,.035,ink),(.89,.1,gold),(1,.09,stone)]:
    ring(0,-.05,0,rad,w,c)
finish("Oculus")
for s in (-1,1):
    pillar(s*1.35,2.16)
    for i in range(7):
        a=(i+.5)*pi/14
        box((s*1.35*cos(a),0,2.13+1.35*sin(a)),(.30,.47,.34),choice([marble,stone,'89859c']),(0,-s*a,0))
        box((s*1.15*cos(a),-.22,2.13+1.15*sin(a)),(.074,.07,.264),gold,(0,-s*a,0))
box((0,-.26,3.43),(.34,.24,.35),gold,(0,pi/4,0))
finish("Arcade")
# Inn bottle rack with faceted glass and suspended cups.
for h in [0,.62,1.25]:
    box((0,0,h),(2.7,.35,.095),oak)
    box((0,-.19,h), (2.73,.04,.033),gold)
for x in [-1.26,1.26]:box((x,.105,.63),(.135,.13,1.72),wood)
for i in range(20):
    x=-1.05+i%10*.23; h=.06+i//10*.62; a=r(.19,.36)
    c=choice(['286957','90294a','417aa3','885d3c'])
    for z,d,w,t,k in [(0,a,.079,.085,c),(a,.052,.085,.033,c),(a+.052,.099,.033,.033,c),(a+.15,.033,.045,.045,gold),(.052,.084,.086,.086,'e1c68c')]:
        rod((x,0,h+z),(x,0,h+z+d),w,t,k,6)
finish("Vintner")
# Hanging guild shields with crossed forged blades.
for s in [-1,1]:
    rod((-.84*s,0,-.85),(.92*s,0,.91),.112,.04,marble,4)
    rod((-.61*s,0,-.58),(-.92*s,0,-.92),.069,.069,oak)
    rod((-.87*s,-.07,-.32),(-.30*s,-.07,-.88),.052,.052,gold)
for radius,y,c in [(.63,-.08,ink),(.51,-.125,'8e2643'),(.14,-.18,gold)]:
    rod((0,y+.09,0),(0,y,0),radius,radius,c,12)
ring(0,-.19,0,.57,.079,gold,12)
for i in range(8):
    a=i*pi/4
    box((.34*sin(a),-.16,.34*cos(a)),(.088,.048,.27),marble,(0,a,0))
finish('Guild')
# Roadside shrine. Shingles, carved eaves, a luminous recessed niche.
for x in (-.57,.57):
    box((x,0,.93),(.155,.32,1.86),oak)
    for h in (.2,1.6): box((x,0,h),(.235,.44,.118),gold)
for i in range(7): box(((i-3)*.173,.08,.99),(.168,.15,1.53),choice([wood,oak]))
for s in [-1,1]:
    for i in range(8):
        x=(i+.5)*.116
        box((s*x,0,2.34-.64*x),(.16,1.05,.105),choice(['325164','29767e','244056']),(0,s*.567,0))
    box((s*.47,-.537,2.04),(1.22,.085,.112),gold,(0,s*.567,0))
for h in [.12,.26,1.77]:box((0,0,h),(1.58,.74,.135),stone)
ring(0,-.1,1.02,.364,.052,gold,12)
box((0,-.12,1.02),(.37,.09,.37),ember,(0,pi/4,0))
finish('Wayside')
for x in [-1.4,0,1.4]:
    box((x,0,.5),(.165,.19,1.04),oak)
    box((x,0,1.035),(.213,.24,.09),wood)
for h in [.28,.76]:box((0,.1,h),(2.81,.12,.144),wood)
for i in range(9):tuft((r(-1.4,1.4),-.14,.02),r(.27,.59),13)
finish('Fence')
# Broken stone outcrops, clusters of luminous shelf fungi.
for i in range(15):
    x=r(-.87,.87);y=r(-.4,.4);h=r(.22,1.15)
    rod((x,y,0),(x+.16,y,h),.28,.087,choice(['465078','4c3859','393550']),5)
for i in range(14):
    x=r(-.96,.96);y=r(-.81,-.38);h=r(.14,.59)
    rod((x,y,0),(x,y,h),.049,.024,'b6b0c2',5)
    rod((x,y,h),(x,y,h+.04),.074,.15,teal,7)
    rod((x,y,h+.04),(x,y,h+.133),.15,.047,'446298',7)
finish('Geode')
for i in range(14):
    x=r(-1.12,1.12);z=r(.66,2.73)
    rod((x,0,0),(x+.15,-.15,z),.218,.014,choice([stone,'334052','535481']),6)
    if i%3==0: rod((x,-.25,0),(x-.26,-.49,z*.58),.135,.012,teal,5)
finish('Spire')
# Stepped brass conduit ribs and an exposed energy core.
for x in [-.45,-.26,.26,.45]:
    rod((x,0,0),(x,0,3.56),.098,.098,choice(['765a4a',gold,iron]),8)
    for z in [.17,.73,2.3,3.21]:box((x,0,z),(.235,.24,.13),stone)
for z in [.28,1.5,2.73]:
    box((0,-.07,z),(1.11,.21,.23),iron)
    box((0,-.186,z),(.91,.055,.034),teal)
box((0,0,1.76),(.15,.12,3.46),teal)
ring(0,-.26,1.5,.48,.152,gold,12)
box((0,-.26,1.5),(.41,.15,.41),teal,(0,pi/4,0))
finish("Relay")
# Raised edge around a floor medallion, inlaid in alternating wedges.
for i in range(48):
    a=i*tau/48
    for radius,w,c in [(1,.029,gold),(.89,.17,ink),(.78,.025,gold)]:
        box((radius*sin(a),radius*cos(a),0),(radius*.13,w,.004),c,(0,0,-a))
    if i%2==0:box((.89*sin(a),.89*cos(a),.005),(.066,.066,.004),gold,(0,0,pi/4-a))
finish("Seal")
for i,o in enumerate(bpy.context.scene.objects):o.location=(i%5*4,i//5*5,0)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Districts.blend'))
for o in bpy.context.scene.objects:o.location=(0,0,0)
bpy.ops.export_scene.gltf(filepath=str(out/'Districts.glb'),export_format='GLB',export_vertex_color='ACTIVE',export_materials='NONE')
