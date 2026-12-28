from pathlib import Path
from grid import refs
from PIL import Image
from base64 import b64encode
from html import escape
out=Path('tools/qa_screenshots/thaw')
locations=[
('Praça do Pico Glacial',2,'As copas em tons de cobre quebram a sequência de pinheiros. O arco azul continua indicando a entrada da gruta ao norte.'),
('Ponte do degelo',5,'A madeira separa o trecho nevado da margem coberta de musgo. A referência usa mais vegetação na transição entre o caminho e a água.'),
('Moinho do poente',4,'A torre circular, as pás listradas e o edifício de madeira criam perfis diferentes. A rua da referência tem mais relevos, saliências e sombras.'),
('Estufa do nascente',4,'Três arcos de vidro iluminam a ponta leste do mercado. Os caixilhos e as plantas ajudam a distinguir a fachada da estufa.'),
('Bairro dos Moinhos',2,'As barracas ficam ao sul da estrada e o rio passa atrás dos moinhos. A cidade da referência ainda tem mais níveis de altura.'),
('Travessia oeste',13,'Duas passarelas ligam a galeria do poente ao jardim. Compare a silhueta dos personagens contra a luz da passagem.'),
('Jardim das Raízes',0,'A copa dourada destaca o centro do jardim. As plantas nas raízes recebem luz verde e a pedra congelada dá lugar ao musgo.'),
('Baú do coro',13,'Ao caminhar para o norte, a árvore perde opacidade para revelar o baú entre os dois focos de luz verde.'),
('Acesso em Valenfort',2,'Na saída oeste, a copa avermelhada enquadra o acesso ao Pico Glacial.'),
('Cais do Porto de Cinzas',4,'O acesso perto da Casa de Mapas recebeu vegetação de margem. Os edifícios ao fundo ainda têm menos variação de formas que os da referência.')]
def tag(path,alt):
 with Image.open(path) as im:
  mime=im.get_format_mimetype()
  if path.parent==out:assert im.size==(1280,720)
  im.verify()
 return f'<img alt="{escape(alt)}" src="data:{mime};base64,{b64encode(path.read_bytes()).decode()}">'
html="""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Dark World · Bairro dos Moinhos</title>
<style>body{background:#0b151f;color:#f4eddc;margin:auto;max-width:1680px;padding:4vw;font:17px/1.5 system-ui}h1,h2{font:normal 2.6em Georgia;margin:.35em 0}h2{font-size:1.75em}small,figcaption{color:#f1c580;letter-spacing:.11em;text-transform:uppercase;font-size:.75em}section{border-top:1px solid #38505a;padding:1.6em 0}article{display:grid;grid-template-columns:1fr 1fr;gap:1em}figure{margin:0}img{display:block;width:100%;margin-top:8px;cursor:zoom-in}p{color:#bfd5d8}nav{display:flex;flex-wrap:wrap;gap:.8em;margin:2em 0}a,button{background:#152c36;padding:.5em .8em;color:#ffda99;text-decoration:none;border:1px solid #39555f;border-radius:4px;cursor:pointer}a:hover{background:#2c4350}dialog{background:#071014;border:0;max-width:95vw}dialog img{max-height:82vh;object-fit:contain;cursor:zoom-out}dialog::backdrop{background:#000d}@media(max-width:820px){article{grid-template-columns:1fr}}</style><small>Dark World &nbsp; / &nbsp; Godot 4.4.1 · Leve · 1280 × 720</small><h1>Bairro dos Moinhos e Jardim das Raízes</h1><p>Pico Glacial &nbsp; / &nbsp; Gruta dos Sinos &nbsp; / &nbsp; Acessos</p><p>Escolha Pico Glacial no mapa-múndi ou siga para oeste pela Rua dos Ofícios de Valenfort ou pela Rua das Velas do porto. As imagens de referência servem para avaliar a composição e a luz em ambientes diferentes. Compare a iluminação e a profundidade das capturas do jogo com as imagens de referência. Clique para ampliar.</p><nav>"""
for i,(name,*_) in enumerate(locations):html+=f'<a href="#m{i}">{name}</a>'
html+='</nav>'
for idx,label,prior in [(0,'Praça do Pico Glacial',out.parent/'alpine/final_0.png'),(5,'Visibilidade na passarela',out/'final_5.png'),(7,'Visibilidade do baú',out/'final_7.png')]:
 caption='Versão anterior' if idx==0 else 'Primeiro teste desta expansão'
 html+=f'<section><h2>{label}</h2><article><figure><figcaption>{caption}</figcaption>'+tag(prior,'Antes')+'</figure><figure><figcaption>Versão atual</figcaption>'+tag(out/f'fixed_{idx}.png','Agora')+'</figure></article></section>'
for i,(name,ref,note) in enumerate(locations):
 source='Final Fantasy Resonance' if ref==13 else 'Octopath Traveler II'
 html+=f'<section id="m{i}"><small>{i+1:02d} / 10</small><h2>{name}</h2><p>{note}</p><article><figure><figcaption>Dark World</figcaption>'+tag(out/f'fixed_{i}.png',name)+f'</figure><figure><figcaption>Referência · {source}</figcaption>'+tag(refs[ref],'Referência de cenário')+'</figure></article></section>'
html+='''<dialog><button>Fechar</button><img alt="Ampliação"></dialog><script>const d=document.querySelector('dialog');for(const im of document.querySelectorAll('figure img'))im.onclick=()=>{d.querySelector('img').src=im.src;d.showModal()};d.onclick=()=>d.close()</script></html>'''
assert html.count('<figure>')==26
(out/'atlas.html').write_text(html,encoding='utf8')
print('PASS 10 scenes, 10 references and 3 before/after comparisons')

from PIL import ImageDraw,ImageFont
for section,city in enumerate(['Bairro dos Moinhos','Jardim das Raízes e rotas']):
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
