from pathlib import Path
from PIL import Image,ImageDraw
refs=sorted(Path("references/OCTOPATHTRAVELER").rglob("OT2*.jpg"))+sorted(Path("references/enemy_visual_research/final_fantasy_resonance").glob("*.png"))[:12]
def grid(files,w,h,n,path):
 out=Image.new("RGB",(n*w,((len(files)+n-1)//n)*h))
 for i,p in enumerate(files):
  im=Image.open(p); im.thumbnail((w,h)); x=i%n*w;y=i//n*h;out.paste(im,(x,y));ImageDraw.Draw(out).text((x,y),str(i))
 out.save(path)
if __name__=="__main__":grid(refs,255,145,4,"tools/ref.jpg")
