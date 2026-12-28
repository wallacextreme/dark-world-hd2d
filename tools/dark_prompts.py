from pathlib import Path
import ast, base64, json
from html import escape
from PIL import Image
root=Path(__file__).resolve().parent
dest=root.parent/'docs'
dest.mkdir(exist_ok=True)
master="""Use a captura anexada de Dark World como guia de composição. Gere uma única imagem horizontal 16:9 de um RPG de fantasia original em HD-2D. Mantenha exatamente o enquadramento, a câmera elevada em três quartos, a escala, os limites do piso e as posições de portas, pontes, baús, mecanismos e caminhos. Preserve os personagens originais, seus rostos, roupas, proporções e pixels nítidos. Remova apenas a interface e os textos da tela.

{detail}

Trate o cenário como uma maquete 3D artesanal com texturas pintadas em pequenos agrupamentos de pixels. Concentre o detalhe nas bordas e pontos de interesse. Deixe o piso de circulação legível. Preserve o horário da captura. Use luz principal coerente, sombras de contato sob objetos, penumbra suave e reflexos discretos só em materiais apropriados. Separe primeiro plano, área jogável nítida e fundo com contraste decrescente. A névoa fica atrás do grupo. Não obstrua passagens nem invente saídas. Evite excesso de brilho, plástico, microtexturas fotográficas, desfoque sobre o jogador, personagens extras, logotipos, letras e marcas d’água."""
texture="""Gere uma textura quadrada de cor base para um RPG HD-2D original. Material: {detail}. Vista perpendicular à superfície, sem perspectiva, preenchendo o quadro inteiro. Repetição contínua e sem emendas nos dois eixos, com bordas opostas compatíveis. Pinte formas legíveis de longe, variação tonal em pequenos blocos de pixels e detalhes finos só onde há desgaste. Aparência fosca e iluminação neutra uniforme. Sem sombras projetadas, oclusão pintada, reflexos, brilhos, vinheta, moldura, objetos soltos, texto, símbolos únicos ou grandes manchas que denunciem a repetição. Entregue apenas uma imagem de albedo, sem prévia 3D ou prancha de materiais."""
scenes="""arcades 2|Rua das Arcadas|Diferencie os sobrados com vigas encaixadas, reboco ocre e verde-sálvia, telhas de ardósia sobrepostas e jardineiras irregulares. Mostre o peso dos andares sobre as colunas. Destaque a entrada da tinturaria com tecidos índigo e açafrão, iluminados pelas janelas. Conserve o medalhão central e as bordas metálicas da via.
arcades 1|Ponte das Arcadas|Mostre as pedras da borda, o bronze envelhecido das lanternas e as bandeirolas. Deixe uma abertura entre as copas para ver a margem distante em azul-acinzentado.
arcades 3|Mercado da seda|Dê espessura às lonas listradas, costuras irregulares e pequenas dobras. Diferencie caixas, cestos e frutas pelas silhuetas. Reserve o maior contraste para a faixa de circulação diante das lojas.
arcades 4|Tinturaria de Dália|Diferencie os três banhos de pigmento. Pinte ripas úmidas, aros de cobre e meadas penduradas com fios agrupados. A luz quente atravessa a lã e uma luz fria lateral recorta as folhas.
arcades 0|Mirante do campanário|Realce o friso entre as lajes e as pedras gastas da escada. Separe os telhados em alturas diferentes atrás da torre com névoa azul. Mantenha os acessos laterais.
vista 0|Valenfort|Crie uma silhueta urbana em camadas. Varie mansardas, chaminés de cerâmica e beirais. Alterne janelas apagadas e âmbar. Mostre musgo no encontro entre a pedra e a madeira.
lanes 5|Rua dos Ofícios|Destaque a relojoaria com latão acetinado, mostrador de esmalte e pequenas engrenagens. Preserve a posição da porta e o contraste com a rua fria.
lanes 6|Botica|Use vidro esverdeado, ervas secas sob o beiral e gavetas escuras visíveis pela janela. Concentre a vegetação nos cantos da entrada.
vista 1|Taverna|Realce madeira de carvalho polida pelo uso, pequenas brasas na lareira, metal escurecido e frisos de tecido vinho. Mantenha o balcão e as mesas separados por caminhos claros.
vista 2|Biblioteca|Crie profundidade entre as estantes com lombadas de couro e douração desgastada. Use luz lateral com poeira suspensa e reflexo suave no piso.
vista 3|Forja|Contraste tijolos chamuscados, carvão e aço martelado. Deixe a fornalha como fonte quente dominante e use uma borda fria nas ferramentas.
harbor 0|Porto de Cinzas|Realce o calçamento úmido do cais, sal nas juntas, cordas grossas e guindastes de madeira. Recorte mastros e telhados distantes em névoa marítima. Reflexos quebrados das lanternas na água escura.
harbor 1|Píer dos veleiros|Mostre tábuas gastas com cravos de ferro, cordame sob tensão, remendos nas velas listradas e espuma rente ao casco. Preserve os limites do píer.
harbor 2|Farol do oeste|Pinte reboco castigado pelo sal e aros de bronze oxidado. O facho atravessa a neblina distante, sem lavar a imagem nem cobrir o baú.
lanes 1|Rua das Velas|Destaque a estrela de oito pontas da Casa de Mapas e sua luz quente. Varie as texturas das fachadas e mantenha a rua azulada.
lanes 3|Casa de Mapas|Detalhe a maquete de veleiro, cartas náuticas sem palavras, globo e instrumentos de latão. Separe a bancada das prateleiras com luz indireta.
lanes 4|Tecelagem|Mostre os fios verticais do tear em grupos nítidos, rolos de lã, trama irregular e sombras sob os fardos.
thaw 0|Pico Glacial|Mostre neve acumulada a favor do vento sobre telhados, ramos de pinheiro e pedras. Contraste folhas de cobre com neve azul. Mantenha o arco da gruta como foco secundário.
alpine 1|Hospedaria de Alba|Pinte traves de pinho, encaixes, neve nos beirais e luz da lareira nas vidraças. Separe a hospedaria da floresta escura.
alpine 3|Observatório|Realce a cúpula de cobre com pátina nas juntas, rebites e uma luneta com anéis de latão. Use luz fria nas partes altas e âmbar na entrada.
thaw 1|Ponte do degelo|Diferencie a margem nevada da margem de musgo. Desenhe pequenas ondulações na correnteza, espuma junto às pedras e ripas úmidas sob as lanternas.
thaw 4|Bairro dos Moinhos|Dê profundidade ao rio atrás dos dois moinhos. Mantenha livres as pás e os acessos. Use copas assimétricas e folhagem esparsa junto ao mercado.
loft 0|Moinho do Trigo|Preserve o toldo vermelho. Pinte alvenaria curva com cal gasta, juntas irregulares, lona costurada e madeira escurecida nos eixos.
loft 1|Sala de moagem|Destaque os sulcos das mós, os dentes das engrenagens e o trigo na moega. Um feixe quente revela a farinha em suspensão atrás do grupo.
loft 3|Moinho de Cobre|Mostre pátina junto às soldas, luz âmbar no manômetro e reflexos frios nos tubos. Preserve as conexões mecânicas e a posição das engrenagens.
loft 4|Estufa|Enfatize os arcos de vidro com reflexos suaves e caixilhos de cobre. O toldo verde distingue a porta. Varie a densidade das folhas atrás das vidraças.
loft 5|Canteiros de Íris|Crie folhas translúcidas em três escalas, caules inclinados, treliças e flores pequenas. Luz difusa verde-dourada, sem saturar os personagens.
vista 4|Estrada do aqueduto|Sobreponha samambaias de primeiro plano, trilha de terra batida, aqueduto antigo coberto de hera e coníferas distantes. Deixe a trilha aberta.
deep 2|Cisterna das Marés|Pinte marcas de nível da água na pedra, algas discretas, bronze corroído e reflexos esverdeados. Preserve a comporta e seus mecanismos.
vista 5|Ruínas Magitek|Contraste basalto fraturado e metal antigo com veios de energia azul. Use a luz das fendas como guia sutil sem criar novos mecanismos.
alpine 5|Gruta dos Sinos|Destaque o sino de bronze contra o gelo azulado. Mostre cristais translúcidos de tamanhos variados nas laterais, rachaduras finas e profundidade no abismo.
thaw 6|Jardim das Raízes|Destaque a árvore dourada com luz filtrada entre ramos, raízes contornando as lajes e plantas bioluminescentes em grupos irregulares. Preserve o caminho ao baú.
arcades 5|Câmara dos Astros|Use névoa azul atrás dos arcos e bronze gasto no mecanismo planetário. Mantenha nítida a passagem elevada a oeste.
arcades 7|Santuário da Lua|Dê profundidade ao pátio de basalto. Conserve as estrelas no piso exatamente no mesmo lugar, com bordas de latão, e diferencie as cores que indicam o estado do enigma.
arcades 8|Grade lunar|Preserve os três arcos, a grade fechada e as proporções da estrela central. Pinte incrustações de cristal, argamassa úmida e sombras graduais nos nichos.
arcades 9|Tesouro da Lua|Use um ponto de luz âmbar no baú, vegetação azul-esverdeada nas laterais e uma estrela de metal sobre o altar. Deixe o centro livre e legível."""
mats="""Calçamento|lajes de calcário cinza quente em fiadas deslocadas, juntas finas, cantos gastos e musgo esparso
Basalto|basalto azul-escuro da dungeon, fraturas minerais discretas e pontinhos de mica
Carvalho|tábuas de carvalho medieval castanho, veios longitudinais, nós pequenos e bordas gastas
Píer|ripas de pinho acinzentado pelo sal, fibras levantadas e manchas pequenas de sal seco
Telhado|telhas de ardósia índigo em fileiras sobrepostas e deslocadas, pequenas lascas e variações entre telhas
Reboco|reboco de cal em ocre claro, granulação delicada e pequenas fissuras superficiais
Cobre|chapas de cobre envelhecido com pátina turquesa concentrada nas juntas e rebites espaçados
Neve|neve compactada azul-clara, crostas finas de gelo e grãos discretos sem pegadas
Musgo|tapete de musgo verde oliva com pequenos tufos, líquens e solo visível nas frestas
Seda|tecido de seda vinho com padrão pequeno de losangos bordados em fio ocre, trama visível sem dobras"""
items=[]
for line in scenes.splitlines():
 key,title,detail=line.split('|')
 k,i=key.split()
 tag={'arcades':'fixed','loft':'fixed','thaw':'fixed','vista':'depois'}.get(k,'final')
 path=root/'qa_screenshots'/k/f'{tag}_{i}.png'
 with Image.open(path) as im:im.verify()
 items.append((title,master.format(detail=detail),path))
for line in mats.splitlines():
 title,detail=line.split('|')
 items.append(('Textura · '+title,texture.format(detail=detail),None))
(dest/'Dark_World_Prompts.txt').write_text('DARK WORLD   /   DIREÇÃO DE ARTE\n\n'+ '\n\n'.join(f'{i:02}   {name}\n{path.relative_to(root.parent) if path else "Quadrada, sem captura"}\n\n{prompt}' for i,(name,prompt,path) in enumerate(items,1)),encoding='utf-8-sig')
print(len(items),'prompts')
page="""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Dark World • Caderno de arte</title>
<style>*{box-sizing:border-box}body{background:#0b141e;color:#f3ead7;font:16px/1.55 system-ui;margin:auto;padding:4vw;max-width:1500px}small{color:#edbf79;letter-spacing:.2em}h1,h2{font:normal clamp(30px,4vw,54px) Georgia;margin:10px 0 22px}h2{font-size:28px}main{display:grid;grid-template-columns:1.2fr 1fr;gap:30px;margin-top:22px}img{display:block;width:100%;border:1px solid #445465}select,button,a,textarea{font:inherit;color:inherit;background:#142638;border:1px solid #385064;padding:12px;border-radius:6px}select{max-width:100%}button,a{display:inline-block;text-decoration:none;cursor:pointer;color:#ffcf8a;margin:12px 8px 0 0}button{background:#edbf79;color:#17191b;font-weight:600}textarea{width:100%;height:47vh;min-height:310px;resize:vertical}p{color:#bfced5;max-width:82ch}section{min-width:0}aside{border-left:2px solid #edbf79;padding:0 16px} [hidden]{display:none!important}@media(max-width:850px){main{grid-template-columns:1fr}}</style>
<small>DARK WORLD   /   DIREÇÃO DE ARTE</small><h1>Caderno de cenários e materiais</h1>
<p>Escolha um tema. Para uma cena, baixe a captura e anexe-a como referência junto com o prompt. Para um material, use o texto sozinho. Este arquivo funciona offline e não envia imagens.</p>
<select id="list" aria-label="Escolher tema"></select><main><section><h2 id="title"></h2><img id="shot" alt="Captura original do jogo"><a id="save" download>Baixar captura original</a><aside id="hint"></aside></section>
<section><small id="type"></small><p></p><textarea id="promptText" aria-label="Prompt editável"></textarea><button id="copy">Copiar prompt</button><span id="status" role="status"></span><p>Você pode editar o texto antes de copiar. Trocar de tema restaura o texto original.</p></section></main>
<script>const data="""
records=[]
for name,prompt,path in items:
 records.append([name,prompt,'data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode() if path else ''])
page+=json.dumps(records,ensure_ascii=False)+""";
const el=id=>document.getElementById(id), list=el('list'), area=el('promptText');
data.forEach(([name],i)=>list.add(new Option(String(i+1).padStart(2,'0')+'  ·  '+name,i)));
function show(){
 const [name,prompt,src]=data[list.selectedIndex];
 el('title').textContent=name;el('status').textContent='';area.value=prompt;
 el('type').textContent=src?'CENA   /   16 × 9':'COR BASE   /   1 × 1';
 el('shot').hidden=el('save').hidden=!src;
 if(src){el('shot').src=el('save').href=src;el('save').download='Dark World - '+name+'.png'}
 el('hint').innerHTML=src?'<p>A imagem acima é a captura do Godot. Use o resultado da IA como estudo de arte. Compare caminhos, proporção das portas, leitura dos personagens e contraste. Para estudar o fundo vazio, substitua a instrução sobre personagens por “Remova o grupo e os NPCs, reconstruindo o piso sob eles”.</p>':'<p>Peça uma imagem quadrada. Teste a repetição em uma grade 3 × 3 e confira as emendas. Use como cor base sobre uma malha com UVs adequadas. Gere mapas de normal e rugosidade separadamente. Os modelos que já usam shaders personalizados podem precisar de adaptação.</p>';
}
list.onchange=show;show();
el('copy').onclick=async()=>{area.select();try{await navigator.clipboard.writeText(area.value);el('status').textContent='Copiado'}catch{el('status').textContent=document.execCommand('copy')?'Copiado':'Pressione Ctrl+C'}};
</script></html>"""
(dest/'Dark_World_Prompts.html').write_text(page,encoding='utf8')
assert page.count('data:image/png;base64,')==36 and len(records)==46
