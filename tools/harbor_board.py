from pathlib import Path
from grid import refs
from PIL import Image
from base64 import b64encode
from html import escape
out=Path('tools/qa_screenshots/harbor')
locations=[
('Cais central',2,'Chegue pelo mapa-múndi. Siga a rosa dos ventos até o píer entre os dois guindastes. O casario da outra margem serve de cenário.'),
('Píer dos veleiros',2,'Aproxime-se da ponta do píer para ver o movimento dos cascos. As velas listradas e as lanternas destacam o canal central.'),
('Farol do oeste',2,'O arco do lado esquerdo leva à Feira do Leste de Valenfort. Há um baú na extremidade do píer próximo ao farol.'),
('Mercado das docas',4,'Procure Nélio na banca a leste do cais para recuperar a equipe por 30 G. O arco além do mercado leva à estrada.'),
('Feira do Leste',2,'Saia de Valenfort pela ponte do canal e passe pela biblioteca. As bandeiras coloridas levam até o caminho do porto.'),
('Jardim da feira',0,'Ao sul das bancas, procure a rosa dos ventos entre as árvores. Explore a borda do jardim para encontrar um baú.'),
('Posto da estrada',5,'Siga para leste após o antigo fim da estrada. O guindaste marca o posto do comboio. A trilha ainda é mais plana que a da referência.')]
def tag(path,alt):
 with Image.open(path) as im:
  mime=im.get_format_mimetype()
  if path.parent==out:assert im.size==(1280,720)
  im.verify()
 return f'<img alt="{escape(alt)}" src="data:{mime};base64,{b64encode(path.read_bytes()).decode()}">'
html="""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Dark World · Rota das docas</title>
<style>body{background:#0b151f;color:#f4eddc;margin:auto;max-width:1680px;padding:4vw;font:17px/1.5 system-ui}h1,h2{font:normal 2.6em Georgia;margin:.35em 0}h2{font-size:1.75em}small,figcaption{color:#f1c580;letter-spacing:.11em;text-transform:uppercase;font-size:.75em}section{border-top:1px solid #38505a;padding:1.6em 0}article{display:grid;grid-template-columns:1fr 1fr;gap:1em}figure{margin:0}img{display:block;width:100%;margin-top:8px;cursor:zoom-in}p{color:#bfd5d8}nav{display:flex;flex-wrap:wrap;gap:.8em;margin:2em 0}a,button{background:#152c36;padding:.5em .8em;color:#ffda99;text-decoration:none;border:1px solid #39555f;border-radius:4px;cursor:pointer}a:hover{background:#2c4350}dialog{background:#071014;border:0;max-width:95vw}dialog img{max-height:82vh;object-fit:contain;cursor:zoom-out}dialog::backdrop{background:#000d}@media(max-width:820px){article{grid-template-columns:1fr}}</style><small>Dark World &nbsp; / &nbsp; Godot 4.4.1 · Leve · 1280 × 720</small><h1>Rota das docas</h1><p>Valenfort &nbsp; ⇄ &nbsp; Porto de Cinzas &nbsp; ⇄ &nbsp; Estrada do Crepúsculo</p><p>Estas áreas são novas. Compare a iluminação e a profundidade das capturas do jogo com as imagens de referência. Clique para ampliar.</p><nav>"""
for i,(name,*_) in enumerate(locations):html+=f'<a href="#m{i}">{name}</a>'
html+='</nav>'
for i,(name,ref,note) in enumerate(locations):
 html+=f'<section id="m{i}"><small>0{i+1} / 07</small><h2>{name}</h2><p>{note}</p><article><figure><figcaption>Dark World</figcaption>'+tag(out/f'porto_{i}.png',name)+'</figure><figure><figcaption>Referência · Octopath Traveler II</figcaption>'+tag(refs[ref],'Referência de cenário')+'</figure></article></section>'
html+='''<dialog><button>Fechar</button><img alt="Ampliação"></dialog><script>const d=document.querySelector('dialog');for(const im of document.querySelectorAll('figure img'))im.onclick=()=>{d.querySelector('img').src=im.src;d.showModal()};d.onclick=()=>d.close()</script></html>'''
assert html.count('<figure>')==14
(out/'atlas.html').write_text(html,encoding='utf8')
print('PASS 7 game captures and 7 reference panels')
