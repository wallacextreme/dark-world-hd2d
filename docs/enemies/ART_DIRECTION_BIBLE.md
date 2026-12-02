# ART DIRECTION BIBLE — DARK WORLD HD-2D ENEMY REMASTER (v3.0)

**Referências Visuais Oficiais (Playwright):**
- *Octopath Traveler II* (Square Enix Press Hub — `Octopath_Traveller_II_Screenshot_*` & `Pixel_Art_*`): clareza de clusters pixel art, contornos escuros coerentes, sombras projetadas no solo 3D, proporção hero-to-boss.
- *Final Fantasy Resonance* (Square Enix Press Hub — `FF_Resonance_Wind_Temple_Boss_*` & `ffr_key_art_dragon`): armaduras pesadas articuladas, silhuetas dracônicas/celestiais assimétricas, escamas de obsidiana, núcleos/lâminas emissivos de alto contraste sem estourar branco.

**Regras Universais do Bestiário (45/45 Criaturas Únicas):**
1. **Zero clone/recolor entre os 45:** Todos os 26 chefes intermediários de TERRO que antes compartilhavam sprites do Coliseu/Campanha recebem geometria 3D própria no Blender 5.3 com peças anatômicas exclusivas (chifres, caldeiras, tomos orbitantes, astrolábios, pinças, cabeças extras, asas, coroas).
2. **Escala HD-2D:** Inimigos comuns (`64×64`, `256×448`) ~2.2m; Chefes (`128×128`, `512×896`) ~4.3m–5.1m.
3. **Contrato 7×4:** `0: idle`, `1: move`, `2: windup`, `3: attack_phys`, `4: attack_magic`, `5: hit`, `6: death`.
4. **Materiais & Iluminação:** Paleta curada de `20–32` cores por criatura + mapa emissivo alinhado pixel a pixel com os olhos, núcleos, armas rúnicas e fendas.

---

## A. OS 4 PILOTOS (ONDA B — Validação Completa do Pipeline)

### 1. `lobo_magitek` — Lobo Mecânico Magitek (`64×64`, Comum — Campanha/Fosso)
- **Arquétipo & Conceito:** Besta quadrúpede biomecânica de caça imperial.
- **Silhueta & Proporções:** Postura arqueada inclinada para frente; cabeça pontiaguda com viseira triangular, orelhas-antena apontadas para trás, espinha serrilhada de placas voltaicas, 4 patas articuladas com garras hidráulicas e cauda segmentada com ponta de plasma.
- **Paleta:** Primária `#1b2232`, `#303d58`, `#526488`; Secundária `#8896ad`, `#cfd8ea`; Emissivos `#4fe8ff` (olhos/núcleo/cauda) e `#ff5a7a` (junções críticas).
- **Materiais PBR:** Liga metálica escovada (`metallic=0.75, roughness=0.32`), borracha/couro escuro nos ligamentos (`roughness=0.78`), vidro ciano emissivo.
- **Animações 7×4:** Respiração baixa + cauda ondulante (`idle`), galope alternado das 4 patas (`move`), recuo traseiro + brilho nas bobinas dorsais (`windup`), salto mordida (`attack_phys`), disparo frontal do núcleo (`attack_magic`), recuo arqueado (`hit`), colapso com faiscamento apagado (`death`).
- **Referência:** `octopath_traveller_ii_screenshot_05` & `ff_resonance_gimme_ether_01`.

### 2. `colosso_magitek` — Colosso Magitek MK-IV (`128×128`, Chefe Campanha 2 Fases)
- **Arquétipo & Conceito:** Mecha/autômato soberano movido a reator de éter antigo.
- **Silhueta & Proporções:** Tronco largo em trapézio invertido com ombreiras-caldeira assimétricas e duas chaminés inclinadas; elmo chifrudo maciço com fenda luminosa; núcleo de éter exposto entre placas peitorais em V; braço direito com martelo-pistão gigante, esquerdo com pinça arcana; pernas com amortecedores largos.
- **Paleta:** Bronze envelhecido `#6c4b28`, `#9c713a`, `#cfa058`; Aço escovado `#232732`, `#454c5f`, `#768099`; Emissivos `#4be0ff` (Fase 1) e `#ff3c38` (Fase 2/carga).
- **Materiais PBR:** Bronze oxidado com patina (`metallic=0.82, roughness=0.38`), aço fosco de blindagem (`metallic=0.7, roughness=0.45`), núcleo de plasma cristalino.
- **Referência:** `ff_resonance_wind_temple_boss_01` & `octopath_traveller_ii_screenshot_24`.

### 3. `terro_boss_fosso_r01` — Vigia da Fenda (`128×128`, Guardião Fosso Nível 10)
- **Arquétipo & Conceito:** Sentinela litofágica alada de obsidiana fraturada.
- **Silhueta & Proporções:** Corpo esguio e alongado em placas de pedra negra partida; cabeça em máscara vertical rachada ao meio com olho ciano-abissal; quatro fragmentos flutuantes em auréola atrás dos ombros; asas angulares de xisto e garras longas assimétricas.
- **Paleta:** Obsidiana `#0d0f18`, `#1e2436`, `#38445e`; Quartzo frio `#6e85a8`, `#b8cbe4`; Emissivo `#5ad8ff` e fissuras `#ff3c9c`.
- **Materiais PBR:** Pedra vulcânica áspera (`roughness=0.82`), quartzo semi-polido (`roughness=0.25`), fendas internas emissivas.
- **Referência:** `ffr_key_art_dragon` & `octopath_traveller_ii_screenshot_12`.

### 4. `arena_b6_phoenix` — Soltravi, A Fênix Eterna (`128×128`, Chefe Supremo do Coliseu Tier 6)
- **Arquétipo & Conceito:** Ave solar majestosa multi-camadas de fogo vivo e plumas douradas.
- **Silhueta & Proporções:** Crista dupla flamejante em arco, bico aquilino dourado, pescoço curvo musculoso, peitoral luminoso, asas abertas em 3 camadas de penas lanceoladas de grande envergadura e longa cauda dividida em 3 fitas solares ascendentes.
- **Paleta:** Ouro solar `#8c5218`, `#d68c28`, `#ffd85a`, `#fff5b8`; Brasa carmesim `#661414`, `#b8261e`, `#ff5828`; Emissivo branco-dourado nas pontas das asas e coração.
- **Materiais PBR:** Plumagem acetinada metálica (`sheen`, `roughness=0.36`), ouro nobre (`metallic=0.9`), plumas emissivas em gradiente térmico.
- **Referência:** `ff_resonance_wind_temple_boss_11` & `octopath_traveller_ii_screenshot_24`.

---

## B. INIMIGOS DA CAMPANHA & COLISEU COMUNS/CHEFES (ONDA C1–C2)

5. **`soldado_imperial`** (`64×64` — Infantaria Pesada): Elmo fechado com viseira T, ombreira esquerda dupla, alabarda de haste longa + escudo retangular. Paleta aço azulado `#263042..#9aa8c4`, capa carmesim `#7a1e24`, visor `#ff9c42`. Ref: `octopath_traveller_ii_screenshot_03`.
6. **`arqueiro_imperial`** (`64×64` — Atirador de Elite): Capuz assimétrico verde-musgo `#243c2c`, aljava diagonal nas costas, ombreira de couro e arco recurvo composto de metal magitek com corda emissiva `#78f0ff`. Ref: `octopath_traveller_ii_pixel_art_04`.
7. **`automato_bronze`** (`64×64` — Construto Pesado): Silhueta cilíndrica corcunda de latão rebitado `#7a5228..#d6a45c`, engrenagens expostas nas costas, visor único âmbar `#ffb838` e martelo hidráulico massivo. Ref: `octopath_traveller_ii_screenshot_28`.
8. **`sentinela_magitek`** (`64×64` — Alabardeira Magitek): Armadura esbelta azul-cobalto `#1c3258..#5886c4`, penacho branco-prata, lança-étere de ponta tripla brilhante `#4be0ff`. Ref: `octopath_traveller_ii_screenshot_03`.
9. **`mago_sombrio`** (`64×64` — Arcanista da Bruma): Túnica longa rasgada púrpura-índigo `#1e1432..#5e388a`, chapéu pontudo torto ocultando o rosto exceto olhos violeta `#d46cff` e cajado com cristal flutuante. Ref: `ff_resonance_gimme_ether_01`.
10. **`espectro_eter`** (`64×64` — Aparição Flutuante): Silhueta sem pés em cauda espectral retorcida `#142a46..#62c0f6`, costelas espectrais à mostra, crânio encoberto e orbes arcanos orbitantes `#bceeff`. Ref: `octopath_traveller_ii_screenshot_16`.
11. **`arena_spore`** (`64×64` — Esporo Tóxico): Píleo em domo manchado assimétrico `#2b5c22..#9ae848`, tentáculos/hifas inferiores oscilantes e pústulas bioluminescentes `#d4ff6a` / `#b664db`. Ref: `octopath_traveller_ii_screenshot_20`.
12. **`arena_b1_behemoth`** (`128×128` — Gorgon Behemoth): Quadrúpede musculoso maciço com juba espinhosa vulcânica, dois chifres curvados rubros `#d93a28`, placas dorsais de obsidiana `#241c20` e olhos incandescentes `#ff8428`. Ref: `ff_resonance_wind_temple_boss_08`.
13. **`arena_b2_flora`** (`128×128` — Flora Devoradora): Bulbo-mandíbula dentado aberto no centro com pétalas carnudas denteadas `#2c6a32` + `#a82c58`, 4 vinhas-tentáculo sinuosas com espinhos e estames brilhantes `#86ff66`. Ref: `ff_resonance_wind_temple_boss_26`.
14. **`arena_b3_drake`** (`128×128` — Tiranodraco das Cinzas): Dragão bípede/semi-ereto de asas membranosas rasgadas, cristas cervicais serrilhadas, escamas cinza-musgo `#3c443c` com fendas de magma `#ff6820` na garganta e cauda em lança. Ref: `ffr_key_art_dragon`.
15. **`arena_b4_sandlion`** (`128×128` — Leão-Formiga Abissal): Insetoide hexápode de carapaça segmentada ocre-dourada `#8a662e..#e2ba64`, mandíbulas-pinça dentadas gigantes, abdômen anelado com ferrão e olhos compostos âmbar `#ffe45a`. Ref: `ff_resonance_wind_temple_boss_09`.
16. **`arena_b5_leviathan`** (`128×128` — Tubarão Abissal Cicatrizado): Monstro marinho curvado sobre vórtice d'água, mandíbula saliente com dentes irregulares, barbatanas dorsais rasgadas com cicatrizes `#ff4f9a` e escamas azul-abissal `#12344c..#40f0c8`. Ref: `ff_resonance_wind_temple_boss_20`.

---

## C. OS 14 CHEFES RESTANTES DO FOSSO (ONDA C3 — `128×128`, Identidades Únicas)

17. **`terro_boss_fosso_r02`** (*Micélio Soberano*): Colônia fúngica ereta em torre com 3 chapéus escalonados em camadas assimétricas, cajado de raiz viva e véu de esporos `#7affb2` / `#9c48c8`. Ref: `octopath_traveller_ii_screenshot_20`.
18. **`terro_boss_fosso_r03`** (*Escavador Ferro-Negro*): Tanque-besouro perfurador de ferro forjado `#2d2724..#7a685e`, broca cônica helicoidal no focinho, braços de pás hidráulicas e fornalha traseira `#ff9c42`. Ref: `ff_resonance_wind_temple_boss_08`.
19. **`terro_boss_fosso_r04`** (*Hidra das Eclusas*): Serpente aquática com **3 pescoços e 3 cabeças** em alturas distintas, guelras serrilhadas `#246a72` e barbatanas bioluminescentes `#40f0c8`. Ref: `ff_resonance_wind_temple_boss_20`.
20. **`terro_boss_fosso_r05`** (*Thane Autômato Khazad*): Anão-mecanizado largo e entroncado em armadura rúnica de aço-ferro, barba metálica entrançada, machado rúnico duplo e mochila a vapor `#ff8c3a`. Ref: `ff_resonance_wind_temple_boss_16`.
21. **`terro_boss_fosso_r06`** (*Arbórea Ancestral*): Ent colossal de tronco retorcido `#3d281c..#7a5438`, galhos assimétricos em copa sombria, rosto entalhado com seiva luminosa `#8eff68` e lanternas pendentes. Ref: `ff_resonance_wind_temple_boss_26`.
22. **`terro_boss_fosso_r07`** (*Ignisaur Cinzento*): Wyrm reptiliano baixo e musculoso coberto de placas basálticas `#342e30`, espinha de brasas `#ff5218` e asas curtas incandescentes. Ref: `ffr_key_art_dragon`.
23. **`terro_boss_fosso_r08`** (*Monólito Prismático*): Obelisco de cristal fraturado flutuante cercado por 4 anéis rúnicos rotativos e facetas internas ciano/magenta `#62f0ff` / `#ff5cf0`. Ref: `ff_resonance_wind_temple_boss_22`.
24. **`terro_boss_fosso_r09`** (*Rei Espectral Vorath*): Esqueleto real coroado sobre manto flutuante esfarrapado `#1c142e`, costelas visíveis, espada longa partida e coroa fantasma `#8ce6ff`. Ref: `octopath_traveller_ii_screenshot_12`.
25. **`terro_boss_fosso_r10`** (*Arauto da Fenda*): Demônio-vespa alado de quitina violácea `#2b163c`, 4 asas membranosas, abdômen curvado e lança de energia abissal `#ff48a8`. Ref: `ff_resonance_wind_temple_boss_09`.
26. **`terro_boss_fosso_r11`** (*Ferreiro de Cinzas*): Gigante bípede seminu em torso de rocha vulcânica e avental metálico, bigorna acoplada ao antebraço esquerdo e martelo de magma vivo `#ff7820` no direito. Ref: `ff_resonance_wind_temple_boss_14`.
27. **`terro_boss_fosso_r12`** (*Goliath Ossificado*): Colosso composto por ossos gigantes empilhados, crânio taurino no ombro, caixa torácica exposta encerrando coração necromântico verde-espectral `#68ffa8`. Ref: `ff_resonance_wind_temple_boss_20`.
28. **`terro_boss_fosso_r13`** (*Núcleo Quimérico*): Besta tricéfala (leão blindado + bode com chifres de cristal + cauda de serpente), torso assimétrico com motor instável central `#ff5874` / `#58d8ff`. Ref: `octopath_traveller_ii_screenshot_34`.
29. **`terro_boss_fosso_r14`** (*Avatar da Cicatriz*): Entidade humanoide colossal emergindo de uma fenda espacial de tentáculos negros e veias magenta-carmesim `#e83c92`, múltiplos olhos no peito. Ref: `ffr_key_art_dragon`.
30. **`terro_boss_fosso_r15`** (**CHEFE SUPREMO — *Malakor, Soberano do Abismo***): Arquidemônio/titã abissal de escala máxima (`128×128` detalhadíssimo), coroa de chifres assimétricos quebrados, armadura de obsidiana líquida e ossos negros `#140b1e..#4a2868`, 4 asas rasgadas com nervuras crimson-violeta `#ff2e6a`, lâmina abissal curva gigante e olho soberano pulsante no tórax. Ref: `ffr_key_art_dragon` & `ff_resonance_wind_temple_boss_22`.

---

## D. OS 15 CHEFES DA TORRE (ONDA C4 — `128×128`, Identidades Únicas)

31. **`terro_boss_torre_r01`** (*Colosso de Bronze*): Guardião bípede em armadura de sino de bronze ornamentado `#8c6524..#e8be4e`, ombreiras em cúpula, alabarda cerimonial pesada e runas azul-celeste `#6eeeff`. Ref: `octopath_traveller_ii_screenshot_28`.
32. **`terro_boss_torre_r02`** (*Arconte de Alabastro*): Guardião alado esculpido em mármore branco-marfim `#d4d8e4` com juntas douradas `#e8be4e`, viseira sem olhos com fenda luminosa e 2 asas geométricas em lâminas flutuantes. Ref: `ff_resonance_wind_temple_boss_10`.
33. **`terro_boss_torre_r03`** (*Bibliotecário Eterno*): Sábio espectral encapuzado em vestes índigo-ouro `#222c4c..#d8b45a`, barba longa luminosa, cajado-candeeiro e **4 tomos mágicos abertos orbitando** em halo. Ref: `ff_resonance_wind_temple_boss_16`.
34. **`terro_boss_torre_r04`** (*Serafim das Flores*): Entidade angelical botânica com 4 pétalas-asa translúcidas rosa/ouro `#f080a8` / `#ffe484`, vestido de raízes douradas e cetro floral cristalino. Ref: `ff_resonance_wind_temple_boss_26`.
35. **`terro_boss_torre_r05`** (*Campeão Forjado nas Estrelas*): Cavaleiro astral de armadura prateada-cobalto `#283e6e..#c8dcff`, manto estelar constelado e espadão montante de luz estelar `#76e2ff`. Ref: `octopath_traveller_ii_screenshot_38`.
36. **`terro_boss_torre_r06`** (*Cronometra Primordial*): Construto esférico/humanoide montado dentro de **3 anéis armilares concêntricos dentados** de latão `#c49434`, ponteiros em forma de espada e núcleo azul-turquesa `#5ae8ff`. Ref: `ff_resonance_wind_temple_boss_01`.
37. **`terro_boss_torre_r07`** (*Astrônomo Cego*): Oráculo alto de túnica celeste `#1c2648`, venda dourada nos olhos, carregando um grande astrolábio de bronze giratório acima da cabeça com estrelas `#ffe87a`. Ref: `octopath_traveller_ii_screenshot_38`.
38. **`terro_boss_torre_r08`** (*Grifo Tempestuoso*): Fera híbrida águia-leão de grande envergadura, plumagem azul-tempestade `#2a4468` com crina elétrica `#76f0ff`, garras dianteiras e cauda relampejante. Ref: `ff_resonance_wind_temple_boss_09`.
39. **`terro_boss_torre_r09`** (*Querubim Luminar*): Busto/construto angelical suspenso entre duas rodas flamejantes concêntricas de ouro e asas superiores/inferiores cruzadas em X `#fff09c`. Ref: `ff_resonance_wind_temple_boss_10`.
40. **`terro_boss_torre_r10`** (*Doppelgänger Rúnico*): Silhueta espelhada translúcida em vidro sombrio `#1e2438` com contorno cristalino fragmentado `#9a68ff` e duas lâminas rúnicas gêmeas. Ref: `octopath_traveller_ii_screenshot_16`.
41. **`terro_boss_torre_r11`** (*Arquimago Sintético*): Mecha-arcanista flutuante sem pernas, com coroa de prismas de vidro, 4 braços esguios canalizando esferas elementais `#ff7840` / `#62d8ff` / `#d4ff68`. Ref: `ff_resonance_wind_temple_boss_16`.
42. **`terro_boss_torre_r12`** (*Titã da Antigravidade*): Monólito-titã humanoide cujos ombros, punhos e torso flutuam desconectados em gravidade zero por forças violetas/ciano `#58c8ff`, com placas pesadas de basalto e ouro. Ref: `ff_resonance_wind_temple_boss_22`.
43. **`terro_boss_torre_r13`** (*Paradoxo Dourado*): Fênix-esfinge bicéfala em ouro polido `#e8be4e` e platina `#eef4ff`, duas faces opostas (Sol e Lua) e leque de asas simétricas cristalinas. Ref: `ff_resonance_wind_temple_boss_11`.
44. **`terro_boss_torre_r14`** (*Regente da Coroa*): Soberano-cavaleiro em trono flutuante quebrado/armadura imperial celeste `#7c2432` + ouro `#ffd468`, cetro real longo e manto imponente de arminho rúnico. Ref: `ff_resonance_wind_temple_boss_16`.
45. **`terro_boss_torre_r15`** (**CHEFE SUPREMO — *Aurelion, Guardião do Ápice***): Serafim-titã celestial máximo (`128×128`), armadura marfim-platina e ouro sagrado `#f4f7ff`, `#ffe27a`, `#c49434`, **6 asas de luz cristalina**, dupla auréola armilar dourada atrás da cabeça, lança-sol colossal e núcleo celeste azul-diamante `#6eeeff` no peito. Ref: `octopath_traveller_ii_screenshot_38` & `ff_resonance_wind_temple_boss_10`.
