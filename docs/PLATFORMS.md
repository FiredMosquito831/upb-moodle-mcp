# Platforme: Claude Code, Codex, opencode, Antigravity

Fiecare platformă are un adaptor izolat, cu comenzile și evidența proprii. Modelul și regulile comune sunt în [HARNESSES.md](HARNESSES.md). Aici e ce face fiecare și unde ajung fișierele.

`upb-moodle install` configurează pluginul sau serverul MCP în fiecare CLI, folosind mecanismul lui nativ. Aici e ce face fiecare și unde ajung fișierele.

## Scopuri

| Scop | Unde e disponibil | Opțiune |
|---|---|---|
| `global` (implicit) | în toate folderele, pentru contul tău | `--scope global` |
| `local` / `project` | doar în folderul proiectului (`project` e alias) | `--scope local --project-dir DIR` (recomandat) |

**Mod (`--mode`):** `auto` (implicit) folosește pluginul acolo unde există (Claude Code, Codex, Antigravity) și doar serverul MCP pe opencode/opencode2. `plugin` forțează pluginul; `mcp` adaugă doar serverul MCP, fără skill-uri. `uninstall` curăță ambele mecanisme, oricum ai instalat.

**Skill-uri (`--preset` / `--skills`):** șapte skill-uri sunt incluse: `upb-moodle`, `materials-sync`, `study-pack`, `homework-submit`, `study-method`, `student-profile` și `humanizer` (MIT, vendored). Preseturi: `full` (implicit, toate), `core`, `study`, `skills-only` (fără MCP), `humanizer-only`. Pentru altă combinație: `--skills materials-sync,study-pack --no-mcp`; se creează un bundle local în `~/.upb-moodle/state/bundles/`.

Folderul proiectului este `--project-dir`. Dacă nu-l dai, este folderul de unde rulezi comanda. Exemplu: rulezi `upb-moodle install claude --scope project` din `D:\Projects2\Facultate`, iar configurarea ajunge în `D:\Projects2\Facultate\.claude\settings.json`, nu într-un subfolder.

**Subfoldere:** scope-ul de proiect nu se aplică în subfoldere. Pornește clientul din folderul exact unde ai instalat. Dacă vrei serverul în toate subfolderele, folosește scope global (`upb-moodle install` fără `--scope`). Detalii pe client: [MCP.md](MCP.md#conectarea-clienților).

Schimbarea de scop curăță celălalt scop. Motivul: două servere cu același nume se dublează. Dacă instalezi pe proiect, scot instalarea globală a acelui CLI, și invers.

| Platformă | Global | Project |
|---|---|---|
| Claude Code | plugin + marketplace, scope `user` | plugin + marketplace, scope `local` (în `.claude/settings.json` din folder) |
| Codex | plugin + marketplace (în `~/.codex`) | doar serverul MCP, în `.codex/config.toml` din folder |
| opencode | `~/.config/opencode/opencode.json` (`mcp.<nume>`) + skill-uri în `~/.config/opencode/skills/` | `opencode.json` + `.opencode/skills/` în folder |
| opencode2 | `~/.config/opencode/opencode.json` (`mcp.servers.<nume>`) + aceleași skill-uri | `opencode.json` + `.opencode/skills/` în folder |
| Antigravity | doar global (`agy`) | nu are: comanda e sărită cu un mesaj |

## Claude Code

**Ce instalează:** marketplace-ul `upb-moodle-marketplace` și pluginul `upb-moodle` (cu serverul MCP, skill-ul și comenzile `/upb-login`, `/upb-deadlines`, `/upb-download`).

**Instalare:**

```powershell
upb-moodle install claude                              # global, preset full (toate skill-urile)
upb-moodle install claude --scope local                 # recomandat: doar folderul curent
upb-moodle install claude --mode mcp --scope global     # doar serverul MCP, fără skill-uri
upb-moodle install claude --preset study --scope local  # fără humanizer

npx -y upb-moodle-mcp install claude --scope local      # direct, fără instalare globală
```

Manual, în Claude Code:

```text
/plugin marketplace add FiredMosquito831/upb-moodle-mcp
/plugin install upb-moodle@upb-moodle-marketplace
```

**Verificare:** `claude plugin list` arată `upb-moodle@upb-moodle-marketplace` (mod plugin). `claude mcp list` arată serverul `plugin:upb-moodle:upb-moodle` sau `upb-moodle` (mod `mcp`) cu statusul `Connected`.

**După instalare sau update:** repornește Claude Code. Configurarea nouă intră în vigoare abia la repornire.

**Dezinstalare:** `upb-moodle uninstall claude` (scoate pluginul **și** serverul adăugat direct). Sau `npx -y upb-moodle-mcp uninstall claude --scope project`.

## Codex

**Ce instalează:**
- global: marketplace-ul și pluginul, în `~/.codex`. Pluginul aduce serverul MCP și skill-ul.
- project: doar serverul MCP, în `.codex/config.toml` din folder. Pluginul nu se instalează pe proiect, pentru că Codex ține marketplace-urile global.

**Instalare:**

```powershell
upb-moodle install codex                               # global, plugin (mod auto)
upb-moodle install codex --scope project               # doar folderul curent, MCP în .codex/config.toml
upb-moodle install codex --mode mcp                     # doar `codex mcp add upb-moodle`, global

npx -y upb-moodle-mcp install codex --scope project
```

Manual:

```text
codex plugin marketplace add FiredMosquito831/upb-moodle-mcp
codex plugin add upb-moodle@upb-moodle-marketplace
```

**Important pentru proiect:** Codex cere să marchezi folderul ca proiect de încredere, prima dată când îl deschizi. Fără asta, `.codex/config.toml` nu se încarcă.

**Verificare:** `codex plugin list` arată `upb-moodle@upb-moodle-marketplace  installed, enabled` (global). Pentru proiect, verifică că `.codex/config.toml` conține `[mcp_servers.upb-moodle]`.

**Dezinstalare:** `upb-moodle uninstall codex` (plugin, server MCP global și blocul din proiect). Sau `npx -y upb-moodle-mcp uninstall codex --scope all`.

## opencode

**Ce instalează:**
- global: `mcp.upb-moodle` și `instructions` (calea către skill) în `~/.config/opencode/opencode.json`. Skill-ul e copiat în `~/.config/opencode/upb-moodle/SKILL.md`.
- project: `mcp.upb-moodle` în `opencode.json` din folder. Fără `instructions`, pentru că serverul MCP își trimite singur descrierea.

Fișierul existent e păstrat: instalatorul adaugă doar cheia `upb-moodle` și face copie `.bak` înainte de scriere. Dacă fișierul nu e JSON valid, instalatorul se oprește și nu-l modifică.

**Instalare:**

```powershell
upb-moodle install opencode                            # global
upb-moodle install opencode --scope local               # doar folderul curent
npx -y upb-moodle-mcp install opencode --scope local
```

`--mode plugin` e refuzat: OpenCode 1 nu are pluginuri pentru acest server.

Skill-urile selectate se copiază în `~/.config/opencode/skills/<nume>/SKILL.md` (global) sau `<proiect>/.opencode/skills/<nume>/SKILL.md` (local), iar configul primește o intrare în `skills`. Instalatorul nu șterge alte skill-uri.

**Verificare:** `opencode mcp list` arată `upb-moodle connected`; skill-urile apar în folderul `skills/`.

**Notă:** `opencode.json` de proiect conține calea Python a calculatorului unde ai instalat. Dacă comiți fișierul, alt calculator nu-l va putea porni. Adaugă-l în `.gitignore` dacă nu vrei să-l distribui.

**Dezinstalare:** `upb-moodle uninstall opencode` (sau `npx -y upb-moodle-mcp uninstall opencode`).

## OpenCode 2 (`opencode2`)

**Ce instalează:** serverul MCP în `mcp.servers.upb-moodle` din `~/.config/opencode/opencode.json` (global) sau din `<proiect>/opencode.json` (proiect). Nu atinge `mcp.upb-moodle` folosit de OpenCode 1, deci ambele versiuni pot rămâne instalate simultan în același fișier.

**Instalare:**

```powershell
upb-moodle install opencode2                           # global
upb-moodle install opencode2 --scope local              # doar folderul curent
npx -y upb-moodle-mcp install opencode2 --scope local
```

Ca și la OpenCode 1, fișierul existent e păstrat, se face copie `.bak`, iar JSON-ul invalid nu e modificat.

**Verificare:** `opencode2 debug config` arată cheia `mcp.servers.upb-moodle`; `opencode2 mcp list` arată serverul (după repornire).

**Dezinstalare:** `upb-moodle uninstall opencode2` — scoate doar `mcp.servers.upb-moodle`; celelalte servere și intrarea OpenCode 1 rămân.

## Google Antigravity (`agy`)

**Ce instalează:** serverul MCP (`agy mcp add upb-moodle`) și pluginul cu skill-ul (`agy plugin install`).

**Doar global.** Antigravity nu are instalare pe proiect. Cu `--scope project`, comanda o sare și întoarce un mesaj explicit.

```powershell
upb-moodle install antigravity                         # MCP + toate skill-urile
upb-moodle install antigravity --preset core            # MCP + skill-ul de bază
upb-moodle install antigravity --mode mcp               # doar `agy mcp add`
npx -y upb-moodle-mcp install antigravity
```

**Sursa pluginului:** dacă marketplace-ul e un clone local, pluginul vine din el. Dacă e `owner/repo`, instalatorul clonează repo-ul în `~/.upb-moodle/repo` (și face `git pull` la fiecare rulare).

**Verificare:** `agy mcp list` arată `upb-moodle` cu statusul `enabled`. `agy plugin list` arată importul pluginului.

**Dezinstalare:** `upb-moodle uninstall antigravity` (serverul MCP și pluginul). Sau `npx -y upb-moodle-mcp uninstall antigravity`.

## Fișiere atinse

| Platformă | Global | Project |
|---|---|---|
| Claude Code | gestionat de `claude plugin` (scope `user`) | `<proiect>/.claude/settings.json` (gestionat de `claude plugin`) |
| Codex | gestionat de `codex plugin` (în `~/.codex`) și `~/.codex/config.toml` (curățat) | `<proiect>/.codex/config.toml` |
| opencode | `~/.config/opencode/opencode.json` (`mcp.<nume>`, + `.bak`), `~/.config/opencode/upb-moodle/SKILL.md` | `<proiect>/opencode.json` (+ `.bak`) |
| opencode2 | `~/.config/opencode/opencode.json` (`mcp.servers.<nume>`, + `.bak`) | `<proiect>/opencode.json` (+ `.bak`) |
| Antigravity | gestionat de `agy` | — |
| Toate | token în Credential Manager sau în `~/.upb-moodle/config.json` | — |

Instalatorul nu modifică alte servere MCP din aceste fișiere.

## Linux și macOS

Calea de configurare pentru opencode (`~/.config/opencode`) și Codex (`~/.codex`) e aceeași pe Linux. Logica de instalare din pachet e testată pe Linux (suita de teste rulează în WSL Ubuntu 24.04 și în CI).

Nu am verificat încă pe Linux comenzile reale ale CLI-urilor (`claude`, `codex`, `opencode`, `agy`). Dacă ai un calculator Linux cu ele instalate, rulează `upb-moodle doctor` și spune-mi ce iese.

macOS nu e testat.

## Repornire și update

- Claude Code: repornește după `install` sau `update`.
- Codex, opencode, Antigravity: repornește clientul dacă nu vezi serverul.
- Procesele MCP vechi rămân pornite până le închizi. `upb-moodle doctor` le numără.

## Verificare generală

```powershell
upb-moodle doctor
```

Pentru fiecare platformă vezi `instalat`, `skipped` (nu e instalat sau CLI-ul lipsește) sau `error`.
