from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import base64,json
from grid import refs
out=Path("tools/qa_screenshots/artisan")
areas=[('Valenfort', 2, 'As barracas listradas separam a praça das casas ao fundo. As janelas iluminadas agora continuam atrás das árvores. A cidade da referência ainda tem mais variação de altura e de fachada.'), ('Taverna', 3, 'Livros e velas aproximam o primeiro plano da iluminação da lareira. A luz quente se concentra nas mesas, enquanto a entrada continua fria.'), ('Biblioteca', 1, 'O instrumento de astronomia gira ao lado da escrivaninha. A luz do vitral atravessa a sala e encontra as velas. A referência tem mais profundidade entre as colunas.'), ('Forja', 3, 'Os suportes de ferramentas reforçam a função da oficina. O brilho laranja atravessa o ar diante da fornalha. A alvenaria ainda tem padrões mais regulares que os do palácio.'), ('Estrada', 5, 'Rochas cobertas de musgo, folhas caídas e espigas ao vento quebram a linha da estrada. Os feixes de luz marcam intervalos no caminho. Ainda falta a irregularidade do relevo da trilha de referência.'), ('Ruínas Magitek', 13, 'Dois mecanismos giratórios marcam os limites da entrada. Fungos azuis se espalham entre as bases e os condutores. A referência tem mais camadas ao fundo.'), ('Coliseu', 3, 'A estrela de oito pontas ocupa o centro da arena. Ramos de louro decoram as laterais e as folhas se acumulam junto às muretas.'), ('Santuário', 1, 'A esfera suspensa aparece entre os dois portais e a rosa dos ventos acompanha o eixo do piso. O contraste entre os portais ainda domina a iluminação.'), ('Fosso', 13, 'Grupos de cogumelos de alturas diferentes ocupam as bordas da caverna. A luz azul destaca o primeiro plano. O fundo ainda tem áreas vazias em comparação com o templo. Andar 1.'), ('Torre', 1, 'Os instrumentos sobre pedestais alternam com coroas de louros conforme a sala. Há velas nas muretas laterais. A referência apresenta mais detalhes na pedra. Andar 1.')]
ref_names={1:"Octopath Traveler II · Salão",2:"Octopath Traveler II · Cidade",3:"Octopath Traveler II · Palácio",4:"Octopath Traveler II · Praça",5:"Octopath Traveler II · Trilha",0:"Octopath Traveler II · Floresta",13:"Final Fantasy Resonance · Templo do Vento"}
def data(p):
 with Image.open(p) as img:
  mime=img.get_format_mimetype();img.verify()
 return 'data:'+mime+';base64,'+base64.b64encode(p.read_bytes()).decode()
sources={str(i):data(refs[i]) for i in ref_names}
gallery=[]
for i,area in enumerate(areas):
 pair=[out/f'{tag}_{i}.png' for tag in ['antes','depois']]
 assert all(Image.open(im).size==(1280,720) for im in pair)
 gallery.append([*area,*map(data,pair)])
page="""<!doctype html><html lang="pt-BR"><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Dark World · Estudo de cenários</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#0c111b;color:#ede8df;font:16px/1.5 'Segoe UI',sans-serif}main{max-width:1640px;margin:auto;padding:3vw}header,nav,.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center}header,.row{justify-content:space-between}header{border-bottom:1px solid #414252;padding-bottom:18px}small,figcaption{font-size:12px;text-transform:uppercase;letter-spacing:1.6px;color:#e9bc77}h1,h2{font:normal 36px Georgia;margin:6px 0 14px}h2{font-size:27px}nav{padding:22px 0}button,select{background:#151f2d;color:#dadfe8;border:1px solid #344055;padding:9px 13px;font:inherit;border-radius:5px;cursor:pointer}button:hover,button[aria-pressed=true]{background:#eac184;color:#131a2a}section{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:18px 22px}.compare{grid-template-columns:repeat(3,minmax(0,1fr))}article p{margin:4px 0;max-width:none}article{grid-column:1/-1;margin:0;padding:14px 20px;background:#121b2a;border-left:2px solid #ba945f}figure{margin:0;min-width:0}figcaption{margin:0 0 6px}img{width:100%;display:block;cursor:zoom-in}figure div{overflow:hidden;aspect-ratio:16/9;background:#131d2e}img.crop{width:142.86%;margin:-18.75% 0 0 -21.43%}p{color:#bcc7d5;max-width:96ch}footer{border-top:1px solid #414252;margin-top:22px;padding-top:12px;color:#a0afc3;font-size:14px}dialog{background:#0c111b;color:white;border:1px solid #555;max-width:97vw}dialog img{max-height:82vh;object-fit:contain;cursor:zoom-out}dialog::backdrop{background:#03060ce6} @media(max-width:840px){section,.compare{grid-template-columns:1fr}button,select{font-size:14px}h1{font-size:28px}}
</style><main><header><div><small>Dark World &nbsp; / &nbsp; Direção de arte</small><h1>Arquitetura e movimento</h1></div><span>Godot 4.4.1 &nbsp; · &nbsp; Leve &nbsp; · &nbsp; 1280 × 720</span></header><nav id="menu"></nav><div class="row"><h2 id="place"></h2><select id="choice" aria-label="Escolher referência"></select></div>
<section class="compare"><figure><figcaption>Antes</figcaption><img id="prev" alt="Versão anterior"></figure><figure><figcaption>Depois</figcaption><img id="next" alt="Versão atual"></figure>
<figure><figcaption id="caption"></figcaption><div><img id="study" alt="Referência visual"></div></figure>
<article><small>Observações</small><p id="notes"></p><p>Escolha outra referência no menu acima ou clique em uma imagem para ampliar.</p></article></section>
<h2 style="margin-top:32px">Caminhada e combate na estrada</h2>
<section><figure><figcaption>Antes · oito poses e parada direta</figcaption><img alt="Movimento anterior" src="OLDMOVIE"></figure><figure><figcaption>Depois · cadência individual e desaceleração</figcaption><img alt="Movimento atual" id="clip" src="CLIPURL"></figure></section>
<details style="padding:20px 0"><summary style="cursor:pointer">Ver os 60 quadros de caminhada e parada dos cinco heróis</summary><img style="max-width:1536px;cursor:auto" alt="Vael, Lyra, Kael, Sera e Wallace" src="STEPSHEET"></details>
<footer>Clique em uma imagem para ampliar. As capturas usam a mesma posição inicial em cada mapa. Os andares procedurais usam a semente 54632. A prévia de movimento usa 20 quadros por segundo de simulação. As fotos de referência vêm do acervo local e ficam fora do jogo.</footer></main>
<dialog id="zoom"><button onclick="this.parentElement.close()">Fechar</button><img alt="Detalhe ampliado"></dialog>
<script>
const maps=GALLERY, refs=SOURCES, names=NAMES;
const el=id=>document.getElementById(id);
function reference(i){el('choice').value=i;el('study').src=refs[i];el('study').className=Number(i)===13?'crop':'';el('caption').textContent=names[i]}
function show(i){let [name,idx,note,a,b]=maps[i];el('place').textContent=String(i+1).padStart(2,'0')+'  /  '+name;el('prev').src=a;el('next').src=b;el('notes').textContent=note;reference(idx);[...el('menu').children].forEach((n,j)=>n.setAttribute('aria-pressed',i===j))}
for(let [k,v] of Object.entries(names))el('choice').add(new Option(v,k));
el('choice').onchange=e=>reference(e.target.value);
maps.forEach(([name],i)=>{let b=document.createElement('button');b.textContent=name;b.onclick=()=>show(i);el('menu').appendChild(b)});
document.querySelectorAll('figure img').forEach(im=>{im.onclick=()=>{el('zoom').querySelector('img').src=im.src;el('zoom').showModal()}});el('zoom').onclick=()=>el('zoom').close();show(0)
</script></html>"""
for token,obj in [('NAMES',ref_names),('SOURCES',sources),('GALLERY',gallery)]:page=page.replace(token,json.dumps(obj,ensure_ascii=False))
(out/'atlas.html').write_text(page.replace('OLDMOVIE',data(out.parent/'grove/movimento.webp')).replace('STEPSHEET',data(out/'passos.png')).replace('CLIPURL',data(out/'movimento.webp')),encoding='utf8')
# Print-friendly side by side contact sheets.
for part in range(2):
 canvas=Image.new('RGB',(2462,2660),'#0c111b');d=ImageDraw.Draw(canvas)
 def txt(x,y,s,size=23,c='#e9bc77',font='segoeui'):
  d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/'+font+'.ttf',size),fill=c)
 txt(32,20,'Dark World   /   '+['Vila e estrada','Ruínas, Coliseu e Terro'][part],38,'#efe7da','georgia')
 txt(32,88,'ANTES');txt(838,88,'DEPOIS');txt(1644,88,'REFERÊNCIA')
 for j in range(5):
  i=part*5+j;y=140+j*504
  txt(32,y,f'{i+1:02d}   {areas[i][0]}',24)
  for k,tag in enumerate(['antes','depois']):
   im=Image.open(out/f'{tag}_{i}.png');canvas.paste(im.resize((784,441),Image.Resampling.LANCZOS),(32+806*k,y+42))
  idx=areas[i][1]
  txt(1644,y,ref_names[idx],23)
  im=Image.open(refs[idx]).convert("RGB")
  im.thumbnail((784,441),Image.Resampling.LANCZOS)
  canvas.paste(im,(1644+(784-im.width)//2,y+42+(441-im.height)//2))
 canvas.save(out/f'painel_{part+1}.jpg',quality=94)
