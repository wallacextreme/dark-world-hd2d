"""Build an offline comparison using original references and in-engine frames."""
from pathlib import Path
from shutil import copyfile
from PIL import Image, ImageDraw, ImageFont
from zipfile import ZipFile
import json

prior=Path('tools/qa_screenshots/gilded')
out=prior.with_name('vesper')
names=['Rua das Arcadas','Valenfort','Porto de Cinzas']
studies=['arcadas.png','valenfort.png','porto.png']
notes=[
'As vitrines têm profundidade e a luz âmbar alcança as colunas e o calçamento. Compare as janelas dos telhados laterais e a vegetação pendente com a ilustração.',
'Roseiras contornam o portal da guilda. Os balcões ganharam tecido bordado e há um viaduto atrás da praça. A silhueta dos telhados e a escadaria da ilustração continuam diferentes.',
'O casario e as arcadas agora ocupam planos diferentes atrás da ponte. A vegetação baixa deixa as redes e cordas visíveis. O canal continua mais estreito e os barcos mais próximos do que na ilustração.'
]
html=(prior/'index.html').read_text(encoding='utf-8-sig').replace('</footer>', '<a href="final_3.png">Vista do píer</a></footer>')
html=html[:html.index('const notes=')]+'const notes='+json.dumps(notes,ensure_ascii=False)+';\n'+html[html.index('const by='):]
html=html.replace('Luz e materiais','Fachadas e luz refletida').replace('0 50% 0 0','0 100% 0 0').replace('left:50%','left:0').replace('value="50"','value="0"').replace('Arraste o controle para comparar as capturas.', 'O painel da direita começa na versão atual. Arraste o controle para revelar a captura da rodada anterior.')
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
with ZipFile('docs/Dark_World_Fachadas.zip','w') as z:
    for filename in files:z.write(out/filename,filename)
with ZipFile('docs/Dark_World_Fachadas.zip') as z:assert z.testzip() is None
print('PASS',len(files),'files')
