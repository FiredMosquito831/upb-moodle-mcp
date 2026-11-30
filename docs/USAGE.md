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

Aceste comenzi configurează pluginul/skill-urile și serverul MCP în Claude Code, Codex, opencode, opencode2 și Antigravity. Detalii pe platformă: [PLATFORMS.md](PLATFORMS.md).

### Skill-uri incluse

| Skill | Rol |
|---|---|
| `upb-moodle` | configurare, siguranță, regulile MCP (implicit) |
| `materials-sync` | sincronizare add-only, scratch, dimensiune + SHA-256, structură de foldere |
| `study-pack` | sinteză, cheatsheet, glosar, quiz, flashcards, manifest de acoperire |
| `homework-submit` | rezolvare completă, verificare, humanizer, aprobare înainte de trimitere |
| `study-method` | spec-first, un scriitor per fișier, verificare independentă, handoff |
| `student-profile` | preferințe locale, fără secrete; global + override de proiect |
| `humanizer` | skill MIT vendored din `blader/humanizer` v4.0.0, pentru stil după verificare |

Preseturi: `full` (toate, implicit), `core`, `study` (fără humanizer), `skills-only` (fără MCP), `humanizer-only`. Pentru combinații arbitrare folosește `--skills` și `--no-mcp`; se creează un bundle local în `~/.upb-moodle/state/bundles/`.

### Comenzi per harness

| Comandă | Opțiuni |
|---|---|
| `claude install\|update` | `--scope global\|local\|project`, `--project-dir DIR`, `--source SURSA`, `--mode`, `--preset`, `--skills`, `--no-mcp` |
| `claude uninstall` | `--scope global\|local\|project\|all` (implicit `all`), `--project-dir DIR` |
| `claude doctor` | `--project-dir DIR` |
| `codex` ... | la fel ca `claude` |
| `opencode` ... | la fel, fără `--source`; scrie `mcp.<nume>` și skill-uri în `.opencode/skills/` |
| `opencode2` ... | la fel; scrie `mcp.servers.<nume>` în același fișier |
| `antigravity install\|update` | `--source`, `--mode`, `--preset`, `--skills`, `--no-mcp`. Doar `global` |
| `antigravity uninstall\|doctor` | la fel, fără scop de proiect |

`project` e alias pentru `local`: configurează doar folderul proiectului. Implicit e `global`.

### `install [TARGET ...]`

TARGET: `claude`, `codex`, `opencode`, `opencode2`, `antigravity` sau `all` (implicit `all`).

| Opțiune | Implicit | Rol |
|---|---|---|
| `--scope global\|local\|project` | `global` | `global`: tot calculatorul; `local`/`project`: doar folderul proiectului |
| `--project-dir DIR` | folderul curent | folderul proiectului pentru `local`/`project` |
| `--source SURSA` | GitHub | marketplace-ul (cale locală sau `owner/repo`) |
| `--preset PRESET` | `full` | `full`, `core`, `study`, `skills-only`, `humanizer-only` (aliasuri: `all`, `skills`, `humanizer`, `none`) |
| `--skills LIST` | — | skill-uri specifice, separate prin virgulă, repetabil |
| `--no-mcp` | — | doar skill-urile, fără serverul MCP |
| `--items LIST` | — | **selectare unu câte unu**: `mcp`, nume de skill, ...; înlocuiește presetul |
| `--mode auto\|plugin\|mcp` | `auto` | `auto`: plugin unde există, MCP pe opencode; `mcp`: doar serverul |

Comanda e idempotentă; schimbarea de scop curăță celălalt scop pentru același harness.

```powershell
upb-moodle install                                        # toate, global, preset full
upb-moodle install claude --scope local --items mcp,materials-sync,humanizer  # unu câte unu
upb-moodle install codex --skills materials-sync,study-pack --no-mcp
upb-moodle install opencode2 --scope local --preset study
```

Prin npm/npx:

```bash
npx -y upb-moodle-mcp install claude --scope local
npx -y upb-moodle-mcp install codex --preset skills-only
upb-moodle-install claude --scope project          # binar scurt după npm install -g
```

### `update [TARGET ...]`

Actualizează pluginul din marketplace; aceleași opțiuni ca `install`. În mod `mcp`, pachetul se actualizează cu `pipx install --force`. Repornește clientul după update.

### `uninstall [TARGET ...]`

Elimină configurarea: pluginul **și** serverul MCP adăugat direct, skill-urile și bundle-urile locale. `--scope global|local|project|all` (implicit `all`). Nu șterge pachetul Python; vezi [INSTALL.md](INSTALL.md#dezinstalare).

```bash
npx -y upb-moodle-mcp uninstall claude --scope local
upb-moodle-uninstall all
```

### `profile show|set|clear`

Profilul studentului e `~/.upb-moodle/profile.json`, cu override opțional în `<proiect>/.upb-moodle/profile.json`. Nu stochează tokenuri, parole sau emailuri.

```powershell
upb-moodle profile show
upb-moodle profile show --scope local --project-dir D:\Projects2\upbMoodleMcp
upb-moodle profile set --scope global --set preferences.language=ro --set academic.series=B
upb-moodle profile clear --scope local --project-dir D:\Projects2\upbMoodleMcp
```

Valorile sunt JSON când e posibil (`true`, `15`, `["sinteza","quiz"]`), altfel text. Scrierea e atomică, cu `.bak`.

### `doctor`

Verifică fiecare harness, scope-urile, sursa tokenului, `.env`, procesele MCP și versiunea pachetului. Cod `3` dacă e o problemă. Linia `functii Moodle` arată funcțiile Moodle lipsă; `optionale lipsa` nu blochează.

### `sync-plugin`

Dezvoltare: rescrie toate variantele de plugin din fișierele canonice `src/upb_moodle/data/`. Rulează după ce modifici un skill sau o comandă.

## Variabile de mediu

Vezi [CONFIGURATION.md](CONFIGURATION.md).
