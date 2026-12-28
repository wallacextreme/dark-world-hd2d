from pathlib import Path
from grid import refs
from PIL import Image
from base64 import b64encode
from html import escape
out=Path('tools/qa_screenshots/arcades')
locations=[
('Mirante do campanário',2,'O calçamento ganhou juntas, relevos e frisos de metal. Compare a base dos edifícios e a distância aparente entre as árvores e a rua.'),
('Ponte das Arcadas',2,'As lanternas marcam as bordas. A névoa separa as árvores dos telhados na margem distante. A referência tem mais níveis de ruas e escadas.'),
('Rua das Arcadas',4,'A porta central leva à tinturaria. Colunas, jardineiras e tecidos projetam sombras sobre a fachada. As duas casas laterais são cenográficas.'),
('Mercado da seda',4,'Os balcões e as bandeirolas enquadram o grupo. Ainda há mais detalhes de reboco e mais variação nas aberturas da rua de referência.'),
('Tinturaria de Dália',3,'A lã pendurada e as três tinas identificam o ofício. A luz âmbar destaca a madeira, com um foco frio no canteiro. O salão de referência é mais profundo.'),
('Câmara dos Astros',13,'A névoa azul separa o arco das rochas e o piso tem um acabamento mais escuro. A referência mostra uma passagem com luz verde.'),
('Travessia do santuário',1,'O caminho elevado conduz ao pátio. A iluminação lateral das margens contrasta com a iluminação de fundo da referência.'),
('Estrela do nascente',13,'Os discos no chão reagem aos passos do grupo. A luz fria dos arcos ajuda a distinguir o fundo do pátio.'),
('Grade lunar',1,'Os três arcos formam uma sequência em torno da porta central. A referência usa uma abertura maior e sombras mais profundas.'),
('Tesouro da Lua',13,'Depois de abrir a grade, siga até o baú sob a estrela giratória. O verde das plantas ilumina as laterais da passagem.')]
def tag(path,alt):
 with Image.open(path) as im:
  mime=im.get_format_mimetype()
  if path.parent==out:assert im.size==(1280,720)
  im.verify()
 return f'<img alt="{escape(alt)}" src="data:{mime};base64,{b64encode(path.read_bytes()).decode()}">'
html="""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Dark World · Rua das Arcadas e Santuário da Lua</title>
<style>body{background:#0b151f;color:#f4eddc;margin:auto;max-width:1680px;padding:4vw;font:17px/1.5 system-ui}h1,h2{font:normal 2.6em Georgia;margin:.35em 0}h2{font-size:1.75em}small,figcaption{color:#f1c580;letter-spacing:.11em;text-transform:uppercase;font-size:.75em}section{border-top:1px solid #38505a;padding:1.6em 0}article{display:grid;grid-template-columns:1fr 1fr;gap:1em}figure{margin:0}img{display:block;width:100%;margin-top:8px;cursor:zoom-in}p{color:#bfd5d8}nav{display:flex;flex-wrap:wrap;gap:.8em;margin:2em 0}a,button{background:#152c36;padding:.5em .8em;color:#ffda99;text-decoration:none;border:1px solid #39555f;border-radius:4px;cursor:pointer}a:hover{background:#2c4350}dialog{background:#071014;border:0;max-width:95vw}dialog img{max-height:82vh;object-fit:contain;cursor:zoom-out}dialog::backdrop{background:#000d}@media(max-width:820px){article{grid-template-columns:1fr}}</style><small>Dark World &nbsp; / &nbsp; Godot 4.4.1 · Leve · 1280 × 720</small><h1>Rua das Arcadas e Santuário da Lua</h1><p>Pico Glacial &nbsp; / &nbsp; Gruta dos Sinos &nbsp; / &nbsp; Acessos</p><p>A partir do Pico Glacial, atravesse a ponte ao sul e siga para oeste até passar pelo mirante. Na gruta, siga para oeste pelo Jardim das Raízes e pela Câmara dos Astros. As imagens de referência servem para avaliar a composição e a luz em ambientes diferentes. Compare a iluminação e a profundidade das capturas do jogo com as imagens de referência. Clique para ampliar.</p><nav>"""
for i,(name,*_) in enumerate(locations):html+=f'<a href="#m{i}">{name}</a>'
html+='</nav>'
for idx,label,prior in [(0,'Mirante do campanário',out.parent/'loft/fixed_7.png'),(5,'Câmara dos Astros',out.parent/'loft/fixed_9.png')]:
 caption='Versão anterior'
 html+=f'<section><h2>{label}</h2><article><figure><figcaption>{caption}</figcaption>'+tag(prior,'Antes')+'</figure><figure><figcaption>Versão atual</figcaption>'+tag(out/f'fixed_{idx}.png','Agora')+'</figure></article></section>'
for i,(name,ref,note) in enumerate(locations):
 source='Final Fantasy Resonance' if ref==13 else 'Octopath Traveler II'
 html+=f'<section id="m{i}"><small>{i+1:02d} / 10</small><h2>{name}</h2><p>{note}</p><article><figure><figcaption>Dark World</figcaption>'+tag(out/f'fixed_{i}.png',name)+f'</figure><figure><figcaption>Referência · {source}</figcaption>'+tag(refs[ref],'Referência de cenário')+'</figure></article></section>'
html+='''<dialog><button>Fechar</button><img alt="Ampliação"></dialog><script>const d=document.querySelector('dialog');for(const im of document.querySelectorAll('figure img'))im.onclick=()=>{d.querySelector('img').src=im.src;d.showModal()};d.onclick=()=>d.close()</script></html>'''
assert html.count('<figure>')==24
(out/'atlas.html').write_text(html,encoding='utf8')
print('PASS 10 scenes, 10 references and 2 before/after comparisons')

from PIL import ImageDraw,ImageFont
for section,city in enumerate(['Rua das Arcadas','Santuário da Lua']):
 sheet=Image.new('RGB',(1650,2640),'#0c1823')
 d=ImageDraw.Draw(sheet)
 d.text((32,15),'Dark World   /   '+city,fill='#f5e4c5',font=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',40))
 for j in range(5):
  i=j+5*section
  label,idx,_=locations[i]
  for k,f in enumerate([out/f'fixed_{i}.png',refs[idx]]):
   caption=label if k==0 else ('Final Fantasy Resonance' if idx==13 else 'Octopath Traveler II')
   x,y=32+802*k,95+506*j
   d.text((x,y),caption,fill='#efc178',font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',24))
   im=Image.open(f).convert('RGB')
   im.thumbnail((780,439),Image.Resampling.LANCZOS)
   sheet.paste(im,(x+(780-im.width)//2,y+45+(439-im.height)//2))
 sheet.save(out/('vila.jpg' if section==0 else 'gruta.jpg'),quality=93)
