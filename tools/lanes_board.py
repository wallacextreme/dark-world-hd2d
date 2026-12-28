from pathlib import Path
from grid import refs
from PIL import Image
from base64 import b64encode
from html import escape
out=Path('tools/qa_screenshots/lanes')
locations=[
('A travessia',2,'Siga pelo píer central até o outro lado da baía. O antigo casario de fundo deu lugar a uma rua com duas entradas. A cidade de referência ainda tem mais desníveis entre os bairros.'),
('Rua das Velas · oeste',2,'A estrela de oito pontas identifica a Casa de Mapas. A iluminação âmbar separa a entrada do calçamento azulado. A referência distribui essas luzes por mais planos.'),
('Rua das Velas · leste',4,'A Tecelagem fica sob o toldo vinho, perto do guindaste. A fachada usa faixas de tecido para indicar o ofício. A referência tem mais variação entre as janelas.'),
('Casa de Mapas',1,'Visite Dália na bancada com a carta náutica e o globo. A maquete do veleiro fica entre as estantes. A sala tem um pé-direito mais baixo que o salão de referência.'),
('Tecelagem',3,'Observe o tear à esquerda e os fardos à direita. A luz quente destaca o tecido. O salão de referência tem mais camadas de luz indireta.'),
('Rua dos Ofícios · relojoaria',2,'Siga para oeste depois da forja. O mostrador no alto da porta identifica a oficina de Baltasar. As árvores e os lampiões em primeiro plano enquadram a fachada.'),
('Rua dos Ofícios · botica',4,'A primeira porta depois da forja tem toldos verdes e floreiras. O canteiro delimita a passagem para a alameda. Na referência, as fachadas têm maior variedade de proporções.'),
('Alameda do jardim',5,'Volte pela rua ao sul da praça para contornar os canteiros. As folhas e as copas quebram a repetição da pedra. A trilha da referência tem mais variação no terreno.'),
('Relojoaria',3,'Os pêndulos de latão e os mostradores claros ocupam a parede do fundo. A iluminação quente se concentra no centro e o azul marca a saída.'),
('Botica',13,'Use a imagem do Templo do Vento para comparar a iluminação verde. A luz na botica recorta folhas, frascos e o vitral. A cena de referência tem sombras mais profundas.')]
def tag(path,alt):
 with Image.open(path) as im:
  mime=im.get_format_mimetype()
  if path.parent==out:assert im.size==(1280,720)
  im.verify()
 return f'<img alt="{escape(alt)}" src="data:{mime};base64,{b64encode(path.read_bytes()).decode()}">'
html="""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Dark World · Rua das Velas e Rua dos Ofícios</title>
<style>body{background:#0b151f;color:#f4eddc;margin:auto;max-width:1680px;padding:4vw;font:17px/1.5 system-ui}h1,h2{font:normal 2.6em Georgia;margin:.35em 0}h2{font-size:1.75em}small,figcaption{color:#f1c580;letter-spacing:.11em;text-transform:uppercase;font-size:.75em}section{border-top:1px solid #38505a;padding:1.6em 0}article{display:grid;grid-template-columns:1fr 1fr;gap:1em}figure{margin:0}img{display:block;width:100%;margin-top:8px;cursor:zoom-in}p{color:#bfd5d8}nav{display:flex;flex-wrap:wrap;gap:.8em;margin:2em 0}a,button{background:#152c36;padding:.5em .8em;color:#ffda99;text-decoration:none;border:1px solid #39555f;border-radius:4px;cursor:pointer}a:hover{background:#2c4350}dialog{background:#071014;border:0;max-width:95vw}dialog img{max-height:82vh;object-fit:contain;cursor:zoom-out}dialog::backdrop{background:#000d}@media(max-width:820px){article{grid-template-columns:1fr}}</style><small>Dark World &nbsp; / &nbsp; Godot 4.4.1 · Leve · 1280 × 720</small><h1>Rua das Velas e Rua dos Ofícios</h1><p>Porto de Cinzas &nbsp; / &nbsp; Valenfort</p><p>O píer central agora continua até a outra margem. As demais áreas são novas. Compare a iluminação e a profundidade das capturas do jogo com as imagens de referência. Clique para ampliar.</p><nav>"""
for i,(name,*_) in enumerate(locations):html+=f'<a href="#m{i}">{name}</a>'
html+='</nav><section><h2>Píer central no mesmo enquadramento</h2><article><figure><figcaption>Antes</figcaption>'+tag(out.parent/'harbor/porto_1.png','Píer anterior')+'</figure><figure><figcaption>Agora</figcaption>'+tag(out/'final_0.png','Píer atual')+'</figure></article></section>'
for i,(name,ref,note) in enumerate(locations):
 source='Final Fantasy Resonance' if ref==13 else 'Octopath Traveler II'
 html+=f'<section id="m{i}"><small>{i+1:02d} / 10</small><h2>{name}</h2><p>{note}</p><article><figure><figcaption>Dark World</figcaption>'+tag(out/f'final_{i}.png',name)+f'</figure><figure><figcaption>Referência · {source}</figcaption>'+tag(refs[ref],'Referência de cenário')+'</figure></article></section>'
html+='''<dialog><button>Fechar</button><img alt="Ampliação"></dialog><script>const d=document.querySelector('dialog');for(const im of document.querySelectorAll('figure img'))im.onclick=()=>{d.querySelector('img').src=im.src;d.showModal()};d.onclick=()=>d.close()</script></html>'''
assert html.count('<figure>')==22
(out/'atlas.html').write_text(html,encoding='utf8')
print('PASS 10 scenes, 10 references and pier comparison')

from PIL import ImageDraw,ImageFont
for section,city in enumerate(['Porto de Cinzas','Valenfort']):
 sheet=Image.new('RGB',(1650,2640),'#0c1823')
 d=ImageDraw.Draw(sheet)
 d.text((32,15),'Dark World   /   '+city,fill='#f5e4c5',font=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',40))
 for j in range(5):
  i=j+5*section
  label,idx,_=locations[i]
  for k,f in enumerate([out/f'final_{i}.png',refs[idx]]):
   caption=label if k==0 else ('Final Fantasy Resonance' if idx==13 else 'Octopath Traveler II')
   x,y=32+802*k,95+506*j
   d.text((x,y),caption,fill='#efc178',font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',24))
   im=Image.open(f).convert('RGB')
   im.thumbnail((780,439),Image.Resampling.LANCZOS)
   sheet.paste(im,(x+(780-im.width)//2,y+45+(439-im.height)//2))
 sheet.save(out/('porto.jpg' if section==0 else 'valenfort.jpg'),quality=93)
