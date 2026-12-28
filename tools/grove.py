"""Build original scenery in Blender. Units are metres. UV.x stores wind weights."""
from pathlib import Path
exec(Path('tools/valenfort.py').read_text(encoding='utf8').split('# Gallery with')[0])
random.seed(9643)
dark='382b31'; copper='b77945'; trim='d6ac70'; stone='797687'; slate='34485b'
Z=V((0,0,1))
def axis(a):return V((cos(a),sin(a),0))
def facet(p,q,w,c,weight,fold=.03):
    mid=p.lerp(q,.47)+Z*fold
    poly([p,mid-w,q,mid+w],c,[weight*.45,weight*.74,weight,weight*.74])
def fronds(base,size,n):
    for k in range(n):
        a=k*2.4+r(-.4,.4); d=axis(a); u=axis(a+pi/2)
        length=size*r(.55,1.12); height=size*r(.33,.96)
        def stem(t):return base+d*length*t+Z*height*(2.85*t-2.24*t*t)
        for j in range(8):
            t=(j+1)/8; p=stem(t)
            poly([stem(t-.125)-u*.01,stem(t-.125)+u*.01,p+u*.01,p-u*.01],'64824b',t*.34)
            for sign in (-1,1):
                tip=p+(d*.092+u*sign*(.134-.109*t*t))*size
                facet(p,tip,d*.034*size,choice(['40764d','50864a','649653','89aa60'] if t>.54 else ['255346','316648','376441']),t*.55,.014)
for i in range(3):
    fronds(V(((i-1)*.47,r(-.13,.13),0)),r(.47,.76),8)
finish('Bracken')
for i in range(34):
    x=r(-1.35,1.35);y=r(-.42,.43);h=r(.14,.61)*(.98-.34*abs(x))
    for j in range(8):
        a=r(0,tau);p=V((x+r(-.07,.07),y+r(-.07,.07),0));u=axis(a+1.57)*r(.012,.029)
        q=p+Z*h*r(.4,.77)+axis(a)*h*.13;tip=q+axis(a)*h*.36+Z*h*r(.24,.54)
        poly([p-u,p+u,q+u*.59,tip,q-u*.59],choice(['244d45','3f6649','72824d','8f9c51','53784e']),[0,0,.28,.79,.28])
    if i%4==0:
        p=V((x,y,0));q=p+Z*(h+.18)+V((.09,0,0))
        poly([p-V((.01,0,0)),p+V((.01,0,0)),q], '8e9757',[0,0,.93])
        for j in range(4):
            s=(-1)**j; a=q-Z*.043*j
            facet(a,a+V((s*.044,0,.073)),V((.024,0,0)),choice(['ffc25c','f4da98','e58656']),.91,0)
finish('Sedge')
# Hanging runners with opposing heart-shaped leaves, bent away from the masonry.
for i in range(9):
    x0=(i-4)*.17; orig=V((x0,r(-.18,-.04),0));p=orig
    for k in range(random.randint(4,13)):
        q=orig+V((sin(k*.95+i)*.075,-.02*cos(k),-.117*(k+1)))
        poly([p-V((.012,0,0)),p+V((.012,0,0)),q+V((.01,0,0)),q-V((.01,0,0))],'59784b',k*.025)
        sign=(-1)**k; w=r(.07,.136)*(1-k*.036)
        a=q+V((sign*w*.51,-.036,0));t=V((sign*w,0,0));b=V((0,-.02,-w))
        poly([q,a-.54*t-b*.43,a-.91*t+.22*b,a+.52*t+1.44*b,a+1.03*t+.1*b,a+.71*t-.54*b],choice(['225640','387956','658e46','81a457','589356']),.13+k*.035)
        p=q
finish('Ivy')
# Irregular branching and layered, rounded leaf clusters with a shaded underside.
def crown(p,S):
    rings=[]
    for level,rad in [(-.47,.38),(-.19,1),(.19,.88),(.48,.44)]:
        rings.append([p+(axis(i*tau/9)*rad*r(.81,1.19)+Z*(level+r(-.1,.1)))*S for i in range(9)])
    for j in range(3):
        for i in range(9):
            poly([rings[j][i-1],rings[j][i],rings[j+1][i],rings[j+1][i-1]],choice([['173438','204339'],['255142','245e42','345c3b'],['417446','558451','749458']][j]),.21)
    poly(rings[3],'638849',.25)
    for j in range(68):
        a=j*2.4;z=r(-.4,.52)
        b=p+(axis(a)*r(.76,1.12)*(1-.9*abs(z))+Z*z)*S
        d=axis(a+1.57)*S
        for s in [-1,1]:
            facet(b,b+d*s*.22+axis(a)*S*.19+Z*r(-.13,.15),axis(a+1.6)*S*.106,choice(['4c844a','76a354','9caf62','468557'] if z>.08 else ['276049','307050','245143']),.58,.047)
pts=[V(t) for t in [(0,0,0),(-.11,0,.6),(.06,.04,1.7),(-.22,0,2.9),(.17,.07,3.88)]]
for i in range(4):rod(pts[i],pts[i+1],.28-i*.056,.232-i*.056,dark,8)
for i in range(8):
    a=i*2.4;d=axis(a)
    rod(pts[1],d*r(.47,.94),.14,.04,oak)
    p=pts[2 if i<5 else 3];q=p+d*r(.49,.81)+Z*r(.39,.8);b=q+d*r(.33,.77)+Z*.58
    rod(p,q,.14,.098,dark);rod(q,b,.097,.044,oak)
    crown(b,r(.83,1.28))
crown(pts[-1]+.32*Z,1.37)
finish('Elm')
# Hand-laid stone planter with inset coping and tapered bars.
for j in range(3):
    for i in range(7):
        box(((i-3)*.344+.082*(j%2),0,.1+j*.19),(.332,r(.31,.41),.182),choice(['515267','736873','635f69','8d7d78']))
for i in range(5):
    box(((i-2)*.51,0,.623),(.501,.52,.107),'ac9381')
for x in [-1.12,1.12]:
    box((x,0,.45),(.25,.51,.89),stone)
    box((x,0,.91),(.33,.56,.093),trim)
    rod((x,0,.95),(x,0,1.16),.163,.028,copper)
finish('Parapet')
# Timber canopy with projecting joists, angled braces and carved capitals.
for h,w,dep,c in [(2.73,.19,.23,oak),(2.87,.087,.34,wood),(2.63,.037,.29,trim)]:
    box((0,0,h),(3.13,dep,w),c)
for s in [-1,1]:
    x=s*1.41
    box((x,0,1.32),(.185,.24,2.68),oak)
    for z,w,c in [(.18,.329,stone),(.38,.26,copper),(2.04,.23,wood),(2.48,.32,copper),(2.59,.41,wood)]:
        box((x,0,z),(w,w,.127),c)
    rod((x,0,1.86),(x-s*.81,0,2.72),.094,.072,wood,4)
    for j in range(6):
        box((x-s*.14*j,-.123,1.94+.135*j),(.072,.051,.072),trim,(0,pi/4,0))
for i in range(11):
    box(((i-5)*.284,0,2.99),(.134,.68,.164),dark)
    box(((i-5)*.284,-.36,2.99),(.088,.048,.088),trim,(0,pi/4,0))
finish('Beam')
# Stepped roof dormer with slate shingles and leaded amber glass.
box((0,0,.59),(1.61,.58,1.17),dark)
for x in [-.46,0,.46]:
    for z in [.34,.79]:
        box((x,-.306,z),(.359,.056,.376),'ffad56')
        for a in [-.73,.73]:box((x,-.345,z),(.029,.032,.49),oak,(0,a,0))
for s in [-1,1]:
    for i in range(6):
        for j in range(4):
            box((s*(.09+.171*i),j*.276-.414,1.87-.139*i),(.249,.267,.108),choice([slate,'344260','525677']),(0,s*.685,0))
    box((s*.533,-.59,1.48),(1.41,.15,.11),copper,(0,s*.685,0))
    box((s*.76,-.34,.6),(.113,.13,1.22),wood)
box((0,-.36,.044),(1.96,.25,.138),trim)
rod((0,0,1.91),(0,0,2.36),.116,.012,trim)
finish('Dormer')
# Suspended six-sided lantern. Emission comes only from the glass.
rod((0,0,0),(0,0,-.53),.019,.019,iron)
for z,a,b,h,c in [(-.48,.04,.29,.18,copper),(-.66,.28,.28,.06,trim),(-.72,.213,.178,.38,'ffad56'),(-1.1,.245,.21,.077,copper),(-1.18,.17,.016,.14,trim)]:
    rod((0,0,z),(0,0,z-h),a,b,c)
for i in range(6):
    d=axis(tau*i/6)
    rod(d*.238-Z*.708,d*.2-Z*1.12,.027,.021,iron,4)
finish('Lantern')
# Ribbed stone shrine with alternating voussoirs.
for s in [-1,1]:
    for j in range(8):
        x=s*(1.1+.028*(j%2))
        box((x,0,.145+.285*j),(.279,.47,.27),choice(['596274','6e7183','837989']))
    for i in range(9):
        a=(i+.5)*pi/18
        box((s*1.1*cos(a),0,2.23+1.1*sin(a)),(.29,.48,.191),choice([stone,'8c8190','958688']),(0,-s*a,0))
        box((s*.924*cos(a),-.21,2.23+.924*sin(a)),(.06,.11,.156),copper,(0,-s*a,0))
    for z in [.2,2.22]:
        box((s*1.1,0,z),(.438,.59,.146),trim)
box((0,-.27,3.31),(.31,.18,.31),copper,(0,pi/4,0))
finish('Vault')
# Curved buttress ribs and shield-like wall panels.
for h,d,w,c in [(.19,.38,.76,stone),(.48,.21,.61,trim),(1.52,2.01,.48,slate),(2.61,.22,.69,copper),(2.84,.27,.77,stone)]:
    box((0,0,h),(w,w,d),c)
for s in [-1,1]:
    box((s*.176,-.26,1.48),(.046,.11,1.92),trim)
    rod((s*.2,0,2.16),(s*.73,0,2.97),.078,.125,copper,4)
for z in [.84,1.24,1.64,2.04]:
    box((0,-.267,z),(.171,.059,.171),trim,(0,pi/4,0))
finish('Pier')
for i,o in enumerate(bpy.context.scene.objects):o.location=(i%5*5,i//5*6,1.5 if o.name in ['Ivy','Lantern'] else 0)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Grove.blend'))
for o in bpy.context.scene.objects:o.location=(0,0,0)
bpy.ops.export_scene.gltf(filepath=str(out/'Grove.glb'),export_format='GLB',export_vertex_color='ACTIVE',export_materials='NONE')
