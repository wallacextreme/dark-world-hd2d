from pathlib import Path
from PIL import Image
files=sorted(Path('tools/artisan_frames').glob('*.png'))
assert len(files)==116
frames=[Image.open(f) for f in files]
out=Path('tools/qa_screenshots/artisan/movimento.webp')
frames[0].save(out,save_all=True,append_images=frames[1:],loop=0,method=2,quality=82,duration=50)
print(Image.open(out).n_frames)

