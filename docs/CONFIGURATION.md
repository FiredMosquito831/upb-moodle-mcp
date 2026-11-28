# Configurare

Setările vin din patru locuri. Prima valoare găsită câștigă.

| Prioritate | Sursă | Exemplu |
|---|---|---|
| 1 | variabile de mediu | `UPB_MOODLE_TOKEN=...` în sesiunea curentă |
| 2 | fișierul `.env` | `UPB_MOODLE_TOKEN=...` în `.env` |
| 3 | Credential Manager / Secret Service | tokenul salvat de `upb-moodle login` |
| 4 | `~/.upb-moodle/config.json` | URL-ul și, doar ca rezervă, tokenul |

## Variabile de mediu

| Variabilă | Implicit | Rol |
|---|---|---|
| `UPB_MOODLE_TOKEN` | — | tokenul Moodle |
| `UPB_MOODLE_URL` | `https://curs.upb.ro/2026` | adresa Moodle (ex. pentru serverul fals din teste) |
| `UPB_MOODLE_DOWNLOADS` | `~/UPB-Moodle` | folderul implicit pentru `download` |
| `UPB_MOODLE_ENV_FILE` | — | calea altui fișier `.env` (ex. `.env.test`) |
| `UPB_MOODLE_AUTO_CONFIRM` | — | `1` dezactivează confirmarea pentru scrieri. Nu se recomandă |

Variabilele din `.env` se citesc doar dacă nu există deja în mediu.

## Fișierul `.env`

Caută în această ordine:

1. calea din `UPB_MOODLE_ENV_FILE`, dacă e setată;
2. `.env` în folderul curent;
3. `.env` în folderele-părinte, până la rădăcină.

Formatul: `CHEIE=valoare` pe câte un rând. Liniile care încep cu `#` sunt comentarii. Valorile pot fi între ghilimele simple sau duble. Liniile fără `=` sau fără cheie sunt ignorate.

```text
# .env (local, nu-l comite)
UPB_MOODLE_TOKEN=pune-tokenul-aici
UPB_MOODLE_DOWNLOADS=D:\Materiale
```

`.env.example` e fișierul de model, fără valori reale. `.env.test` e pentru serverul fals din teste (vezi [TESTING.md](TESTING.md)).

## `~/.upb-moodle/config.json`

Conține de obicei:

```json
{
  "base_url": "https://curs.upb.ro/2026",
  "token_store": "keyring",
  "username": "..."
}
```

- `token_store`: `keyring` (tokenul e în Credential Manager sau Secret Service) sau `file` (tokenul e în același fișier, cu permisiuni restrânse).
- Nu conține parola UPB.
- Pe Windows și Linux, fișierul are acces doar pentru tine.

## Folderul de descărcare

`upb-moodle download` pune materialele în `UPB_MOODLE_DOWNLOADS`, sau în `~/UPB-Moodle` dacă variabila lipsește. `--out DIR` are prioritate față de ambele.

Structura: `<Materie> (<Serie>)/<secțiune>/...`, cu `index.md`, `teme.md`, `forumuri/`, `quizuri.md`, `note.md`, `linkuri.txt` și `_raw/*.json`. Pe UPB secțiunile sunt de obicei săptămâni (`29.09 - 04.10`).

## Folderul proiectului (instalare pe scop de proiect)

Nu e o variabilă de mediu. Se dă la comandă: `--project-dir DIR`. Dacă lipsește, e folderul curent. Vezi [PLATFORMS.md](PLATFORMS.md).

## Adresa Moodle

Implicit: `https://curs.upb.ro/2026`. Se schimbă cu `UPB_MOODLE_URL` sau cu `--base-url` la `login`. Pachetul e scris pentru POLITEHNICA București, care rulează Moodle 4.5 (din octombrie 2026); funcționează pe Moodle 4.5 și pe 4.1. Alte instanțe Moodle ar putea funcționa, dar nu sunt testate.

## Verificare

```powershell
upb-moodle doctor
```

Arată sursa tokenului (`env`, `dotenv`, `keyring`, `file`) și dacă există un `.env`. Nu arată tokenul.
