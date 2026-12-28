from pathlib import Path
from grid import refs
from PIL import Image
from base64 import b64encode
from html import escape
out=Path('tools/qa_screenshots/deep')
locations=[
('Porto de Cinzas',2,'O arco iluminado ao norte da praça marca a descida. A cidade de referência ainda tem mais desníveis e construções em profundidade.'),
('Antecâmara',1,'A estela à direita explica as duas rodas. Os arcos laterais abrem a vista para a água, enquanto os mosaicos indicam a saída norte.'),
('Sala da comporta',13,'A estrela de cobre e as luzes vermelhas identificam o bloqueio. Compare a área iluminada no centro com a do Templo do Vento.'),
('Oficina oeste',3,'A luz âmbar recorta o guindaste, os caixotes e a roda. A alavanca liga a roda da oficina. A referência tem mais detalhe nas paredes.'),
('Jardim inundado',13,'As algas luminosas e os cogumelos cercam a alavanca leste. A roda retoma o movimento quando o mecanismo é ativado. O contraste da vegetação na referência é mais concentrado.'),
('Galeria do tesouro',1,'Após abrir a comporta, siga para o norte. O arco entre os vitrais leva ao início das Ruínas Magitek.'),
('Ruínas Magitek',13,'O atalho chega antes da primeira divisória. A iluminação azul destaca as novas rodas e as plantas junto à pedra.'),
('Fosso',13,'O primeiro andar mostra a vegetação luminosa nas laterais e o mosaico das marés. As salas mudam de acordo com a região e a função.'),
('Torre',3,'No primeiro andar, os tubos de cobre e os detalhes dourados contrastam com o piso de pedra. A iluminação ainda é mais uniforme que na referência.'),
('Ponte norte',1,'O arco da comporta sai do enquadramento quando o grupo atravessa. Ao fundo, o feixe azul indica o caminho até o tesouro.')]
def tag(path,alt):
 with Image.open(path) as im:
  mime=im.get_format_mimetype()
  if path.parent==out:assert im.size==(1280,720)
  im.verify()
 return f'<img alt="{escape(alt)}" src="data:{mime};base64,{b64encode(path.read_bytes()).decode()}">'
html="""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Dark World · Cisterna das Marés</title>
<style>body{background:#0b151f;color:#f4eddc;margin:auto;max-width:1680px;padding:4vw;font:17px/1.5 system-ui}h1,h2{font:normal 2.6em Georgia;margin:.35em 0}h2{font-size:1.75em}small,figcaption{color:#f1c580;letter-spacing:.11em;text-transform:uppercase;font-size:.75em}section{border-top:1px solid #38505a;padding:1.6em 0}article{display:grid;grid-template-columns:1fr 1fr;gap:1em}figure{margin:0}img{display:block;width:100%;margin-top:8px;cursor:zoom-in}p{color:#bfd5d8}nav{display:flex;flex-wrap:wrap;gap:.8em;margin:2em 0}a,button{background:#152c36;padding:.5em .8em;color:#ffda99;text-decoration:none;border:1px solid #39555f;border-radius:4px;cursor:pointer}a:hover{background:#2c4350}dialog{background:#071014;border:0;max-width:95vw}dialog img{max-height:82vh;object-fit:contain;cursor:zoom-out}dialog::backdrop{background:#000d}@media(max-width:820px){article{grid-template-columns:1fr}}</style><small>Dark World &nbsp; / &nbsp; Godot 4.4.1 · Leve · 1280 × 720</small><h1>Cisterna das Marés</h1><p>Porto de Cinzas &nbsp; / &nbsp; Ruínas Magitek &nbsp; / &nbsp; Terro</p><p>Atravesse o píer central e siga até o arco azul. O painel revela a solução da comporta e mostra a galeria do tesouro. Compare a iluminação e a profundidade das capturas do jogo com as imagens de referência. Clique para ampliar.</p><nav>"""
for i,(name,*_) in enumerate(locations):html+=f'<a href="#m{i}">{name}</a>'
html+='</nav>'
for idx,label in [(6,'Ruínas Magitek'),(7,'Fosso'),(8,'Torre')]:
 html+=f'<section><h2>{label}</h2><article><figure><figcaption>Antes</figcaption>'+tag(out.parent/f'vista/depois_{idx-1}.png','Antes')+'</figure><figure><figcaption>Agora</figcaption>'+tag(out/f'final_{idx}.png','Agora')+'</figure></article></section>'
for i,(name,ref,note) in enumerate(locations):
 source='Final Fantasy Resonance' if ref==13 else 'Octopath Traveler II'
 html+=f'<section id="m{i}"><small>{i+1:02d} / 10</small><h2>{name}</h2><p>{note}</p><article><figure><figcaption>Dark World</figcaption>'+tag(out/f'final_{i}.png',name)+f'</figure><figure><figcaption>Referência · {source}</figcaption>'+tag(refs[ref],'Referência de cenário')+'</figure></article></section>'
html+='''<dialog><button>Fechar</button><img alt="Ampliação"></dialog><script>const d=document.querySelector('dialog');for(const im of document.querySelectorAll('figure img'))im.onclick=()=>{d.querySelector('img').src=im.src;d.showModal()};d.onclick=()=>d.close()</script></html>'''
assert html.count('<figure>')==26
(out/'atlas.html').write_text(html,encoding='utf8')
print('PASS 10 scenes, 10 references and 3 before/after comparisons')

from PIL import ImageDraw,ImageFont
for section,city in enumerate(['Cisterna das Marés','Ruínas e Terro']):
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
 sheet.save(out/('cisterna.jpg' if section==0 else 'terro.jpg'),quality=93)
