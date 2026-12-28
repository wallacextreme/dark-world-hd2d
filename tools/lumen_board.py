"""Generate offline pairs from native Godot frames. No colour or exposure edits."""
from pathlib import Path
from zipfile import ZipFile
from PIL import Image, ImageFont, ImageDraw
import json
o=Path('tools/qa_screenshots/lumen')
names=['Estrada','Ruínas Magitek','Coliseu','Santuário','Cisterna','Gruta dos Sinos','Bairro dos Moinhos','Estalagem','Biblioteca','Ferraria','Moinho de cobre','Moinho de grãos','Estufa','Tinturaria','Casa dos relógios','Casa do piloto','Estalagem da neve','Salão das estrelas','Tecelagem','Jardim de inverno','Fosso','Torre']
files=[]
for i,name in enumerate(names):
    for prefix in ['before','after']:
        f=o/f'{prefix}_{i}.png'
        with Image.open(f) as im:
            assert im.size==(1280,720)
            im.verify()
        files.append(f)
    assert files[-2].read_bytes()!=files[-1].read_bytes(), name
html="""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Dark World · Escala e arquitetura</title>
<style>
body{background:#0a131b;color:#f8ead6;font:16px system-ui;margin:3vw auto;width:94%;max-width:2600px}
header{color:#8fcac1;letter-spacing:.15em;font-size:.8em}
h1{font:normal clamp(26px,3.4vw,56px) Georgia;margin:.4em 0}
nav,footer{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
select,button{font:inherit;border:1px solid #436067;background:#152930;color:#ffe4af;border-radius:6px;padding:.55em .9em}
button{cursor:pointer}button:hover{background:#27494d}
section{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:24px 0}
img{display:block;width:100%;aspect-ratio:16/9}
a{color:#ffcb80;line-height:2.4;text-decoration:none}
footer{color:#aabfc2;font-size:.93em}
@media(max-width:850px){section{grid-template-columns:1fr}select{max-width:55vw}}
</style>
<header>DARK WORLD &nbsp; / &nbsp; GODOT 4.4.1</header>
<h1 id="title"></h1>
<nav><button id="prev" aria-label="Área anterior">←</button><select aria-label="Escolha a área" id="area"></select><button id="next" aria-label="Próxima área">→</button><span id="count"></span></nav>
<section><a id="left">Antes<img alt="Antes"></a><a id="right">Depois<img alt="Depois"></a></section>
<footer>Modo Leve · 1280 × 720 · Mesma câmera e mesma semente de geração em cada par. Selecione uma imagem para abrir a captura original.</footer>
<script>
const names=LABELS;
const by=id=>document.getElementById(id);
const select=by('area');
names.forEach((n,i)=>select.add(new Option(n,i)));
function show(i){
 i=(i+names.length)%names.length;
 select.selectedIndex=i;
 by('title').textContent=names[i];
 by('count').textContent=(i+1)+' / '+names.length;
 for(const [id,prefix] of [['left','before'],['right','after']]){
 const link=by(id);link.href=prefix+'_'+i+'.png';link.querySelector('img').src=link.href;
 }
}
select.onchange=()=>show(select.selectedIndex);
by('prev').onclick=()=>show(select.selectedIndex-1);
by('next').onclick=()=>show(select.selectedIndex+1);
show(11);
</script></html>""".replace('LABELS',json.dumps(names,ensure_ascii=False))
(o/'index.html').write_text(html,encoding='utf8')
files.append(o/'index.html')
for title,rows in [('destaques',[11,8,5]),('exteriores',range(7)),('interiores_1',range(7,14)),('interiores_2',range(14,20)),('dungeons',[20,21])]:
    sheet=Image.new('RGB',(1632,515*len(rows)),'#0a131b')
    draw=ImageDraw.Draw(sheet)
    font=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',28)
    for j,i in enumerate(rows):
        for x,mode,label in [(10,'before','Antes'),(822,'after','Depois')]:
            draw.text((x,515*j+11),names[i]+'   /   '+label,font=font,fill='#ffdb9d')
            with Image.open(o/f'{mode}_{i}.png') as im:
                sheet.paste(im.convert('RGB').resize((800,450),Image.Resampling.LANCZOS),(x,515*j+53))
    f=o/(title+'.jpg')
    sheet.save(f,quality=94,subsampling=0)
    files.append(f)
archive=Path('docs/Dark_World_Escala_Arquitetura.zip')
with ZipFile(archive,'w') as z:
    for f in files:z.write(f,f.name)
with ZipFile(archive) as z:assert z.testzip() is None
print('Verified',len(names),'pairs',len(files),'files')

