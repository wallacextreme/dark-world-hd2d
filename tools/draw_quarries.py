"""Original cut-pixel creatures. Run with Python, Pillow and NumPy from project root."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math as m, numpy as np, json, re
out=Path('assets/sprites')
names=['silva','casco','sal','ambar','neve','aurora']
ink='#160f28'
def pal(s):return ['#'+v for v in s.split()]
rose,leaf,iron,gold,sea,bone,amber,night,ice,flame,violet=[pal(v) for v in [
'561137 b51c4e f44356 ff9877','123442 186354 4da752 c8ed76','23213b 424264 75859c c5d6ce',
'633242 b66536 f5af43 fff1a4','102549 12507b 1596a8 7fefda','563454 ae7766 f2d6ad fffad6',
'512141 a94229 f1861b fff575','170f33 352256 68428c bc75ae','24376c 316cad 66dffa eaffff',
'861739 e43828 ff8d24 ffff7d','401e66 833dac e66eb7 ffc6bb']]
def pt(x,y):return round(64+.91*(x-64+dx)),round(121+.92*((y-122)*sy+dy))
def poly(c,*pts): d.polygon([pt(x,y) for x,y in pts],fill=c)
def line(c,w,*pts):d.line([pt(x,y) for x,y in pts],fill=c,width=w,joint='curve')
def orb(x,y,r,h,p):
 for a,b,f,c in [(0,0,1,ink),(0,0,.91,p[0]),(-.08,-.14,.79,p[1]),(-.18,-.31,.56,p[2]),(-.29,-.51,.23,p[3])]:
  d.ellipse([pt(x+(a-f)*r,y+(b-f)*h),pt(x+(a+f)*r,y+(b+f)*h)],fill=c)
def shard(x,y,X,Y,w,p):
 l=max(m.hypot(X-x,Y-y),.1);u=(Y-y)*w/l;v=(x-X)*w/l
 def at(t,b):return x+(X-x)*t+u*b,y+(Y-y)*t+v*b
 a,b,c,e,f=at(0,0),at(.32,1),at(1,0),at(.41,-1),at(.56,.04)
 poly(ink,a,b,c,e)
 poly(p[0],at(.05,0),at(.32,.87),at(.95,0),at(.41,-.88))
 poly(p[1],at(.09,0),at(.32,.86),at(.94,0),f)
 poly(p[2],at(.32,.82),at(.93,0),f,at(.25,.28))
 poly(p[3],at(.34,.73),at(.83,.08),at(.41,.41))
 line(p[1],1,at(.15,-.21),at(.41,-.69),at(.74,-.28))
def fan(x,y,a,b,n,L,w,p):
 for j in range(n):
  t=a+(b-a)*j/(n-1);l=L*(1-.19*(j%2))
  shard(x,y,x+l*m.cos(t),y+l*m.sin(t),w,p)
def pipe(p,w,*a):
 for k,c in [(w+2,ink),(w,p[0]),(max(1,w*2//3),p[1]),(max(1,w//4),p[2])]:
  line(c,k,*[(x,y-k*.08) for x,y in a])
def eye(x,y,p):
 poly(ink,(x-8,y-5),(x+6,y),(x-4,y+5))
 poly(p[2],(x-6,y-3),(x+4,y),(x-3,y+3))
 line('#ffffe6',2,(x-3,y-1),(x+1,y))
def star(x,y,r,p):
 poly(p[2],(x-r,y),(x-1,y-1),(x,y-1.6*r),(x+1,y-1),(x+r,y),(x+1,y+1),(x,y+1.6*r),(x-1,y+1))
 line('#ffffef',1,(x,y-r),(x,y+r))
def blossom():
 x,y=67+9*hit+4*s,48+bob-7*spell+7*wind
 for i in range(5):
  z=13+22*i
  pipe(leaf,7,(56,91),(z,105+4*s),(z-8,118))
  shard(z,106,z+13,122,6,leaf)
 for k in [-1,1]:
  pipe(leaf,4,(52,95),(54+k*36,87),(55+k*46,59+9*s),(55+k*37,51+10*s))
  for j in range(3):shard(54+k*39,86-j*9,54+k*53,81-j*12,4,rose)
 pipe(leaf,16,(52,103),(42+3*s,78),(x,y))
 for j in range(6):shard(52,102,8+j*17,73-15*m.sin(j*.6)+5*s,10,leaf)
 fan(x,y,0,5.85,15,42+4*spell-7*wind,10,rose)
 fan(x,y,.18,5.95,11,30+4*s,9,flame)
 orb(x,y,21,21,night)
 for j in range(10):
  t=j*.628+s*.1
  shard(x+19*m.cos(t),y+19*m.sin(t),x+11*m.cos(t),y+11*m.sin(t),4,bone)
 orb(x+3,y,8+hit*3,11,amber)
 line(ink,3,(x+5,y-5),(x+5,y+5))
def bull():
 x,y=82+6*hit,69+bob+11*wind-7*hit
 pipe(iron,4,(30,67),(12,60),(9,39+6*s))
 shard(10,48,18,28+6*s,7,flame)
 for j,z in enumerate([42,77,25,63]):
  u=z+stride*(-1)**j
  pipe(iron,12,(z,76),(z-4,99),(u,114))
  shard(u-9,107,u+13,119,10,iron)
  line(gold[2],2,(u-6,108),(u+5,110))
  orb(u-2,95,8,7,iron)
  orb(u-2,95,3,3,amber)
  if j==1:
   orb(50,69+bob,39,31,night)
   for k in range(6):
    shard(20+10*k,62+bob,11+10*k,29-8*m.sin(.6*k)+bob,10,iron)
   for k in range(5):
    shard(28+10*k,88+bob,10+11*k,46+bob,13,iron)
    orb(24+10*k,64+bob,3,3,gold)
 shard(x+8,y,x+25,y-39,9,bone)
 orb(x,y,21,24,iron)
 shard(x-6,y-23,x+20,y+17,16,iron)
 orb(x+14,y+14,12,9,night)
 orb(x+17,y+12,3,2,flame)
 eye(x+5,y,flame)
 pipe(gold,4,(x+10,y+20),(x+14,y+25),(x+19,y+20))
 shard(x-12,y-1,x-36,y-22,9,gold)
 shard(x-34,y-17,x-27,y-48-4*spell,7,bone)
 shard(x-19,y-20,x-4,y+6,7,gold)
def fish():
 x,y=64+3*hit,66+bob+4*s
 t=56-15*s
 shard(32,y,5,t-32,12,sea);shard(31,y,6,t+30,10,sea)
 pipe(sea,12,(18,t),(39,y+4))
 for i in range(6):shard(36+i*8,y-8,27+9*i,y-30-19*m.sin(i*.65),7,ice)
 orb(x,y,40,23,sea)
 for j in range(4):shard(48+j*6,y-2,38+j*6,y-17,4,sea)
 shard(42,y+8,96,y+12,13,bone)
 shard(71,y+2,112,y+17+11*hit,8,sea)
 poly(ink,(77,y+1),(109,y+2),(108,y+14+9*hit))
 for i in range(6):
  a=84+i*4
  shard(a,y,a+1,y+6+2*(i%2),3,bone)
  shard(a,y+6+i*1.6+hit*7,a-1,y+1+i*1.6+hit*7,2,bone)
 shard(77,y+2,117,y-9-6*hit,6,ice)
 for i in range(6):shard(91+4*i,y-4-i,92+i*4,y-12-i,3,bone)
 eye(83,y-7,amber)
 for i in range(3):line(ice[2],2,(70-5*i,y-9),(66-5*i,y),(70-5*i,y+4))
 fan(57,y+3,1.9+.19*s,2.7+.19*s,5,38,6,sea)
 for i in range(6):orb(16+15*i,113-(i*11+f*5)%22,2,3,ice)
def crab():
 y=75+bob
 for i in range(4):
  z=10+i*28+stride*(-1)**i
  pipe(night,7,(56,y),(z+8,86),(z,115))
  shard(z+9,79,z,120,6,amber)
 pipe(night,9,(43,78),(18,61),(25,32),(48+6*s,24))
 for i in range(5):orb(20+i*5,50-6*i,8,7,amber)
 shard(39,23,64+6*s,42,9,amber)
 fan(56,y,3.4,5.32,9,54,10,amber)
 orb(56,y,29,24,night)
 for i in range(4):shard(36+i*10,y-16,43+i*10,y+9,9,amber)
 for i in range(3):orb(57+i*7,y+4-i*2,3,3,flame)
 for a,b in [(96,55),(70,95)]:
  a+=3*hit;b+=s*4
  pipe(iron,8,(39,y+10),(a-14,b+6),(a,b))
  orb(a,b,15,14,amber)
  for k in [-1,1]:
   shard(a-5,b,a+17,b+k*(18-9*hit),8,amber)
   shard(a+10,b+k*(16-9*hit),a+22,b+k*(5-4*hit),5,bone)
def dragon():
 x,y=87+6*hit,49+bob+5*wind
 pipe(sea,10,(46,95),(20,86),(9,61+9*s))
 shard(11,75,7,40+9*s,7,ice)
 for z in [39,75]:
  pipe(sea,12,(z,87),(z+stride,111))
  for j in range(3):shard(z-5+stride,108,z+7+5*j+stride,120,5,bone)
 for i in range(7):
  shard(55,80,10+8*i,12+i*3+10*s+wind*14,10,ice)
  shard(55,82,10+5*i,35+5*i+7*s,6,night)
 pipe(sea,7,(55,79),(34,26+7*s),(9,13+5*s))
 orb(56,84+bob,29,20,sea)
 for i in range(3):shard(50+i*6,84+bob,34+i*5,60+bob,6,ice)
 pipe(sea,6,(69,83),(81,95),(98+6*hit,86+bob))
 for j in range(3):shard(91,90,100+6*hit,79+6*j+bob,4,bone)
 pipe(sea,18,(62,89),(80,75),(75,y),(x,y))
 for j in range(5):shard(68,85-8*j,43+3*j,76-10*j,7,ice)
 for j in range(5):shard(76,83-6*j,89,79-6*j,6,bone)
 shard(x,y,x-24,y-34,9,ice)
 shard(x+6,y,x-5,y-41,6,bone)
 orb(x,y,17,14,sea)
 shard(x-8,y+6,x+20,y+14+hit*10,7,ice)
 for i in range(3):shard(x+8+i*4,y,x+10+i*4,y+12,3,bone)
 shard(x-4,y-6,x+27,y+3,10,ice)
 shard(x-13,y-8,x-33,y+4,7,ice)
 eye(x+3,y-3,flame)
def bird():
 y=56+bob+4*s
 for i in range(7):
  z=12+i*13
  shard(65,y+9,z+4*s,115-i,10,violet if i%2 else flame)
  line(gold[2],2,(65,y+12),(z,103))
  shard(z,91-i,z-7+5*s,121-i,6,gold)
 for k in [1,-1]:
  for j in range(10):
   z=63+k*(57-j*2)
   h=18+7*j+s*(16-j)+wind*16
   shard(64,y+13,z,h,10,violet if j%2 else flame)
   shard(63,y+13,z-k*8,h+2,5,gold)
  pipe(flame,6,(62,y+9),(63+k*29,y-16),(63+k*46,14+11*s))
  for j in range(5):shard(62+k*9,y+7,62+k*(20+j*4),y+6-j*5,6,rose)
 x=76+11*hit
 orb(65,y+9,14,21,rose)
 pipe(flame,11,(67,y+4),(x,y-16))
 fan(x,y-19,3.4,4.86,6,26,5,gold)
 orb(x,y-18,12,11,flame)
 shard(x+3,y-18,x+19,y-10,6,gold)
 eye(x+3,y-20,bone)
 for j in range(5):shard(55+j*4,y,58+j*4,y+23-abs(j-2)*5,5,gold)
 orb(66,y+8,6,8,violet)
 star(66,y+8,4,bone)
def frame(i,row,col):
 global d,dx,dy,sy,bob,s,stride,wind,hit,spell,f
 f=col
 s=[0,1,.15,-1][f]
 wind=[.25,.65,1,.8][f] if row==2 else 0
 hit=[-.25,.46,1,.23][f] if row==3 else 0
 stride=6*s if row==1 else 3*hit-2*wind
 spell=[.25,.7,1,.48][f] if row==4 else 0
 recoil=[1,.7,.35,.13][f] if row==5 else 0
 death=[.1,.28,.52,.82][f] if row==6 else 0
 dx=round(4*hit-4*wind-5*recoil+stride*.48)
 dy=round(-3*spell-(3 if row==1 and f%2 else 0))
 sy=1-.11*wind-.09*recoil-death
 bob=3*s+3*recoil
 im=Image.new('RGBA',(128,128))
 d=ImageDraw.Draw(im)
 p=[rose,flame,ice,amber,ice,gold][i]
 if wind or spell:
  r=int(17+26*(wind+spell))
  d.ellipse((66-r,60-r,66+r,60+r),outline=p[2],width=2)
  for j in range(8):
   a=j*m.pi/4+f*.28
   star(66+r*m.cos(a),60+r*m.sin(a),3,p)
 [blossom,bull,fish,crab,dragon,bird][i]()
 if spell:
  if i in (0,1,3):
   for j in range(5):
    a=20+22*j
    shard(a,118,a+[14,5,-12][i if i<2 else 2],116-(23+8*(j%3))*spell,7,p)
  elif i==2:
   for j in range(3):d.arc((pt(57+j*7,22),pt(105+j*7,97)),-64,61,fill=p[3],width=2)
  elif i==4:
   for j in range(6):shard(80,53,119,54+10*(j-2)*spell,4,p)
  else:
   fan(68,55,0,6,20,52*spell,5,flame)
   orb(68,55,15*spell,15*spell,gold)
   star(68,55,10*spell,bone)
 if hit>0:
  d.arc((56,25,126,98),-60,50,fill=p[3],width=round(3*hit)+1)
 if recoil:
  star(93,51,10*recoil,bone)
 if death:
  sy=1
  for j in range(19):star(17+j*37%96,117-(j*23+18*f)%91,1+j%3,p)
 a=np.array(im)
 rgb=a[:,:,:3].astype(float)
 mask=a[:,:,3]>0
 glow=(rgb.max(2)>235)&(rgb.mean(2)>137)&mask
 if recoil:rgb+=recoil*55
 # Facet variation and a cool ambient shadow under each plate.
 Y,X=np.indices(mask.shape)
 rgb*=np.where((X*71+Y*137)%43<6,.93,1)[:,:,None]
 rgb*=np.clip(1.09-.20*Y/128,.8,1.1)[:,:,None]
 a[:,:,:3]=np.clip(rgb,0,255)
 em=np.zeros_like(a);em[:,:,3]=255
 em[:,:,:3]=np.where(glow[:,:,None],np.clip((rgb-80)*1.24,0,255),0)
 z=np.array(Image.fromarray((rgb.mean(2)*.55+mask*76).clip(0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.3)),float)
 v,u=np.gradient(z/58)
 n=np.stack([-u,v,np.ones_like(u)],2)
 n=n/np.linalg.norm(n,axis=2)[:,:,None]
 assert not (mask[[0,-1],:].any() or mask[:,[0,-1]].any()),(i,row,col)
 return Image.fromarray(a),Image.fromarray(em),Image.fromarray((127.5+n*127.5).astype('uint8'))
manifest=Path('assets/asset_manifest.json')
data=json.loads(manifest.read_text(encoding='utf-8-sig'))
frames=[]
for i,name in enumerate(names):
 key='hunt_'+name
 sheets=[Image.new(mode,(512,896)) for mode in ('RGBA','RGBA','RGB')]
 for row in range(7):
  for f in range(4):
   for sh,cell in zip(sheets,frame(i,row,f)):sh.paste(cell,(128*f,128*row))
 entry=dict(width=512,height=896,frame_w=128,frame_h=128,hframes=4,vframes=7,
            rows=dict(idle=0,move=1,walk=1,windup=2,charge=2,attack_phys=3,attack=3,attack_magic=4,cast=4,hit=5,death=6))
 for sh,kind,field in zip(sheets,['sheet','emissive','normal'],['path','emissive_path','normal_path']):
  path=out/(key+'_'+kind+'_v2.png')
  sh.save(path)
  entry[field]='res://'+path.as_posix()
 data[key]=entry
 p=Path('resources/enemies/'+key+'.tres')
 p.write_bytes(re.sub('sprite_key = ".*"','sprite_key = "'+key+'"',p.read_text(encoding='utf-8-sig')).encode())
 frames.append(sheets[0])
manifest.write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode())
try:font=ImageFont.truetype('consolab.ttf',11)
except OSError:font=ImageFont.load_default()
previews=[]
for row in range(7):
 for f in range(4):
  panel=Image.new('RGB',(480,330),'#100e21')
  d=ImageDraw.Draw(panel)
  for i,sh in enumerate(frames):
   x=i%3*160;y=i//3*165
   d.rounded_rectangle((x+3,y+3,x+156,y+161),9,fill='#232039',outline='#58435a')
   d.ellipse((x+24,y+119,x+134,y+132),fill='#141125')
   cell=sh.crop((128*f,128*row,128*f+128,128*row+128))
   panel.paste(cell,(x+16,y+3),cell)
   d.text((x+80,y+145),['E   BRIOSA','D   CASCO DE FERRO','C   SERRA DA MARÉ','B   MANDÍBULA DE ÂMBAR','A   DRACO DA GEADA','S   ÚLTIMA AURORA'][i],anchor='mm',fill='#ffdc96',font=font)
  previews.append(panel.resize((960,660),Image.Resampling.NEAREST))
previews[0].save('docs/Cacadas.png')
previews[0].save('docs/Cacadas.gif',save_all=True,append_images=previews[1:],duration=[220]*4+[145]*4+[135]*4+[110]*4+[130]*4+[120]*4+[165]*4,loop=0,disposal=2)

