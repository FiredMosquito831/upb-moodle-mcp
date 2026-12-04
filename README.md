# upb-moodle: POLITEHNICA București (curs.upb.ro/2026) pentru agenți AI

[![CI](https://github.com/FiredMosquito831/upb-moodle-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/FiredMosquito831/upb-moodle-mcp/actions/workflows/ci.yml)
[![Licență: Apache 2.0](https://img.shields.io/badge/licen%C8%9B%C4%83-Apache%202.0-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)

Client Python, CLI, server MCP și plugin pentru Moodle-ul Politehnica București. Îți permite să folosești contul tău de Moodle din Claude Code, Codex, opencode și Google Antigravity: cursuri, materiale, teme, forumuri, note, quizuri, notificări și termene.

**In English:** an MCP server, CLI and plugin that gives AI agents (Claude Code, Codex, opencode, Google Antigravity) access to your Moodle account at POLITEHNICA București / curs.upb.ro/2026: courses, course materials, assignments, forums, grades, quizzes, notifications and deadlines. Keywords: Moodle, POLITEHNICA București, Politehnica Bucharest, UPB, curs.upb.ro, MCP, Model Context Protocol, Claude Code plugin, Codex plugin, opencode, Antigravity, student tools.

**Site:** [upb-moodle-mcp.danubelabs.net](https://upb-moodle-mcp.danubelabs.net/) — instalare, referința comenzilor și a uneltelor, ghiduri, în română și engleză.

Proiectul este derivat din [ase-moodle-mcp](https://github.com/FiredMosquito831/ase-moodle-mcp), adaptat pentru structura de cursuri și login-ul UPB. Vezi [Licență și sursă](#licență-și-sursă).

## Ce poate face

- listează cursurile după facultate, program, an de studiu, semestru și serie;
- descarcă materialele unui curs sau ale unui an, în paralel: fișiere, pagini, linkuri, teme, forumuri, quizuri, note;
- citește temele, starea trimiterii și feedbackul; vede dacă o temă are ciorne;
- trimite teme (ciornă sau final), răspunde pe forum, deschide discuții (cu confirmarea ta);
- răspunde la quizuri: citește întrebările, salvează răspunsurile, trimite încercarea (cu aprobarea ta);
- vede notificările și termenele, marchează notificările ca citite;
- apelează orice funcție Web Service Moodle disponibilă pentru token (450 pe curs.upb.ro/2026).

**Ce nu poate face:** activitățile **VPL** (Virtual Programming Lab, folosite la laboratoare) nu au funcții Web Service. Apar în structura cursului, dar nu pot fi deschise sau trimise prin API.

## Instalare

Ai nevoie de Python 3.10+. Poți instala cu [pipx](https://pipx.pypa.io/stable/installation/) (fără Node.js) sau cu npm (dacă ai Node.js 18+). Rezultatul e același.

Cu pipx. Pipx se instalează o singură dată: `python -m pip install --user pipx`.

```bash
pipx install git+https://github.com/FiredMosquito831/upb-moodle-mcp.git
upb-moodle login
upb-moodle install
upb-moodle doctor
```

Cu npm:

```bash
npm install -g upb-moodle-mcp
upb-moodle login
upb-moodle install
upb-moodle doctor
```

Instalarea prin npm pune și pachetul Python, prin pipx. La prima instalare durează câteva minute, iar npm nu afișează progresul. Pentru progres: `npm install -g --foreground-scripts upb-moodle-mcp`.

Fără instalare globală, după ce ai npm: `npx upb-moodle-mcp auth-status`.

| Comandă | Ce face |
|---|---|
| `pipx install git+…` sau `npm install -g upb-moodle-mcp` | instalează `upb-moodle` și serverul MCP (pachetul Python, izolat de restul Python-ului) |
| `upb-moodle login` | te loghezi în Moodle în browser, cu UPB Login (o singură dată) |
| `upb-moodle install` | adaugă pluginul sau serverul MCP în Claude Code, Codex, opencode, opencode2 și Antigravity |
| `upb-moodle uninstall` | scoate pluginul și/sau serverul MCP, din scopul ales |
| `upb-moodle doctor` | verifică instalarea și arată ce lipsește |

Doar pentru folderul curent: `upb-moodle install --scope project`. Dacă nu ai Edge sau Chrome, login-ul cere Chromium: rulează comanda pe care o afișează `upb-moodle login` (conține Python-ul în care e instalat pachetul).

Actualizare și dezinstalare, pe fiecare metodă: [actualizare](docs/INSTALL.md#actualizare), [dezinstalare](docs/INSTALL.md#dezinstalare). Dezinstalarea completă are mai mulți pași, pentru că pluginul și pachetul sunt instalate separat.

Pașii detaliați, cerințele și toate variantele (pipx, npm, script, pip) sunt în [docs/INSTALL.md](docs/INSTALL.md).

## Comenzi de bază

```powershell
upb-moodle login                              # token (browser; UPB Login + cod unic)
upb-moodle auth-status                        # ești logat?
upb-moodle install                            # configurează toate CLI-urile (global)
upb-moodle install claude --scope project     # doar folderul curent
upb-moodle install codex --mode mcp           # doar serverul MCP, global
upb-moodle install opencode2 --scope project  # OpenCode 2, în proiect
upb-moodle uninstall claude --scope project   # scoate pluginul și MCP-ul din folder
upb-moodle codex doctor                       # un singur harness: install|update|uninstall|doctor
upb-moodle doctor                             # starea instalării
upb-moodle deadlines --days 14
upb-moodle courses --faculty ETTI --year 1 --sem 1
upb-moodle download --year 1 --sem 1 --out D:\Materiale
npx upb-moodle-mcp deadlines --days 14        # la fel, fără instalare globală (după npm)
```

Lista completă: [docs/USAGE.md](docs/USAGE.md).

## Documentație

| Document | Ce conține |
|---|---|
| [docs/INSTALL.md](docs/INSTALL.md) | cerințe pe Windows și Linux, variantele de instalare (pipx, npm, script, pip), actualizare, dezinstalare |
| [docs/USAGE.md](docs/USAGE.md) | referința CLI: fiecare comandă, opțiune, exemplu, coduri de ieșire |
| [docs/MCP.md](docs/MCP.md) | cele 28 de unelte MCP, prompturile, resursele, conectarea clienților |
| [docs/PLATFORMS.md](docs/PLATFORMS.md) | Claude Code, Codex, opencode, Antigravity: ce se instalează, scopurile, fișierele atinse |
| [docs/HARNESSES.md](docs/HARNESSES.md) | adaptoarele izolate: comenzile per harness, evidența fiecăruia, ce returnează `doctor` |
| [docs/AUTH.md](docs/AUTH.md) | obținerea tokenului, unde e stocat, parola UPB, deconectare |
| [docs/CONFIGURATION.md](docs/CONFIGURATION.md) | variabile de mediu, `.env`, `config.json`, folderul de descărcare |
| [docs/SAFETY.md](docs/SAFETY.md) | confirmări, garda pentru ciorne, politica pentru quizuri, reguli de utilizare |
| [docs/SECURITATE-PE-INTELES.md](docs/SECURITATE-PE-INTELES.md) | noțiuni de bază despre secrete, explicate simplu |
| [docs/TESTING.md](docs/TESTING.md) | suita de teste, serverul Moodle fals, CI, ce e și ce nu e testat |
| [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) | structura codului, cum adaugi o funcție, versiuni, lansare |
| [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) | erori frecvente și cum le rezolvi |

## Skill-uri incluse

Pe lângă serverul MCP, pachetul include șapte skill-uri: `upb-moodle` (bază), `materials-sync` (sincronizare add-only cu hash și structură de foldere), `study-pack` (sinteză, cheatsheet, quiz, flashcards), `homework-submit` (verificare și trimitere cu aprobare), `study-method` (spec-first, verificare, handoff), `student-profile` (preferințe locale fără secrete) și `humanizer` (MIT, vendored din [blader/humanizer](https://github.com/blader/humanizer), cu LICENSE și atribuire).

**Alege item cu item**: `--items mcp,upb-moodle,materials-sync,humanizer`. Preseturile de mai jos sunt doar scurtături.

Preseturi de instalare: `full` (implicit, toate), `core`, `study`, `skills-only`, `humanizer-only`. Combinații arbitrare cu `--skills lista --no-mcp`. Scope implicit `global`; `--scope local` (sau `project`) e recomandat. Vezi [PLATFORMS.md](docs/PLATFORMS.md).

## Stare verificată

Verificat pe contul real (noiembrie 2026), pe Moodle 5.3.1+:

- autentificare prin browser (UPB Login / Keycloak, cu cod unic) și salvare în Credential Manager;
- cursuri (facultate, program, an, semestru, serie), teme, forumuri, notificări, termene, note, quizuri (citire);
- descărcarea unui curs: fișiere, pagini, linkuri, JSON brut, fără erori; a doua rulare nu descarcă nimic;
- 450 de funcții Web Service disponibile pentru token; toate cele 24 folosite obligatoriu de pachet există;
- erori fără efecte: obiecte inexistente, fișier inexistent, funcție lipsă;
- testele trec pe Windows.

Netestat pe contul real: `update` pentru toate platformele și o trimitere reală cu ciorne activate (pe UPB temele nu au ciorne). Detalii în [docs/TESTING.md](docs/TESTING.md).

## Limite

- Activitățile VPL nu au Web Service: se văd în structură, dar nu se descarcă și nu se trimit.
- Funcțiile Web Service sunt cele ale serviciului mobil Moodle. Ce există doar în interfața web nu se acoperă.
- Tokenul mobil creat prin `launch.php` nu apare în pagina Chei de securitate pe Moodle 5.3, deci nu poate fi revocat de acolo; vezi [docs/AUTH.md](docs/AUTH.md#deconectare-și-revocare).
- Antigravity se instalează doar global.
- macOS nu e testat.

## Licență și sursă

Cod sub [Apache License 2.0](LICENSE). Proiectul este derivat din [ase-moodle-mcp](https://github.com/FiredMosquito831/ase-moodle-mcp), © FiredMosquito831, și păstrează notele de copyright din [NOTICE](NOTICE). Dacă distribui sau modifici codul, păstrezi notele de copyright și menționezi sursa (repo-ul și autorul).
