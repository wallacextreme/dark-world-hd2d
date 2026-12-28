from grid import *
from PIL import ImageFont
root=Path("tools/qa_screenshots")
board=Image.new("RGB",(2000,1430),"#10141f")
draw=ImageDraw.Draw(board)
def caption(x,y,t,size=25,color="#f6e5c4"):
 draw.text((x,y),t,fill=color,font=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",size))
caption(36,18,"DARK WORLD    /    Valenfort",40)
caption(36,84,"Exploração e combate    •    Godot 4.4.1    /    Ultra    /    1280 × 720",23,"#adc1d9")
for i,title in enumerate(["Praça à noite","Terraço em combate"]):
 y=144+640*i
 caption(36,y,title,29)
 for j,id in enumerate(["final","vitral"]):
  x=36+972*j
  caption(x,y+52,["ANTES","DEPOIS"][j],20,"#9bc6ed")
  im=Image.open(root/(id+"_"+["vila","combate"][i]+".png"))
  assert im.size==(1280,720)
  board.paste(im.resize((944,531),Image.Resampling.LANCZOS),(x,y+84))
board.save(root/"valenfort_hd2d.png")
html="""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Dark World | Arquitetura e movimento</title>
<style>body{background:#0e111c;color:#e7edf7;font:17px/1.5 Segoe UI,sans-serif;margin:4vw}h1,h2{font-family:Georgia;color:#ffe2a6;font-weight:400}h1{font-size:42px}main{display:grid;grid-template-columns:1fr 1fr;gap:2vw}img{display:block;width:100%;margin-top:10px}figure{margin:0}figcaption{color:#9fc6ea}p{max-width:80ch}aside{aspect-ratio:16/9;overflow:hidden;margin-top:10px}aside img{width:142.86%;margin:-18.75% 0 0 -21.43%}section{margin:45px 0} @media(max-width:700px){main{display:block}figure{margin:18px 0}}</style>
<h1>Dark World · Valenfort</h1><p>Capturas do Godot em 1280 × 720. Clique nas imagens para abrir os arquivos originais. As referências são para estudo e ficam fora do jogo.</p>"""
for i,name in enumerate(["vila","combate"]):
 html+="<section><h2>"+["01 &nbsp; Praça à noite","02 &nbsp; Combate no terraço"][i]+"</h2><main>"
 for tag,title in [("final","Dark World · Versão anterior"),("vitral","Dark World · Revisão de cenários")]:
  file=tag+"_"+name+".png"
  html+=f'<figure><figcaption>{title}</figcaption><a href="{file}"><img alt="{title}" src="{file}"></a></figure>'
 for idx in ([2,4] if i==0 else [5,13]):
  file="../../"+refs[idx].as_posix()
  title="Final Fantasy Resonance · Templo do Vento" if idx==13 else "Octopath Traveler II · "+["","","Cidade noturna","","Escala da praça","Campo de batalha"][idx]
  img=f'<img alt="{title}" src="{file}">'
  if idx==13:img="<aside>"+img+"</aside>"
  html+=f'<figure><figcaption>{title}</figcaption><a href="{file}">{img}</a></figure>'
 html+="</main><p>"+["As varandas, os toldos e os estandartes dividem a fachada em planos. O desenho circular do calçamento acompanha a fonte. Em Octopath II, as construções ainda têm silhuetas mais variadas.","A vegetação enquadra os cantos e o piso distingue a arena da rua. Nas referências, a luz se concentra mais nos combatentes e as figuras ocupam uma parte menor da tela."][i]+"</p></section>"
html+='<h2>03 &nbsp; Travessia da praça</h2><img style="max-width:960px" src="caminhada.webp" alt="Grupo caminhando junto à fonte"><p>Prévia no modo Leve, antes da calibração final dos reflexos. 60 quadros do Godot a 30 quadros por segundo de simulação. A reprodução não mede o desempenho em tempo real.</p>'
html+='<a style="color:#f8d395" href="vitral_leve.png">Ver o combate no modo Leve</a></html>'
(root/"valenfort_hd2d.html").write_text(html,encoding="utf8")
