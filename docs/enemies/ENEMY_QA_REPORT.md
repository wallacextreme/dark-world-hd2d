# ENEMY QA REPORT — DARK WORLD HD-2D REMASTER v3.0

**Data de Validação:** 2026-12-02  
**Branch:** `feature/enemy-art-remaster-v3`  
**Hardware / Driver Real:** Intel(R) UHD Graphics 630 — Direct3D 12 (`--rendering-driver d3d12`, Godot Engine v4.4.1 Forward+)  
**Modelagem / Render:** Blender 5.3.0 (`--background --gpu-backend opengl`, `BLENDER_EEVEE`) + Python 3.14

---

## 1. Resumo Executivo dos Quality Gates (GATES 0–7)

| Gate | Escopo | Resultado | Evidência / Métricas Observadas |
| --- | --- | --- | --- |
| **GATE 0** | Branch, Backup, Hashes SHA-256, `.gdignore`, Baseline QA | **PASS** | 38 PNGs v2 + 45 `.tres` + `asset_manifest.json` em backup isolado; `BASELINE_HASHES.json`; 11 suítes base exit 0 |
| **GATE 1** | Catálogo 45/45, Pesquisa Visual Playwright, Art Bible, Bancada v1 | **PASS** | `docs/enemies/ENEMY_MASTER_CATALOG.md` (45/45), 24 capturas OT2/FFR em `references/`, `ENEMY_VISUAL_SCORECARD.csv` |
| **GATE 2** | Modelagem 3D Procedural, Rigging `Armature` e Exportação `.blend`/`.glb` | **PASS** | **45 / 45** `.blend` em `assets/models/enemies_blend/` (`.gdignore`) e **45 / 45** `.glb` importados sem erro em `res://assets/models/enemies/` |
| **GATE 3** | Bake Pixel Art `7×4` (`64×64` / `128×128`), Paleta Curada & Emissivo | **PASS** | **45 / 45** `ok=True`, `issues=[]`, `0` quadros vazios, movimento > 0 em todas as 7 linhas, `0` vazamento de alfa emissivo |
| **GATE 4** | Integração Godot (Manifest, `.tres`, `--headless --import`, Combate & Bestiário) | **PASS** | `--headless --import` exit 0 em todas as ondas; `verify_bestiary_fx_audit.py`: **45 EnemyData, 51 sheets + emissives, 0 erros** |
| **GATE 5** | Bancada Comparativa HTML/Playwright (Referência vs Baseline vs Remaster) | **PASS** | `python tools/verify_enemy_workbench.py after`: `visited=45/45, broken=0, console_errors=0` |
| **GATE 6** | Regressão Completa TERRO, Bestiário 3D (`N`), VFX AAA & Campanha E2E | **PASS** | Todos os gates headless (`terro_qa_gate1/3/6_7`) e D3D12 (`terro_qa_gate8`, `bestiary_qa_gate2/3`, `vfx_aaa_gate1..4`, `--qa-gate=6, 8, 9, 10, 11, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22`) exit 0 |
| **GATE 7** | Auditoria Visual, Métricas UHD 630, Integridade de Save & Isolamento | **PASS** | `verify_sprint7_metrics.py` `white_blowout <= 0.12%` (`< 2.0%`), `slot_1.json` intacto (`3265` bytes) |

---

## 2. Resultados Detalhados de Execução (Pós-Alterações Finais)

### A. Auditorias & Bancada Playwright
- `python tools/verify_enemy_workbench.py after` -> `WORKBENCH VERIFY (after): visited=45/45, broken=0, console_errors=0`
- `python tools/verify_bestiary_fx_audit.py` -> `BESTIARY FX AUDIT PASSED WITH 0 ERRORS. (45 EnemyData, 51 7x4 sheets + emissives, 14 VFX flipbooks + ring, licenses & UI layers verified)`
- `python tools/verify_sprint7_metrics.py` -> `0.00%` estouro branco em 7 cenas e `0.12%` em Ruínas Magitek (limite `< 2.0%`)

### B. Suítes Godot Headless & D3D12 Cenas
- `tools/terro_qa_gate1.gd` -> `TERRO GATE 1 PASSED WITH 0 ERRORS.` (30 regiões, 300 andares, 30 chefes + 2 supremos)
- `tools/terro_qa_gate3.gd` -> `TERRO GATE 3 PASSED WITH 0 ERRORS.` (300/300 andares em `220.85 ms`, avg `0.736 ms/andar`)
- `tools/terro_qa_gate6_7.gd` -> `TERRO GATE 6 & 7 PASSED WITH 0 ERRORS.`
- `tools/terro_qa_gate8.tscn` -> `TERRO GATE 8 PASSED WITH 0 ERRORS.` (migração save v1->v2, recuperação `.bak`, BGMs WAV)
- `tools/bestiary_qa_gate2.tscn` -> `BESTIARY GATE 2 PASSED WITH 0 ERRORS.`
- `tools/bestiary_qa_gate3.tscn` -> `BESTIARY GATE 3 PASSED WITH 0 ERRORS.`
- `tools/vfx_aaa_gate1.tscn`..`vfx_aaa_gate4.tscn` -> **4 / 4 PASSED WITH 0 ERRORS.**

### C. Suítes E2E Completas em Direct3D 12 (`-- --qa-gate=*`)
- `--qa-gate=6` (`GATE 6 COMPLETE.`), `8` (`SPRINT 3 E2E`), `9` (`SPRINT 3.5`), `10` (`Ruínas Magitek`), `11` (`SPRINT 5`), `13` (`Coliseu 6/6 Tiers + Fênix Fase 1 & 2`), `14` (`SPRINT 7 Visual Audit`), `15` (`Party 4 Heróis`), `16..20` (`Terro + Polimento HD-2D`), `21` (`Bestiary Studio + Save v2`), `22` (`VFX AAA E2E`) -> **100% exit code 0**.
- **Correção incluída na suíte Gate 22 (`autoload/SceneTransition.gd`):** ajustado o laço `_qa22_run_action_bench` para aguardar a drenagem da fila `_action_queue` antes de validar o efeito de poderes latentes quando há turno inimigo enfileirado imediatamente antes.
- **Benchmark Real Intel UHD Graphics 630 (`--qa-gate=22`, após último ajuste):**
  - Modo **Ultra:** `5.7 FPS` (`176.14 ms/frame`) em pico de partículas/luz dinâmica com sombra projetada.
  - Modo **Leve (`F1`):** `23.1 FPS` (`43.38 ms/frame`) mantendo erosão 3D, iluminação e leitura do combate.

---

## 3. Verificação de Integridade do Usuário & Licenciamento
- **Save do usuário (`%APPDATA%\Godot\app_userdata\Dark World HD-2D\saves\slot_1.json`):** preservado intacto em `3265` bytes (`01/12/2026 15:10:41`).
- **Isolamento de referências:** `.gdignore` ativo em `references/`, `docs/`, `tools/` e `assets/models/enemies_blend/`; nenhum asset de terceiros empacotado em `res://assets/`.
- **Bestiário 3D (`ui/BestiaryMenu.gd`):** modos adicionais `Vista: Sprite HD-2D / Modelo 3D` e `Emissivo: Normal / Destaque` validados com `get_vfx_child_count() == 0` e `SubViewport.UPDATE_DISABLED` ao fechar.
