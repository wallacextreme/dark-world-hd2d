"""Build an offline comparison using original references and in-engine frames."""
from pathlib import Path
from shutil import copyfile
from PIL import Image, ImageDraw, ImageFont
from zipfile import ZipFile
import json

prior=Path('tools/qa_screenshots/vesper')
out=prior.with_name('patina')
names=['Rua das Arcadas','Valenfort','Porto de Cinzas']
studies=['arcadas.png','valenfort.png','porto.png']
notes=[
'O mosaico ganhou esmalte e filetes metálicos. Repare nos caixilhos e nos reflexos sob os postes. Na referência, as fachadas têm sombras mais profundas e as pedras refletem mais luz.',
'A faixa azul destaca os ornamentos da fonte. A guilda ganhou um frontão sobre a janela. A escadaria e os telhados ao fundo ainda têm silhuetas diferentes das do estudo.',
'A borda de pedra acompanha o cais. A névoa separa as velas do casario iluminado. Na referência, o canal é mais largo e os edifícios distantes têm luzes menores.'
]
html=(prior/'index.html').read_text(encoding='utf-8-sig').replace('Fachadas e luz refletida','Materiais e sombras')
html=html[:html.index('const notes=')]+'const notes='+json.dumps(notes,ensure_ascii=False)+';\n'+html[html.index('const by='):]
(out/'index.html').write_text(html,encoding='utf8')
files=['index.html','final_3.png']
for i,title in enumerate(names):
    copyfile(prior/studies[i],out/studies[i])
    copyfile(prior/f'after_{i}.png',out/f'before_{i}.png')
    copyfile(out/f'final_{i}.png',out/f'after_{i}.png')
    files.extend([studies[i],f'before_{i}.png',f'after_{i}.png'])
    for tag in ['after','before']:
        with Image.open(out/f'{tag}_{i}.png') as im:
            assert im.size==(1280,720)
            im.verify()
    assert (out/f'after_{i}.png').read_bytes()!=(out/f'before_{i}.png').read_bytes()
for mode in ['referencias','evolucao']:
    sheet=Image.new('RGB',(2632,2460),'#0b1420')
    draw=ImageDraw.Draw(sheet)
    def font(n,face='segoeui'):return ImageFont.truetype('C:/Windows/Fonts/'+face+'.ttf',n)
    for i,title in enumerate(names):
        y=i*816+16
        draw.text((24,y),title,font=font(40,'georgia'),fill='#fff3df')
        for j in range(2):
            x=24+1304*j
            label='GODOT  /  ATUAL' if j else ('ESTUDO DE ARTE' if mode=='referencias' else 'GODOT  /  ANTERIOR')
            draw.text((x+1246,y+12),label,font=font(22),fill='#f4bd72',anchor='ra')
            src=f'after_{i}.png' if j else (studies[i] if mode=='referencias' else f'before_{i}.png')
            with Image.open(out/src) as im:
                sheet.paste(im.convert('RGB').resize((1280,720),Image.Resampling.LANCZOS),(x,y+61))
    sheet.save(out/(mode+'.jpg'),quality=95,subsampling=0)
    files.append(mode+'.jpg')
with ZipFile('docs/Dark_World_Materiais_Sombras.zip','w') as z:
    for filename in files:z.write(out/filename,filename)
with ZipFile('docs/Dark_World_Materiais_Sombras.zip') as z:assert z.testzip() is None
print('PASS',len(files),'files')
