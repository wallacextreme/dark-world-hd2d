from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import base64,json
from grid import refs
out=Path("tools/qa_screenshots/grove")
areas=[
("Valenfort",2,"A janela iluminada no telhado e as copas mais largas recortam a praça contra o céu. Na referência, há mais construções em planos sucessivos."),
("Taverna",3,"As vigas emolduram a prateleira. Lanternas de vidro e heras interrompem as linhas retas da madeira. O brilho continua concentrado na lareira e no balcão."),
("Biblioteca",1,"As heras acompanham as colunas. As pequenas lanternas dão escala aos arcos sem cobrir os livros nem a mesa central."),
("Forja",3,"Os suportes de madeira separam as bancadas, e uma nova abóbada enquadra o brasão. A vegetação fica nas bordas, longe da fornalha."),
("Estrada",5,"A cerca contínua deu lugar a intervalos entre pedra, vegetação baixa e madeira. Samambaias e capins formam grupos irregulares. A trilha de referência ainda tem mais variações de relevo e de luz."),
("Ruínas Magitek",13,"A vegetação cobre partes dos arcos e se acumula junto às pedras. Os condutores azuis mantêm a entrada visível."),
("Coliseu",3,"Muretas, pilares e folhagens delimitam os cantos. O centro continua livre para o combate e a aproximação da câmera."),
("Santuário",1,"Os novos pilares e as heras emolduram os portais. As plantas baixas e os parapeitos acompanham o limite da praça."),
("Fosso",13,"A folhagem se intercala com pedra e cristal. As plantas próximas à câmera recebem menos luz que as formações do fundo. A imagem mostra o primeiro andar."),
("Torre",1,"Nas laterais da passagem, lanternas, heras e muretas criam uma sequência de detalhes em diferentes alturas. A imagem mostra o primeiro andar.")]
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
<section><figure><figcaption>Antes · quatro poses por passada</figcaption><img alt="Movimento anterior" src="OLDMOVIE"></figure><figure><figcaption>Depois · oito poses por passada</figcaption><img alt="Movimento atual" id="clip" src="CLIPURL"></figure></section>
<details style="padding:20px 0"><summary style="cursor:pointer">Ver os 40 quadros de caminhada dos cinco heróis</summary><img style="max-width:1024px;cursor:auto" alt="Vael, Lyra, Kael, Sera e Wallace" src="STEPSHEET"></details>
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
(out/'atlas.html').write_text(page.replace('OLDMOVIE',data(out.parent/'atlas/movimento.webp')).replace('STEPSHEET',data(out/'passos.png')).replace('CLIPURL',data(out/'movimento.webp')),encoding='utf8')
# Print-friendly side by side contact sheets.
for part in range(2):
 canvas=Image.new('RGB',(1656,2660),'#0c111b');d=ImageDraw.Draw(canvas)
 def txt(x,y,s,size=23,c='#e9bc77',font='segoeui'):
  d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/'+font+'.ttf',size),fill=c)
 txt(32,20,'Dark World   /   '+['Vila e estrada','Ruínas, Coliseu e Terro'][part],38,'#efe7da','georgia')
 txt(32,88,'ANTES');txt(838,88,'DEPOIS')
 for j in range(5):
  i=part*5+j;y=140+j*504
  txt(32,y,f'{i+1:02d}   {areas[i][0]}',24)
  for k,tag in enumerate(['antes','depois']):
   im=Image.open(out/f'{tag}_{i}.png');canvas.paste(im.resize((784,441),Image.Resampling.LANCZOS),(32+806*k,y+42))
 canvas.save(out/f'painel_{part+1}.jpg',quality=94)
