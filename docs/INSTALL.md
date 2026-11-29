# Instalare

## Ce ai nevoie

| | Windows | Linux | macOS |
|---|---|---|---|
| Python | 3.10+ (testat cu 3.13) | 3.10+ (testat cu 3.12, Ubuntu 24.04) | 3.10+ (netestat) |
| `git` | da | da | da |
| `pipx` | `python -m pip install --user pipx` | `python3 -m pip install --user pipx` | la fel |
| Node.js 18+ și npm | doar pentru varianta npm | doar pentru varianta npm | doar pentru varianta npm |
| Browser pentru login | Edge sau Chrome instalat (detectat automat) | Chromium (comanda afișată de `upb-moodle login`), sau `--method manual` | Chromium (netestat) |
| Clipboard pentru `--method manual` | PowerShell (inclus) | `xclip`, `xsel` sau `wl-paste` | `pbpaste` (inclus) |
| Credential Manager | Windows Credential Manager (inclus) | Secret Service (GNOME Keyring, KWallet), altfel fișier `chmod 600` | Keychain (netestat) |
| CLI-urile pe care vrei să le configurezi | `claude`, `codex`, `opencode`, `agy` | la fel | la fel |

Nu ai nevoie de toate CLI-urile. `upb-moodle install claude` funcționează și dacă ai doar Claude Code.

Alege una dintre variantele 1 și 2. Rezultatul e același: pachetul Python `upb-moodle`, cu comenzile `upb-moodle` și `upb-moodle-mcp` în PATH.

## Varianta 1: pipx (recomandată)

Pipx instalează aplicațiile Python în medii izolate și le pune în `PATH`. Îl instalezi o singură dată.

```bash
pipx install git+https://github.com/FiredMosquito831/upb-moodle-mcp.git
upb-moodle login
upb-moodle install
upb-moodle doctor
```

| Comandă | Ce face |
|---|---|
| `pipx install git+…` | instalează `upb-moodle` și serverul MCP, izolat de restul Python-ului |
| `upb-moodle login` | deschide browserul; te loghezi cu UPB Login o singură dată, iar tokenul se salvează în Credential Manager |
| `upb-moodle install` | adaugă pluginul în toate CLI-urile găsite: Claude Code, Codex, opencode, Antigravity |
| `upb-moodle doctor` | verifică instalarea și arată ce lipsește |

`upb-moodle install` pune pluginul global, pentru tot calculatorul. Pentru folderul curent, folosește `upb-moodle install --scope project` (vezi [Instalare pe proiect](#instalare-pe-proiect)).

## Varianta 2: npm

Pachetul npm `upb-moodle-mcp` e un launcher. Codul e în pachetul Python, pe care îl instalează scriptul de instalare, prin pipx. Ai nevoie de Node.js 18+ și de Python 3.10+. Git e recomandat, nu obligatoriu.

```bash
npm install -g upb-moodle-mcp
upb-moodle login
upb-moodle install
upb-moodle doctor
```

Scriptul de instalare (`postinstall`) face, în ordine:

1. Dacă modulul `upb_moodle` există deja în Python, nu face nimic.
2. Altfel, instalează pipx cu `pip --user`, dacă lipsește, și rulează `pipx ensurepath`.
3. Instalează pachetul Python prin pipx, din prima sursă disponibilă: `git` (dacă e în PATH), apoi arhiva de pe GitHub descărcată cu `curl`, apoi arhiva direct, pe care pip o descarcă singur.

Scriptul nu oprește niciodată `npm install`. Dacă un pas eșuează, afișează ce trebuie făcut. După ce rezolvi cauza, reia cu:

```bash
npm rebuild -g upb-moodle-mcp
```

Instalarea durează câteva minute, iar npm nu afișează mesajele scriptului până la final. Ca să vezi progresul:

```bash
npm install -g --foreground-scripts upb-moodle-mcp
```

**Preseturi și skill-uri.** Implicit se instalează toate cele șapte skill-uri (`--preset full`): `upb-moodle`, `materials-sync`, `study-pack`, `homework-submit`, `study-method`, `student-profile`, `humanizer`. Alte preseturi: `core`, `study`, `skills-only` (fără MCP), `humanizer-only`. Pentru combinații arbitrare: `--skills materials-sync,study-pack --no-mcp`. Scope-ul implicit e `global`; `--scope local` (sau aliasul `project`) e recomandat, ca să nu atingi alte proiecte. Profilul local se gestionează cu `upb-moodle profile show|set|clear`.

**Fără instalare globală.** După ce ai npm, poți rula orice comandă direct:

```bash
npx -y upb-moodle-mcp auth-status
npx -y upb-moodle-mcp courses --faculty ETTI --year 1 --sem 1
```

`npx upb-moodle-mcp` trimite argumentele către CLI, la fel ca `upb-moodle`. La prima rulare instalează și pachetul Python, cum face `npm install`. Pentru clienții MCP folosește instalarea globală, ca să existe o comandă fixă `upb-moodle-mcp` în PATH. Detalii despre binare: [MCP.md](MCP.md).

### Adăugarea/înlăturarea serverului direct din npm

Nu trebuie să instalezi pachetul global ca să configurezi un client. Comenzile de mai jos funcționează prin `npx`, cu același `--scope` și `--mode` ca în [PLATFORMS.md](PLATFORMS.md):

```bash
# Claude Code — plugin în proiect
npx -y upb-moodle-mcp install claude --scope project

# Claude Code — doar serverul MCP, global
npx -y upb-moodle-mcp install claude --mode mcp --scope global

# Codex — server MCP în .codex/config.toml din folder
npx -y upb-moodle-mcp install codex --scope project

# opencode 1 / opencode 2 (fișier opencode.json)
npx -y upb-moodle-mcp install opencode --scope project
npx -y upb-moodle-mcp install opencode2 --scope global

# Antigravity (doar global)
npx -y upb-moodle-mcp install antigravity --mode mcp

# Toate, apoi verificare și înlăturare
npx -y upb-moodle-mcp install all --scope local
npx -y upb-moodle-mcp install claude --preset study --scope local
npx -y upb-moodle-mcp install codex --skills materials-sync,study-pack --no-mcp
npx -y upb-moodle-mcp doctor
npx -y upb-moodle-mcp uninstall claude --scope project
npx -y upb-moodle-mcp uninstall all --scope all
```

După `npm install -g upb-moodle-mcp` ai și binarele scurte: `upb-moodle-install`, `upb-moodle-uninstall`, `upb-moodle-update`, `upb-moodle-doctor`. Ele primesc aceiași argumente, fără cuvântul `install`/`uninstall`:

```bash
upb-moodle-install claude --scope project --mode plugin
upb-moodle-uninstall claude --scope project
```

`uninstall` scoate atât pluginul, cât și serverul adăugat direct, indiferent de modul folosit la instalare. Nu atinge alte servere MCP. Setează `UPB_MOODLE_NO_AUTO_INSTALL=1` dacă vrei ca lipsa pachetului Python să fie eroare, nu instalare automată.

## Varianta 3: script automat

Scripturile din repo fac tot din clonă: instalează pachetul, instalează Chromium (doar Linux și macOS), te loghează, configurează CLI-urile și rulează `doctor`.

```bash
git clone https://github.com/FiredMosquito831/upb-moodle-mcp.git
cd upb-moodle-mcp
```

**Windows (PowerShell):**

```powershell
powershell -ExecutionPolicy Bypass -File scripts\bootstrap.ps1
```

Parametri: `-Source owner/repo`, `-Targets claude,codex`, `-Scope project`, `-SkipLogin`.

**Linux și macOS (bash):**

```bash
bash scripts/bootstrap.sh
```

Variabile: `TARGETS="claude codex"`, `SCOPE=project`, `SKIP_LOGIN=1`, `SKIP_BROWSER=1`, `PYTHON=python3.12`, și un argument opțional `owner/repo` pentru sursa marketplace-ului.

**Atenție:** `SCOPE=project` și `-Scope project` instalează în folderul de unde rulezi scriptul, nu în clonă.

## Varianta 4: pas cu pas, din clonă

Pentru dezvoltare, unde vrei ca modificările din cod să fie active imediat:

```bash
git clone https://github.com/FiredMosquito831/upb-moodle-mcp.git
cd upb-moodle-mcp
python -m pip install -e .            # pachetul, editabil
upb-moodle login                      # token (browser sau manual)
upb-moodle install                    # toate CLI-urile, global
upb-moodle doctor                     # verificare
```

Pe Linux, înainte de `login` (metoda browser), instalează Chromium cu același Python cu care ai instalat pachetul (comanda exactă o afișează și `upb-moodle login`, dacă browserul lipsește):

```bash
python -m playwright install chromium
```

Pe Linux, pentru `--method manual`, ai nevoie de un utilitar de clipboard (`xclip`, `xsel` sau `wl-paste`).

## Varianta 5: pip direct

Fără pipx, în Python-ul tău global sau într-un venv:

```bash
python -m pip install git+https://github.com/FiredMosquito831/upb-moodle-mcp.git
upb-moodle login
upb-moodle install
```

## Instalare pe proiect

Dacă vrei ca serverul să fie disponibil doar într-un folder:

```powershell
cd D:\Projecte\mai-ales-acest-folder
upb-moodle install claude codex opencode --scope project
```

Folderul curent e folosit fiindcă nu ai dat `--project-dir`. Antigravity rămâne global. Detalii: [PLATFORMS.md](PLATFORMS.md).

## Actualizare

### Cu pipx

```bash
pipx install --force git+https://github.com/FiredMosquito831/upb-moodle-mcp.git
upb-moodle update
```

`pipx upgrade` nu aduce codul nou din GitHub, deci folosește `--force`.

### Cu npm

```bash
npm install -g upb-moodle-mcp@latest
pipx install --force git+https://github.com/FiredMosquito831/upb-moodle-mcp.git
upb-moodle update
```

Scriptul npm nu actualizează pachetul Python dacă există deja, așa că îl actualizezi separat, cu aceeași metodă ca la instalare. Dacă l-ai instalat cu pip: `python -m pip install --upgrade git+https://github.com/FiredMosquito831/upb-moodle-mcp.git`.

Repornește Claude Code după `update`. Dacă actualizarea cere să închizi procese, închide clienții MCP (`upb-moodle doctor` îi numără) și rulează din nou.

## Dezinstalare

Pachetul are mai multe părți, instalate separat. Rulează întâi pașii care folosesc `upb-moodle`, apoi șterge pachetul.

```bash
upb-moodle uninstall                  # scoate pluginul din toate CLI-urile, ambele scopuri
upb-moodle logout --forget-browser    # șterge tokenul și sesiunea UPB din browser
npm uninstall -g upb-moodle-mcp       # doar dacă ai instalat cu npm: scoate launcherul
pipx uninstall upb-moodle             # pachetul Python, dacă l-ai instalat cu pipx
```

Dacă ai instalat pachetul Python cu pip, în loc de `pipx uninstall` rulează `python -m pip uninstall upb-moodle`.

`npm uninstall` nu șterge pachetul Python. Pluginul din proiecte e scris în folderul unde l-ai instalat. Pentru fiecare astfel de folder, rulează `upb-moodle uninstall --project-dir <folder>`.

## Verificare după instalare

```bash
upb-moodle auth-status                # ești logat?
upb-moodle courses --year 1 --sem 1   # citire reală
upb-moodle doctor                     # starea platformelor
```

Teste offline (din clona repo-ului): `python -m unittest discover -s tests`.

## Probleme

Vezi [TROUBLESHOOTING.md](TROUBLESHOOTING.md).
