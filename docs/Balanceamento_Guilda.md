# Guilda de Caça — primeira rodada de equilíbrio

Este relatório registra a versão anterior. Consulte os [testes com habilidades e os pagamentos atuais](Estrategias_Guilda.md).

[Prévia das animações](Cacadas.gif) · [Dados de 320 combates](Combates_Guilda.csv) · [Guia de Mara](Guilda_de_Caca.md)

## Resultados

Cada média abaixo usa quatro lutas no nível indicado, com equipamento inicial. Vida é a porcentagem dos PV totais do grupo ao fim da luta. Comandos são decisões enviadas ao sistema de combate, incluindo ações que ainda estavam na fila quando o inimigo caiu. Ouro e EXP somam combate e entrega. Quem cai recebe metade da EXP do combate e a parcela integral do contrato.

| Rank | Nível de teste | Comandos antes → depois | Vida antes → depois | Ouro | EXP | Equipamento |
|---|---:|---:|---:|---:|---:|---|
| E | 1 | 8 → 10 | 100% → 95% | 290 | 165 | Espinho Rubro |
| D | 2 | 15 → 18 | 98% → 93% | 505 | 300 | Peitoral da Manada |
| C | 3 | 16 → 18 | 100% → 93% | 750 | 465 | Dente de Vidro |
| B | 4 | 26 → 27 | 98% → 84% | 1.065 | 665 | Gume de Âmbar |
| A | 5 | 42 → 39 | 66% → 60% | 1.480 | 915 | Manto do Draco |
| S | 6 | 64 → 43 | 66% → 59% | 1.995 | 1.230 | Estrela da Caçada |

O primeiro prêmio passou de +13 para +17 de ataque e de +3 para +5 de magia. A Lâmina Rúnica inicial dá +14 e +4. O novo prêmio mantém o elemento fogo e +3 de velocidade. No rank S, equipar os troféus anteriores reduziu a média de 43 para 35 comandos. Mantive os pagamentos, que já sobem a cada rank. O total da sequência é de 6.085 G e 3.740 EXP para quem termina todas as batalhas em pé.

A Aurora recupera 200 PV ao trocar de fase. Clarão do Nascente agora causa queimadura. Antes, o efeito de regeneração podia ser aplicado uma vez para cada personagem atingido. Os alvos entram com 67% da barra de ação para terem oportunidade de reagir antes de várias quebras de escudo.

## Como os testes foram feitos

O Godot executou o combate em velocidade acelerada na arena da estrada, com a região de cada contrato e o grupo completo. O controlador usou ataque básico com o máximo de impulso disponível. Não usou magias, cura manual nem golpes de limite. Foram quatro sementes por cenário. O perfil Inicial usou nível 1, Referencia usou os níveis da tabela, Avancado somou dois níveis e Trofeus equipou os prêmios anteriores no nível de referência. Os níveis servem de comparação e não bloqueiam contratos.

O CSV contém as rodadas before, tune e final com 96 lutas cada. A rodada cs substitui C e S na análise final após os últimos ajustes. O grupo de referência venceu 24 de 24. No rank S, o grupo de nível 1 perdeu quatro de quatro, enquanto o grupo de nível 6 terminou com 28% a 97% dos PV. A amostra indica variação entre ataques e não estima uma taxa de vitória para jogadores humanos. Os três primeiros contratos ainda são acessíveis com ataques básicos.

O teste separado de integração abre os mapas de cada contrato, simula a derrota do alvo e verifica as texturas, as sete linhas de animação, o pagamento, o bloqueio de duplicatas, a promoção e o salvamento. A prévia mostra os quadros de origem sem os efeitos de luz do jogo.

## Repetição local

```powershell
python tools/draw_quarries.py
$env:LOCALAPPDATA=(Resolve-Path .godot/qa_userdata).Path
.\tools\Run-GodotQA.ps1 --headless --import
.\tools\Run-GodotQA.ps1 --headless --fixed-fps 60 res://tools/hunt_qa.tscn
.\tools\Run-GodotQA.ps1 --headless --fixed-fps 60 res://tools/hunt_balance.tscn *> tools/reteste.log
python tools/hunt_stats.py tools/reteste.log
```

O gerador usa Pillow e NumPy. Cada criatura tem uma folha de cor, uma de emissão e uma de normais, com quadros de 128 × 128 pixels.
