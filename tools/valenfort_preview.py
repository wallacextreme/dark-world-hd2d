from pathlib import Path
from PIL import Image
frames=[Image.open(f) for f in sorted(Path('tools/leve_frames').glob('*.png'))]
assert len(frames)==60
target=Path('tools/qa_screenshots/caminhada.webp')
frames[0].save(target,save_all=True,append_images=frames[1:],duration=[33,34,33]*20,loop=0,quality=85,method=3)
with Image.open(target) as anim:
 print(anim.n_frames,anim.size)
 assert anim.n_frames==60
