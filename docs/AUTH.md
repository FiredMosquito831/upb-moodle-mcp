# Autentificare

Pachetul are nevoie de un **token Moodle** (un șir de 32 de caractere). Tokenul e legat de contul tău, nu de folder sau de calculator. Cine îl are poate face lucruri în contul tău, deci se tratează ca o parolă.

Login-ul pe curs.upb.ro/2026 se face prin **UPB Login** (Keycloak, `login.upb.ro`), cu utilizator, parolă și cod unic. Pachetul nu cere și nu salvează niciodată parola.

## Cum obții tokenul

### Metoda browser (implicită)

```powershell
upb-moodle login
```

Pașii:

1. Se deschide Edge (sau Chrome, sau Chromium pe Linux) cu un profil dedicat, în `~/.upb-moodle/browser-profile`.
2. Pachetul deschide `launch.php` (fluxul SSO al aplicației Moodle Mobile). Dacă nu ești logat, pagina de login apare și pachetul apasă singur butonul **„Log in with UPB Login”**.
3. În fereastra Keycloak introduci utilizatorul, parola și codul unic. Pachetul nu atinge aceste câmpuri.
4. Moodle redirecționează către `moodlemobile://token=...`, iar pachetul prinde URL-ul și extrage tokenul.
5. Tokenul e verificat cu un apel real și salvat.

Rulările următoare sunt automate, cât timp sesiunea UPB din profilul browserului e valabilă. Nu mai e nevoie de login.

Dacă Playwright nu e instalat, `auto` trece pe metoda `manual` (vezi mai jos; are nevoie de un token obținut de tine).

Dacă nu ai Edge sau Chrome (și mereu pe Linux și macOS), login-ul cere Chromium. Când lipsește, `upb-moodle login` afișează comanda de instalare cu Python-ul mediului în care rulează pachetul (de exemplu `"C:\...\python.exe" -m playwright install chromium`). Rulează exact acea comandă.

### Metoda manual

```powershell
upb-moodle login --method manual
```

Deschide pagina de login, apoi așteaptă în clipboard un token de 32 de caractere. Pe curs.upb.ro/2026 pagina **Chei de securitate arată doar cheia RSS**, nu și tokenul mobil (Moodle 5.3), deci metoda e utilă doar dacă ai tokenul din alt loc: de exemplu dintr-o aplicație Moodle configurată deja pe acest site, sau de la administratorul platformei.

### Token direct

```powershell
upb-moodle login --token TOKEN
echo TOKEN | upb-moodle login --token-stdin
```

Util pentru scripturi sau dacă ai deja tokenul. Tokenul apare în istoricul shell-ului în cazul `--token`. Preferă `--token-stdin` sau metoda browser.

## Unde se salvează

| Ce | Windows | Linux |
|---|---|---|
| Tokenul | Windows Credential Manager (serviciul `upb-moodle`) | Secret Service (dacă e disponibil), altfel `~/.upb-moodle/config.json` cu `chmod 600` |
| URL-ul Moodle și eticheta sursei | `%USERPROFILE%\.upb-moodle\config.json` | `~/.upb-moodle/config.json` |
| Sesiunea UPB (profilul browserului) | `%USERPROFILE%\.upb-moodle\browser-profile` (ACL doar pentru tine) | `~/.upb-moodle/browser-profile` (`chmod 700`) |

Tokenul nu se afișează niciodată. `auth-status` și `doctor` spun doar de unde a fost citit (`keyring`, `env`, `dotenv`, `file`).

**Migrare:** dacă aveai tokenul în clar în `config.json` (versiuni vechi), la prima citire e mutat automat în Credential Manager, iar fișierul rămâne fără token.

## Parola UPB

Pachetul **nu salvează parola UPB**, nici în Credential Manager, nici în `.env`, nici în fișiere. Te loghezi tu în browser. Sesiunea rămâne în profilul browserului, iar dacă expiră, fereastra se redeschide și te loghezi din nou (inclusiv codul unic).

Dacă ai scris parola într-un loc nesigur (chat, fișier, screenshot), schimb-o. Vezi [SECURITATE-PE-INTELES.md](SECURITATE-PE-INTELES.md).

## Verificare

```powershell
upb-moodle auth-status
```

Răspuns valid: `{"logged_in": true, "user": "...", "base_url": "https://curs.upb.ro/2026"}`.

## Deconectare și revocare

```powershell
upb-moodle logout                      # șterge tokenul din Credential Manager și config
upb-moodle logout --forget-browser     # și sesiunea UPB din profilul browserului
```

Tokenul mobil creat prin `launch.php` **nu apare** în pagina Chei de securitate pe Moodle 5.3, deci nu poate fi revocat de acolo. Dacă bănuiești că a fost expus:

1. Rulează `upb-moodle logout --forget-browser` (șterge copia locală și sesiunea din profil).
2. Schimbă parola UPB din `login.upb.ro` (închide sesiunile deschise).
3. Cere administratorilor platformei să șteargă tokenul mobil al contului tău (`external_tokens`, serviciul `moodle_mobile_app`).

Schimbarea parolei UPB nu invalidează singură tokenul Moodle.

## Ordinea de citire a tokenului

1. `UPB_MOODLE_TOKEN` din mediu.
2. `UPB_MOODLE_TOKEN` din fișierul `.env` (vezi [CONFIGURATION.md](CONFIGURATION.md)).
3. Credential Manager (sau Secret Service pe Linux).
4. Rezerva din `config.json` (doar dacă keyring nu e disponibil).

## Probleme

Vezi [TROUBLESHOOTING.md](TROUBLESHOOTING.md): login expirat, browser lipsă, clipboard gol, token invalid.
