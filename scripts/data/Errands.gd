extends RefCounted

const JOBS := {
	"q_side_hortela": {
		"title": "Hortelã para a febre",
		"giver": "Flor",
		"location": "Botica, oeste de Valenfort",
		"description": "A febre voltou à feira. Guardei sementes no baú do jardim ao sul das barracas. Traga o pacote para eu preparar novas mudas.",
		"kind": "chest",
		"targets": [
			"fair_garden"
		],
		"lines": [
			"Abra o baú do jardim ao sul da feira de Valenfort."
		],
		"ending": "Ainda sinto o perfume delas. Amanhã começo a distribuir o chá.",
		"reward_gold": 170,
		"reward_exp": 90,
		"reward_item_id": "broche_hortela",
		"reward_text": "+170 G, +90 EXP, Broche de Hortelã"
	},
	"q_side_horarios": {
		"title": "A hora do comboio",
		"giver": "Lina",
		"location": "Feira de Valenfort, a leste",
		"description": "A carroça partiu sem metade da carga. Pergunte a Baltasar e ao guarda Dário quando devemos reunir os carroceiros.",
		"kind": "talk",
		"targets": [
			"Baltasar",
			"Guarda Dário"
		],
		"lines": [
			"Fale com Baltasar na relojoaria a oeste e Dário na feira a leste.",
			"O relógio da feira atrasa um quarto de hora. Vou ajustá-lo antes do amanhecer.",
			"Pode avisar Lina. Vou segurar a passagem até o último carro chegar."
		],
		"ending": "Enfim vamos partir juntos. Fique com o relógio de bolso do meu pai.",
		"reward_gold": 230,
		"reward_exp": 135,
		"reward_item_id": "relogio_lina",
		"reward_text": "+230 G, +135 EXP, Relógio de Lina"
	},
	"q_side_patrulha": {
		"title": "A última escolta",
		"giver": "Vigia Celso",
		"location": "Posto leste da Estrada do Crepúsculo",
		"description": "Perdi dois escoltas no último ataque. Vença duas batalhas na estrada para a próxima caravana passar em segurança.",
		"kind": "battle",
		"targets": [
			"1",
			"2"
		],
		"lines": [
			"Vença duas batalhas na Estrada do Crepúsculo."
		],
		"ending": "Os carroceiros chegaram inteiros. Esta lâmina era do capitão da guarda.",
		"reward_gold": 320,
		"reward_exp": 185,
		"reward_item_id": "sabre_escolta",
		"reward_text": "+320 G, +185 EXP, Sabre da Escolta",
		"region": "outskirts_road"
	},
	"q_side_carga": {
		"title": "Carga à deriva",
		"giver": "Capitã Iara",
		"location": "Cais do Porto de Cinzas",
		"description": "A ressaca espalhou nossas provisões. Recupere os dois baús nas pontas dos píeres laterais.",
		"kind": "chest",
		"targets": [
			"ash_west",
			"ash_east"
		],
		"lines": [
			"Abra os baús dos píeres oeste e leste do porto."
		],
		"ending": "Temos mantimentos para a travessia. Leve meu casaco encerado.",
		"reward_gold": 290,
		"reward_exp": 165,
		"reward_item_id": "casaco_mare",
		"reward_text": "+290 G, +165 EXP, Casaco de Maré"
	},
	"q_side_velas": {
		"title": "As cores da volta",
		"giver": "Simão",
		"location": "Tecelagem, norte do Porto de Cinzas",
		"description": "Quero costurar uma vela que as famílias reconheçam na neblina. Descubra quais cores Olívia e Nélio conseguem ver do cais.",
		"kind": "talk",
		"targets": [
			"Olívia",
			"Nélio"
		],
		"lines": [
			"Converse com Olívia e Nélio no mercado do porto.",
			"Diga a Simão que o amarelo do farol é a última cor que desaparece na neblina.",
			"Um risco azul sobre o amarelo. Assim distinguimos a vela do farol."
		],
		"ending": "Azul sobre ouro. Vou guardar um retalho para o seu manto.",
		"reward_gold": 210,
		"reward_exp": 120,
		"reward_item_id": "manto_regresso",
		"reward_text": "+210 G, +120 EXP, Manto do Regresso"
	},
	"q_side_safra": {
		"title": "Reserva de inverno",
		"giver": "Moleira Lia",
		"location": "Praça do Bairro dos Moinhos",
		"description": "A geada vem cedo. Confira as reservas nos baús do moinho de grãos e do jardim de inverno.",
		"kind": "chest",
		"targets": [
			"loft_GrainMill",
			"loft_WinterGarden"
		],
		"lines": [
			"Abra os baús do moinho de grãos e do jardim de inverno."
		],
		"ending": "Farinha e sementes suficientes até o degelo. Guarde esta lembrança do moinho.",
		"reward_gold": 260,
		"reward_exp": 150,
		"reward_item_id": "anel_safra",
		"reward_text": "+260 G, +150 EXP, Anel da Safra"
	},
	"q_side_caldeira": {
		"title": "Noite de geada",
		"giver": "Bento",
		"location": "Moinho de cobre, Bairro dos Moinhos",
		"description": "Posso manter a caldeira acesa até o amanhecer. Avise Alba na estalagem da neve para que ela acolha os viajantes.",
		"kind": "talk",
		"targets": [
			"Alba"
		],
		"lines": [
			"Leve o aviso a Alba na estalagem do Pico Glacial.",
			"Com a caldeira de Bento, até o quarto do sótão vai ficar quente. Já vou arrumar as camas."
		],
		"ending": "Todos abrigados? Então valeu a noite em claro. Forjei isto enquanto esperava.",
		"reward_gold": 240,
		"reward_exp": 145,
		"reward_item_id": "bastao_brasas",
		"reward_text": "+240 G, +145 EXP, Bastão de Brasas"
	},
	"q_side_cadernos": {
		"title": "A última página",
		"giver": "Mira",
		"location": "Feira leste de Valenfort",
		"description": "Minha mãe registrava o nome de cada viajante que hospedava. Metade do caderno ficou na estalagem e a outra foi parar na biblioteca. Pode juntar as duas?",
		"kind": "chest",
		"targets": [
			"inn_chest_capa",
			"library_chest_broche"
		],
		"lines": [
			"Abra os baús da estalagem e da biblioteca de Valenfort."
		],
		"ending": "Aqui está a letra dela! O último nome é o meu. Eu tinha acabado de nascer.",
		"reward_gold": 240,
		"reward_exp": 130,
		"reward_item_id": "pena_mira",
		"supply": "caldo_serra",
		"reward_text": "240 G, 130 EXP, Pena de Mira e Caldo da Serra"
	},
	"q_side_reparo": {
		"title": "O carrilhão da feira",
		"giver": "Ivo",
		"location": "A oeste de Valenfort, junto à botica",
		"description": "As molas do carrilhão se partiram. Traga a Baltasar o meu pedido de peças e pergunte ao guarda Dário se ele pode ajudar a erguê-lo.",
		"kind": "talk",
		"targets": [
			"Baltasar",
			"Guarda Dário"
		],
		"lines": [
			"Fale com Baltasar na relojoaria e com Dário na feira leste.",
			"Para Ivo? Tenho duas molas novas. Vou deixá-las prontas na bancada.",
			"Pode dizer a Ivo que a guarda vai erguer o carrilhão no fim do turno."
		],
		"ending": "Quando ouvir a feira tocar ao meio-dia, lembre que você ajudou a pôr o relógio em pé.",
		"reward_gold": 260,
		"reward_exp": 150,
		"reward_item_id": "luvas_ivo",
		"supply": "cha_azul",
		"reward_text": "260 G, 150 EXP, Luvas do Relojoeiro e Chá Azul"
	},
	"q_side_regata": {
		"title": "Rota de regresso",
		"giver": "Rute",
		"location": "Doca norte do Porto de Cinzas",
		"description": "O barco da minha irmã chega hoje. Preciso da carta náutica e da flâmula que ficaram nos baús das duas oficinas desta doca.",
		"kind": "chest",
		"targets": [
			"cabinet_PilotHouse",
			"cabinet_WeaverHouse"
		],
		"lines": [
			"Abra os baús na Casa de Mapas e na Tecelagem."
		],
		"ending": "Ela já viu a flâmula! Faz três anos que não via aquele barco dobrar o cais.",
		"reward_gold": 285,
		"reward_exp": 160,
		"reward_item_id": "agulha_mare",
		"supply": "cha_azul",
		"reward_text": "285 G, 160 EXP, Agulha das Marés e Chá Azul"
	},
	"q_side_fio": {
		"title": "O estandarte rasgado",
		"giver": "Seda",
		"location": "Rua das Arcadas, perto da tinturaria",
		"description": "O vento levou o estandarte da rua. A seda e a lançadeira estão nos baús junto às bancas do lado sul. Ajude a recuperar os materiais.",
		"kind": "chest",
		"targets": [
			"arcade_silk",
			"arcade_loom"
		],
		"lines": [
			"Abra os dois baús junto às bancas do sul das Arcadas."
		],
		"ending": "Costurei os nomes de todos na barra. Deixei o do seu grupo bem no centro.",
		"reward_gold": 330,
		"reward_exp": 190,
		"reward_item_id": "capa_arcadas",
		"supply": "nectar_luar",
		"reward_text": "330 G, 190 EXP, Capa das Arcadas e Néctar do Luar"
	},
	"q_side_treno": {
		"title": "Turno da madrugada",
		"giver": "Téo",
		"location": "Pico Glacial, a oeste da ponte",
		"description": "O turno da madrugada ainda não recebeu a notícia da avalanche. Avise a vigia Ema e peça a Alba que guarde os quartos para quem teve de voltar.",
		"kind": "talk",
		"targets": [
			"Vigia Ema",
			"Alba"
		],
		"lines": [
			"Avise Ema no Pico Glacial e Alba na estalagem da neve.",
			"Recebi o alerta de Téo. Vou mandar a patrulha recolher as últimas famílias.",
			"Não vou cobrar as camas esta noite. Diga a Téo que ninguém vai dormir ao relento."
		],
		"ending": "A patrulha voltou a tempo. Tenho um par de botas que já cruzou este vale mais vezes do que eu.",
		"reward_gold": 270,
		"reward_exp": 155,
		"reward_item_id": "botas_trilha",
		"supply": "caldo_serra",
		"reward_text": "270 G, 155 EXP, Botas da Travessia e Caldo da Serra"
	},
	"q_side_mergulho": {
		"title": "O diário de mergulho",
		"giver": "Mergulhadora Salma",
		"location": "Cisterna, entrada sul",
		"description": "O mapa das tubulações está dividido entre os baús das duas alas laterais. Não precisamos abrir a comporta para recuperá-lo.",
		"kind": "chest",
		"targets": [
			"cistern_west",
			"cistern_east"
		],
		"lines": [
			"Abra os baús das alas oeste e leste da Cisterna."
		],
		"ending": "Veja as marcas na margem. Há espaço para levar água limpa até o cais inteiro.",
		"reward_gold": 390,
		"reward_exp": 230,
		"reward_item_id": "tridente_sal",
		"supply": "nectar_luar",
		"reward_text": "390 G, 230 EXP, Tridente de Salma e Néctar do Luar"
	},
	"q_side_eco": {
		"title": "Vozes no gelo",
		"giver": "Guarda Oto",
		"location": "Gruta dos Sinos, entrada sul",
		"description": "Dois batedores precisam de uma passagem segura pela gruta. Afaste as criaturas das galerias. Pode deixar os sinos em paz.",
		"kind": "battle",
		"targets": [
			"1",
			"2"
		],
		"lines": [
			"Vença duas batalhas na Gruta dos Sinos."
		],
		"ending": "Ouço os passos dos batedores. Estão de volta. Esta peça de armadura é sua.",
		"reward_gold": 410,
		"reward_exp": 240,
		"reward_item_id": "gibao_oto",
		"supply": "caldo_serra",
		"reward_text": "410 G, 240 EXP, Gibão do Batedor e Caldo da Serra",
		"region": "bell_grotto"
	},
	"q_side_cobre": {
		"title": "Uma faísca de vida",
		"giver": "Mecânica Zila",
		"location": "Ruínas Magitek, entrada sul",
		"description": "Minha equipe está presa no posto de manutenção. Preciso de cobertura nos corredores de entrada para retirar os feridos.",
		"kind": "battle",
		"targets": [
			"1",
			"2",
			"3"
		],
		"lines": [
			"Vença três batalhas nas Ruínas Magitek."
		],
		"ending": "Consegui trazer todos. Reaproveitei uma bobina da maca para fazer esta espada.",
		"reward_gold": 460,
		"reward_exp": 275,
		"reward_item_id": "espada_bobina",
		"supply": "cha_azul",
		"reward_text": "460 G, 275 EXP, Espada de Bobina e Chá Azul",
		"region": "magitek_ruins"
	},
	"q_side_vigilia": {
		"title": "A primeira vigília",
		"giver": "Nilo",
		"location": "Santuário, lado da Torre",
		"description": "Quero treinar os recrutas antes que subam a Torre. Enfrente uma patrulha lá dentro e me conte como ela se organiza.",
		"kind": "battle",
		"targets": [
			"1"
		],
		"lines": [
			"Vença uma batalha na Torre e retorne ao Santuário."
		],
		"ending": "Os recrutas já estão ensaiando a formação. Leve esta insígnia como instrutor.",
		"reward_gold": 355,
		"reward_exp": 215,
		"reward_item_id": "insignia_vigilia",
		"supply": "nectar_luar",
		"reward_text": "355 G, 215 EXP, Insígnia da Vigília e Néctar do Luar",
		"region": "terro_torre"
	},
	"q_side_lampiao": {
		"title": "Luz de reserva",
		"giver": "Lume",
		"location": "Santuário, lado do Fosso",
		"description": "Os exploradores perderam seus lampiões no Fosso. Dê cobertura à equipe que vai repor a iluminação.",
		"kind": "battle",
		"targets": [
			"1",
			"2"
		],
		"lines": [
			"Vença duas batalhas no Fosso e retorne ao Santuário."
		],
		"ending": "Daqui de cima já vejo os primeiros pontos de luz. Este cajado carrega a mesma chama.",
		"reward_gold": 435,
		"reward_exp": 260,
		"reward_item_id": "cetro_lume",
		"supply": "nectar_luar",
		"reward_text": "435 G, 260 EXP, Cetro de Lume e Néctar do Luar",
		"region": "terro_fosso"
	}
}
