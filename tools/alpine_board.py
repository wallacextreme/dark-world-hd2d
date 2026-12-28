from pathlib import Path
from grid import refs
from PIL import Image
from base64 import b64encode
from html import escape
out=Path('tools/qa_screenshots/alpine')
locations=[
('Praça do Pico Glacial',2,'A estrada escura aparece sob a neve. A luz fria destaca a gruta entre as torres e os pinheiros. A cidade de referência tem mais desníveis e uma silhueta mais variada.'),
('Fachada da hospedaria',4,'As vigas escuras e o telhado coberto de neve recortam a fachada contra o bosque. A rua de referência tem mais detalhes de alvenaria.'),
('Hospedaria de Alba',3,'Os beliches e a lareira emolduram a área de descanso. A madeira recebe luz quente. O salão da referência tem mais profundidade.'),
('Observatório',2,'Uma cúpula de cobre e uma luneta identificam o edifício a leste da praça. Compare as luzes das janelas com a iluminação da cidade de referência.'),
('Salão dos astros',1,'A luneta e o modelo planetário ocupam o centro, com as estantes nas laterais. O salão da referência tem uma luz mais difusa.'),
('Entrada da gruta',13,'A inscrição fica à esquerda do sino. A luz âmbar indica os instrumentos, e os cristais azuis marcam o limite do caminho.'),
('Galeria do poente',1,'O arco de pedra enquadra o sino sobre o mosaico. As pontas dos cristais acompanham o abismo central.'),
('Câmara norte',13,'A estrela marca a porta selada. Use a referência para comparar o contraste entre a abertura e as laterais.'),
('Passagem de Valenfort',2,'Depois da relojoaria, siga para oeste até o arco com cristais. Use Enter ou clique no acesso.'),
('Passagem do Porto de Cinzas',4,'Atravesse o píer central e vire à esquerda. Passe pela Casa de Mapas e procure os cristais na extremidade do cais.')]
def tag(path,alt):
 with Image.open(path) as im:
  mime=im.get_format_mimetype()
  if path.parent==out:assert im.size==(1280,720)
  im.verify()
 return f'<img alt="{escape(alt)}" src="data:{mime};base64,{b64encode(path.read_bytes()).decode()}">'
html="""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Dark World · Pico Glacial</title>
<style>body{background:#0b151f;color:#f4eddc;margin:auto;max-width:1680px;padding:4vw;font:17px/1.5 system-ui}h1,h2{font:normal 2.6em Georgia;margin:.35em 0}h2{font-size:1.75em}small,figcaption{color:#f1c580;letter-spacing:.11em;text-transform:uppercase;font-size:.75em}section{border-top:1px solid #38505a;padding:1.6em 0}article{display:grid;grid-template-columns:1fr 1fr;gap:1em}figure{margin:0}img{display:block;width:100%;margin-top:8px;cursor:zoom-in}p{color:#bfd5d8}nav{display:flex;flex-wrap:wrap;gap:.8em;margin:2em 0}a,button{background:#152c36;padding:.5em .8em;color:#ffda99;text-decoration:none;border:1px solid #39555f;border-radius:4px;cursor:pointer}a:hover{background:#2c4350}dialog{background:#071014;border:0;max-width:95vw}dialog img{max-height:82vh;object-fit:contain;cursor:zoom-out}dialog::backdrop{background:#000d}@media(max-width:820px){article{grid-template-columns:1fr}}</style><small>Dark World &nbsp; / &nbsp; Godot 4.4.1 · Leve · 1280 × 720</small><h1>Pico Glacial</h1><p>Vila &nbsp; / &nbsp; Gruta dos Sinos &nbsp; / &nbsp; Acessos</p><p>Escolha Pico Glacial no mapa-múndi ou siga para oeste pela Rua dos Ofícios de Valenfort ou pela Rua das Velas do porto. As imagens de referência servem para avaliar a composição e a luz em ambientes diferentes. Compare a iluminação e a profundidade das capturas do jogo com as imagens de referência. Clique para ampliar.</p><nav>"""
for i,(name,*_) in enumerate(locations):html+=f'<a href="#m{i}">{name}</a>'
html+='</nav>'
for idx,label in [(3,'Observatório'),(4,'Salão dos astros'),(8,'Acesso em Valenfort')]:
 html+=f'<section><h2>{label}</h2><article><figure><figcaption>Primeiro estudo</figcaption>'+tag(out/f'view_{idx}.png','Estudo')+'</figure><figure><figcaption>Versão atual</figcaption>'+tag(out/f'final_{idx}.png','Agora')+'</figure></article></section>'
for i,(name,ref,note) in enumerate(locations):
 source='Final Fantasy Resonance' if ref==13 else 'Octopath Traveler II'
 html+=f'<section id="m{i}"><small>{i+1:02d} / 10</small><h2>{name}</h2><p>{note}</p><article><figure><figcaption>Dark World</figcaption>'+tag(out/f'final_{i}.png',name)+f'</figure><figure><figcaption>Referência · {source}</figcaption>'+tag(refs[ref],'Referência de cenário')+'</figure></article></section>'
html+='''<dialog><button>Fechar</button><img alt="Ampliação"></dialog><script>const d=document.querySelector('dialog');for(const im of document.querySelectorAll('figure img'))im.onclick=()=>{d.querySelector('img').src=im.src;d.showModal()};d.onclick=()=>d.close()</script></html>'''
assert html.count('<figure>')==26
(out/'atlas.html').write_text(html,encoding='utf8')
print('PASS 10 scenes, 10 references and 3 before/after comparisons')

from PIL import ImageDraw,ImageFont
for section,city in enumerate(['Pico Glacial','Gruta e rotas']):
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
 sheet.save(out/('vila.jpg' if section==0 else 'gruta.jpg'),quality=93)
