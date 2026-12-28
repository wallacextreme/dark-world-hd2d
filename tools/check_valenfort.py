from pathlib import Path
import re
from PIL import Image
p=Path("tools/qa_screenshots/valenfort_hd2d.html")
links=set(re.findall('(?:href|src)="([^"]+)"',p.read_text(encoding='utf8')))
for link in links:
 im=Image.open(p.parent/link)
 print(link[-35:],im.size,getattr(im,'n_frames',1))
 im.verify()
im=Image.open(p.with_suffix('.png'))
im.thumbnail((1080,800)); im.save(p.parent/'verificacao_valenfort.png')
