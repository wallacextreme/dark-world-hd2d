from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from zipfile import ZipFile
o=Path('tools/qa_screenshots/relief')
labels={0:'Estrada',1:'Ruínas Magitek',2:'Coliseu',3:'Santuário',4:'Cisterna',5:'Gruta dos Sinos',6:'Bairro dos Moinhos',7:'Estalagem',8:'Biblioteca',9:'Ferraria',11:'Moinho de grãos',12:'Estufa',20:'Fosso',21:'Torre'}
html="""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Dark World · Além das cidades</title>
<style>body{background:#0b111e;color:#efe6d5;font:16px system-ui;margin:4vw}h1,h2{font:normal 2em Georgia}h2{font-size:1.45em;margin:2em 0 .4em}section{display:grid;grid-template-columns:1fr 1fr;gap:1vw}a{color:#ffc785;text-decoration:none;line-height:2}img{display:block;width:100%}nav{display:flex;gap:1em;flex-wrap:wrap}header{color:#9ccac8;letter-spacing:.12em} @media(max-width:640px){section{display:block}}</style>
<header>DARK WORLD &nbsp; / &nbsp; GODOT 4.4.1</header><h1>Além das cidades</h1><p>14 vistas no modo Leve, com a mesma câmera em cada par. Selecione uma imagem para abrir em tamanho original.</p><nav>"""
html+=''.join(f'<a href="#m{i}">{n}</a>' for i,n in labels.items())+'</nav>'
files=[]
for i,n in labels.items():
    html+=f'<h2 id="m{i}">{n}</h2><section>'
    for mode,title in [('before','Anterior'),('after','Atual')]:
        f=o/f'{mode}_{i}.png'
        with Image.open(f) as im:
            assert im.size==(1280,720)
            im.verify()
        files.append(f)
        html+=f'<a href="{f.name}">{title}<img loading="lazy" src="{f.name}" alt="{n} · {title}"></a>'
    assert files[-2].read_bytes()!=files[-1].read_bytes()
    html+='</section>'
(o/'index.html').write_text(html+'</html>',encoding='utf8')
sheet=Image.new('RGB',(1632,1545),'#0b111e')
draw=ImageDraw.Draw(sheet)
font=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',29)
for row,i in enumerate([6,5,2]):
    y=row*515
    for x,mode,title in [(10,'before','Anterior'),(822,'after','Atual')]:
        draw.text((x,y+11),labels[i]+'   /   '+title,font=font,fill='#ffdb9d')
        with Image.open(o/f'{mode}_{i}.png') as im:
            sheet.paste(im.convert('RGB').resize((800,450),Image.Resampling.LANCZOS),(x,y+53))
sheet.save(o/'destaques.jpg',quality=94)
with ZipFile('docs/Dark_World_Outras_Areas.zip','w') as z:
    for f in files+[o/'index.html',o/'destaques.jpg']: z.write(f,f.name)
with ZipFile('docs/Dark_World_Outras_Areas.zip') as z: assert z.testzip() is None
print('Verified',len(files),'frames')

