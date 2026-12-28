# Guilda de Caça — magias e estratégias

A [planilha de resultados](Estrategias_Guilda.csv) contém 324 batalhas com o gerenciador de combate do Godot 4.4.1. As rodadas before, after e final têm 108 lutas cada. O [relatório anterior](Balanceamento_Guilda.md) registra a primeira versão e os pagamentos da época.

## O que mudou

Do rank D ao S, os alvos reduzem o dano de magias e técnicas ofensivas enquanto têm escudos. A redução termina no golpe seguinte à quebra, inclusive no meio de uma sequência. Ataques básicos e poderes de limite mantêm o dano normal. O diário mostra a proteção de cada contrato ativo. Reduzi as cargas de escudo de D a S para que as fraquezas sejam úteis mesmo nas lutas curtas. Ajustei os PV dos seis alvos e a velocidade de Draco e Aurora.

A partir do rank C, os pagamentos de Mara aumentaram em função do consumo de MP e da duração dos confrontos. O total inclui a vitória e a entrega. Personagens caídos recebem metade da parcela de EXP do combate. Cada contrato também paga um equipamento uma única vez.

| Rank | Nível de referência | Proteção | Escudos por fase | Ouro total | EXP total |
|---|---:|---:|---|---:|---:|
| E | 1 | 0% | 5 / 6 | 290 | 165 |
| D | 2 | 10% | 5 / 7 | 505 | 300 |
| C | 3 | 15% | 6 / 8 | 800 | 485 |
| B | 4 | 20% | 8 / 9 | 1.165 | 700 |
| A | 5 | 25% | 9 / 10 | 1.630 | 980 |
| S | 6 | 30% | 10 / 11 | 2.245 | 1.330 |

## Combates finais

Cada célula mostra a média arredondada de comandos enviados em três lutas. O controlador usou o impulso disponível, respeitou custos e recargas e só ativou poderes de limite com a barra cheia.

| Rank | Básico | Elemental | Berserker | Defesa |
|---|---:|---:|---:|---:|
| E | 11 | 4 | 4 | 4 |
| D | 16 | 8 | 10 | 9 |
| C | 17 | 11 | 13 | 13 |
| B | 25 | 14 | 18 | 24 |
| A | 38 | 15 | 16 | 17 |
| S | 43 | 19 | 20 | 31 |

- **Básico** usa ataques de arma. **Elemental** usa fraquezas e explora quebras. **Berserker** combina transformação, redução de defesa e técnicas ofensivas. **Defesa** prioriza escudos, provocação, cura e guarda na preparação do especial.
- **Troféus** usa a estratégia ofensiva e equipa prêmios anteriores. No rank S o grupo tem nível 8 para testar Cataclismo após a transformação. **Risco** usa a estratégia defensiva no nível 1. Os níveis de teste são referências, sem trava de acesso.
- No rank S, a estratégia elemental passou de zero para duas quebras em média. Na rodada final, consumiu 215 MP líquidos do grupo e deixou 84% dos PV. Defesa consumiu 179 MP e deixou 93% dos PV. O grupo de nível 1 venceu em média com 65 comandos, usando defesa, cura e poderes de limite.
- Os 108 testes finais terminaram em vitória. A automação conhece as fraquezas, decide de imediato e começa cada combate com o grupo restaurado. Nas lutas curtas as estratégias podem escolher as mesmas ações. A amostra é pequena e não mede a dificuldade para jogadores humanos. O teste partiu da arena da estrada com a região de cada contrato. A verificação de integração percorreu os mapas reais, validou a entrega e recarregou o save.

## Repetição

No Windows, coloque o Godot 4.4.1 de console em `tools/godot/Godot_v4.4.1-stable_win64_console.exe`. Importe primeiro o projeto no editor. O script usa uma pasta isolada para saves e cache.

```powershell
.\tools\Run-GodotQA.ps1 --headless --fixed-fps 60 res://tools/hunt_tactics.tscn *> tools/tactics.log
python tools/hunt_strategy_stats.py tools/tactics.log
.\tools\Run-GodotQA.ps1 --headless --fixed-fps 60 res://tools/hunt_qa.tscn
```

