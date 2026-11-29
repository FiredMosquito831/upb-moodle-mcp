# Referință CLI (`upb-moodle`)

Toate comenzile scriu JSON pe stdout. Erorile merg pe stderr, ca JSON `{"error": "...", "message": "..."}`.

**Coduri de ieșire**

| Cod | Înseamnă |
|---|---|
| `0` | reușit |
| `1` | eroare (Moodle, token lipsă, fișier inexistent, ciorne dezactivate la tema respectivă) |
| `2` | acțiune de scriere blocată: lipsește `--yes` (confirmarea) |
| `3` | `install`, `update` sau `doctor` a găsit o problemă |

**Scrieri.** Comenzile care modifică contul (trimiteri, răspunsuri, quiz, notificări, `call` pentru funcții care scriu) cer `--yes`. Fără el, se opresc cu cod `2`. Vezi [SAFETY.md](SAFETY.md).

**Text.** Comenzile cu text (`submit-text`, `reply`, `new-discussion`) primesc textul din `--text`, dintr-un `--file` sau din stdin (pipe).

**Rulare.** Comenzile merg ca `upb-moodle <comandă>` (după instalare cu pipx sau npm) sau ca `npx upb-moodle-mcp <comandă>` (după npm, fără instalare globală). Binarul `upb-moodle-mcp` cu argumente rulează același CLI. Fără argumente pornește serverul MCP, vezi [MCP.md](MCP.md).

## Cont

### `login`
Obține tokenul și îl salvează. Metoda `auto` folosește browserul dacă Playwright e instalat, altfel clipboard-ul.

| Opțiune | Implicit | Rol |
|---|---|---|
| `--method auto\|browser\|manual` | `auto` | cum obții tokenul |
| `--timeout SECUNDE` | `300` | cât aștepți login-ul |
| `--token TOKEN` | — | salvează un token existent, fără browser |
| `--token-stdin` | — | citește tokenul din stdin |
| `--base-url URL` | `https://curs.upb.ro/2026` | adresa Moodle |

```powershell
upb-moodle login
upb-moodle login --method manual
echo $TOKEN | upb-moodle login --token-stdin
```

### `logout`
Șterge tokenul din Credential Manager (sau din rezervă). `--forget-browser` șterge și sesiunea UPB din profilul browserului.

### `auth-status`
Verifică tokenul salvat, cu un apel real. Răspunde cu `logged_in` și numele utilizatorului.

### `whoami`
Afișează contul conectat, site-ul și numărul de funcții Web Service disponibile.

## Cursuri și materiale

### `courses`
Lista cursurilor înscrise. Filtre: `--faculty` (număr `04`, prescurtare `ETTI` sau nume `Electronică`), `--program` (ex. `IETTI`), `--year` (anul de studiu), `--sem` (semestrul), `--series` (seria, ex. `B`), `--ay` (anul universitar, ex. `2026-2027`), `--search` (text în nume). Nu există filtru de tip (CURS/SEMINAR/LABORATOR): pe UPB cursurile nu sunt împărțite așa.

```powershell
upb-moodle courses --faculty ETTI --year 1 --sem 1
```

### `outline <course_id>`
Structura brută a cursului: secțiuni, module, fișiere. Activitățile VPL apar aici, dar nu pot fi citite prin API.

### `download`
Descarcă materialele cursurilor, în paralel. Opțiuni: `--faculty`, `--program`, `--year`, `--sem`, `--series`, `--ay` (filtre), `--course ID` (repetabil; selectează cursuri după id), `--out DIR` (implicit `~/UPB-Moodle`), `--shallow` (doar structura și fișierele, fără teme, forumuri, quizuri, note). Folderele se numesc `<Materie> (<Serie>)`.

```powershell
upb-moodle download --year 1 --sem 1 --out D:\Materiale
upb-moodle download --faculty ETTI --series B --out D:\Materiale
```

## Teme

### `assignments`
Lista temelor. `--course ID` (repetabil) limitează la anumite cursuri.

### `assignment <assign_id>`
Starea trimiterii: `drafts_enabled`, fișiere trimise, text, notă, feedback.

### `submit <assign_id> <file>`
Încarcă un fișier ca răspuns la temă.

| Opțiune | Rol |
|---|---|
| `--submit` | trimitere finală (altfel rămâne ciornă, dacă tema are ciorne) |
| `--allow-direct` | permite salvarea la temele fără ciorne (se trimite direct). Doar la cererea studentului |
| `--yes` | confirmarea |

### `submit-text <assign_id>`
Trimite text ca răspuns online. Aceleași opțiuni ca `submit`, plus `--text` / `--file`.

## Forumuri

### `forums`
Lista forumurilor. `--course ID` (repetabil).

### `forum <forum_id>`
Discuțiile unui forum.

### `discussion <discussion_id>`
Postările unei discuții, cu text și atașamente.

### `reply <post_id>`
Răspuns la o postare. `--subject` (obligatoriu), `--text` / `--file`, `--yes`.

### `new-discussion <forum_id>`
Discuție nouă. `--subject` (obligatoriu), `--text` / `--file`, `--yes`.

## Note

### `grades`
Fără opțiuni: notele tuturor cursurilor. Cu `--course ID`: elementele de notare ale unui curs.

## Quizuri

### `quizzes`
Lista quizurilor. `--course ID` (repetabil).

### `quiz-attempts <quiz_id>`
Încercările studentului la un quiz.

### `quiz-start <quiz_id>`
Pornește o încercare. `--force-new` cere încercare nouă, `--yes` confirmă. Fiecare încercare contează în limita permisă de Moodle.

### `quiz-questions <attempt_id>`
Întrebările încercării, cu câmpurile de răspuns: nume, tip, opțiuni (valoare și etichetă).

### `quiz-answer <attempt_id>`
Salvează răspunsuri sau le trimite definitiv.

| Opțiune | Rol |
|---|---|
| `--answers JSON` | ex. `'{"q123:1_answer": "1"}'` (cheile sunt numele câmpurilor din `quiz-questions`) |
| `--answers-file FILE` | același conținut, dintr-un fișier JSON |
| `--finish` | trimite definitiv (ireversibil). Fără el, doar salvează |
| `--yes` | confirmarea |

### `quiz-review <attempt_id>`
Revizuirea unei încercări terminate: întrebări, răspunsuri, punctaj (date Moodle brute).

## Notificări și termene

### `notifications`
`--limit N` (implicit 20), `--unread` (doar necitite). Răspunsul include și numărul de necitite.

### `read-notification <notification_id>`
Marchează o notificare ca citită. Necesită `--yes`.

### `deadlines`
Termenele următoarelor zile. `--days N` (implicit 30).

## API Moodle

### `functions`
Funcțiile Web Service disponibile pentru token. `--filter REGEX` (ex. `'^mod_forum_'`).

### `call <function>`
Apel la orice funcție Web Service. `--json-params JSON` cu parametrii (dicționare și liste, codificate cum le cere Moodle). Funcțiile care nu sunt de citire cer `--yes`.

```powershell
upb-moodle call mod_forum_get_forums_by_courses --json-params '{"courseids":[5470]}'
```

## Instalare și întreținere

Aceste comenzi configurează pluginul sau serverul MCP în Claude Code, Codex, opencode, opencode2 și Antigravity. Detalii pe platformă: [PLATFORMS.md](PLATFORMS.md).

### Comenzi per harness

Fiecare harness are propriile comenzi, care merg doar la adaptorul lui: `upb-moodle claude install`, `upb-moodle codex doctor` etc. Ce suportă fiecare (scopuri, fișiere, restart) e în [HARNESSES.md](HARNESSES.md).

| Comandă | Opțiuni |
|---|---|
| `claude install\|update` | `--scope global\|project`, `--project-dir DIR`, `--source SURSA`, `--mode auto\|plugin\|mcp` |
| `claude uninstall` | `--scope global\|project\|all` (implicit `all`), `--project-dir DIR`, `--mode` |
| `claude doctor` | `--project-dir DIR` |
| `codex` ... | la fel ca `claude` |
| `opencode` ... | la fel ca `claude`, fără `--source` (doar MCP) |
| `opencode2` ... | la fel ca `opencode`; scrie `mcp.servers` în același fișier |
| `antigravity install\|update` | `--source SURSA`, `--mode`. Doar `global`: `--scope project` e eroare |
| `antigravity uninstall\|doctor` | la fel, fără scop de proiect |

Exemplu: `upb-moodle claude install --scope project --mode mcp` adaugă doar serverul MCP în folderul curent.

### `install [TARGET ...]`
TARGET: `claude`, `codex`, `opencode`, `opencode2`, `antigravity` sau `all` (implicit `all`).

| Opțiune | Implicit | Rol |
|---|---|---|
| `--scope global\|project` | `global` | `global`: pentru tot calculatorul. `project`: doar folderul proiectului |
| `--project-dir DIR` | folderul curent | folderul proiectului, pentru `--scope project` |
| `--source SURSA` | `FiredMosquito831/upb-moodle-mcp` (GitHub) | marketplace-ul (cale locală sau `owner/repo`). Folosește o cale locală doar când lucrezi la pachet |
| `--mode auto\|plugin\|mcp` | `auto` | `auto`: plugin acolo unde se poate (Claude, Codex, agy), altfel MCP; `plugin`: plugin + skill-uri; `mcp`: doar serverul MCP |

`opencode` și `opencode2` au doar modul MCP (fișier de configurare). `plugin` pe ele e refuzat explicit.

Comanda e idempotentă: o rulare repetată nu dublează nimic. Schimbarea de scop curăță celălalt scop.

```powershell
upb-moodle install                                           # toate, global, mod auto
upb-moodle install claude codex --scope project              # doar folderul curent
upb-moodle install claude --mode mcp --scope global          # doar serverul MCP, global
upb-moodle install opencode2 --scope project --mode mcp      # OpenCode 2, în proiect
```

Același lucru direct prin npm/npx:

```bash
npx -y upb-moodle-mcp install claude --scope project --mode mcp
npx -y upb-moodle-mcp install opencode2 --scope global
upb-moodle-install codex --mode mcp        # binar scurt, după npm install -g
```

### `update [TARGET ...]`
Aduce ultima versiune din marketplace. Opțiunile sunt cele de la `install`, inclusiv `--mode`. Pentru modul `mcp`, pachetul se actualizează cu `pipx install --force` (nu există marketplace de actualizat). Claude Code trebuie repornit ca să intre în vigoare.

### `uninstall [TARGET ...]`
Elimină configurarea (plugin **și** server MCP, indiferent de modul în care a fost adăugat). `--scope global|project|all` (implicit `all`), `--project-dir`, `--source`, `--mode`. Nu șterge pachetul Python: pașii complet de dezinstalare sunt în [INSTALL.md](INSTALL.md#dezinstalare).

```bash
npx -y upb-moodle-mcp uninstall claude --scope project
npx -y upb-moodle-mcp uninstall all --mode mcp
upb-moodle-uninstall opencode2           # binar scurt
```

### `doctor`
Verifică starea fără să modifice nimic: fiecare platformă, instalările de proiect, sursa tokenului, `.env`, procesele MCP pornite, versiunea pachetului. Cod `3` dacă e o problemă.

Ultima linie, `functii Moodle`, face un singur apel de citire (`core_webservice_get_site_info`) și arată versiunea Moodle a site-ului și funcțiile folosite de pachet care lipsesc de pe site: `obligatorii lipsa` (status `warning`, o unealtă nu va merge) și `optionale lipsa` (codul merge și fără ele; de exemplu `mod_page_get_pages_by_courses` pe un site fără mod_page). Fără token e `skipped`; dacă site-ul nu răspunde sau tokenul nu merge, e `warning`. Nu schimbă codul de ieșire.

### `sync-plugin`
Pentru dezvoltare: copiază `src/upb_moodle/data/SKILL.md` în `plugins/upb-moodle/skills/`. Rulează-l după ce modifici skill-ul.

## Variabile de mediu

Vezi [CONFIGURATION.md](CONFIGURATION.md).
