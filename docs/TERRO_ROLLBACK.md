# TERRO: THE SCAR OF THE WORLD — PROCEDIMENTO DE ROLLBACK

Este documento define os procedimentos seguros de restauração para cada etapa da expansão **Terro**, garantindo que **saves reais do usuário** e o projeto base **Dark World HD-2D (`v1.1.0`)** possam ser recuperados sem perda de dados.

---

## 1. Snapshot Externo Completo (Pré-Implementação)

- **Localização (fora do projeto):** `C:\Users\Usu\Documents\Workspace 2026\dark_world_backups\terro_pre_implementation_20261201_160954\`
- **Conteúdo:**
  - `repo.bundle`: bundle Git completo (`main` @ `7ac97d5`, tags `v1.0.0` e `v1.1.0`).
  - `source_snapshot/`: cópia integral do código, cenas, shaders, recursos e assets (sem `.godot/`, `builds/` ou binários descartáveis).
  - `user_saves_backup/`: cópia original de `%APPDATA%\Godot\app_userdata\Dark World HD-2D\saves\slot_1.json` e `settings.cfg`.
  - `BACKUP_MANIFEST.txt`: manifesto de integridade.

### Restaurar Saves Reais do Usuário (Sem Alterar Código)
```powershell
$appdata = "$env:APPDATA\Godot\app_userdata\Dark World HD-2D"
Copy-Item "C:\Users\Usu\Documents\Workspace 2026\dark_world_backups\terro_pre_implementation_20261201_160954\user_saves_backup\saves\*" "$appdata\saves\" -Force
```

### Restaurar Projeto Limpo a partir do Bundle (Em Diretório Separado)
```powershell
git clone "C:\Users\Usu\Documents\Workspace 2026\dark_world_backups\terro_pre_implementation_20261201_160954\repo.bundle" DarkWorld_Restored
```

---

## 2. Rollback por Branch / Checkpoint Git (Não Destrutivo)

Sempre faça backup dos saves antes de testar rollback de persistência (`Etapa 8`). Nunca utilize `git push --force` nem `git clean -fdx` em diretórios que contenham artefatos locais necessários (`tools/godot/`, `builds/`).

### Voltar ao Baseline `v1.1.0` Intacto (`main`)
```powershell
git checkout main
```

### Reverter Apenas o Último Checkpoint Aprovado de uma Etapa
1. Liste os commits recentes da branch `feature/terro-procedural-expeditions`:
   ```powershell
   git log --oneline -n 12
   ```
2. Reverta de forma segura (criando um commit reverso que preserva histórico):
   ```powershell
   git revert --no-edit <commit_hash>
   ```
3. Se houver alterações ainda não commitadas apenas nos arquivos novos da etapa em curso, descarte seletivamente **somente** os caminhos da etapa após revisar `git status --short`:
   ```powershell
   git status --short
   git restore --staged --worktree <caminho_especifico_da_etapa>
   ```

---

## 3. Mapa de Rollback por Etapa

| Etapa | Escopo Tocado | Ação de Rollback Segura |
| :--- | :--- | :--- |
| **Etapa 0** | Apenas `docs/TERRO_*.md` + branch + backup externo | `git revert <hash>` ou `git checkout main` |
| **Etapa 1** | Novos módulos `scripts/terro/*.gd`, `tools/terro_qa_gate1.gd`, docs | `git revert <hash>` (zero alteração em código existente) |
| **Etapa 2** | `TerroSanctuary.tscn`, `WorldMap.gd`, transições do Santuário | `git revert <hash>` + validar `--qa-gate=8, 12` |
| **Etapa 3** | Gerador procedural 3D, kits modulares, `tools/terro_qa_gate3.gd` | `git revert <hash>` |
| **Etapa 4** | Região 1 do Fosso (1–10), sprites/inimigos/chefe Fosso R1 | `git revert <hash>` |
| **Etapa 5** | Região 1 da Torre (1–10), bênçãos, guardião Torre R1 | `git revert <hash>` |
| **Etapa 6** | Hooks aditivos em `BattleManager.gd`, `TerroCombatController` | `git revert <hash>` + validar `--qa-gate=6, 10, 13, 15` |
| **Etapa 7** | Expansão 300 andares, 30 chefes, equipamentos/recompensas Terro | `git revert <hash>` |
| **Etapa 8** | Migração `SaveManager.gd` v1→v2, checkpoints | `git revert <hash>` + restaurar `user_saves_backup` + validar `--qa-gate=12` |
| **Etapa 9** | Polimento visual HD-2D, áudio, presets Ultra/Leve | `git revert <hash>` + validar `--qa-gate=14` |
| **Etapa 10** | QA final, screenshots, exportação Windows e docs finais | `git revert <hash>` |
