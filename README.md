# 🖥️ hAI.CalBoard

[![Buy me a coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-ffdd00?style=for-the-badge&logo=buy-me-a-coffee&logoColor=black)](https://www.buymeacoffee.com/highfish)

<div align="center">

![hAI.CalBoard Logo](https://user-gen-media-assets.s3.amazonaws.com/gpt4o_images/efe4dd3d-88a7-4f27-ace9-72f4ef2db416.png)

**Self-hosted Smart Home Dashboard** – Google Kalender · Wetter · Uhrzeit · Hintergrundwechsel · Themes · FHEM

---

[![MIT License](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)](LICENSE)
[![Docker](https://img.shields.io/badge/Docker-Container-2496ED?style=for-the-badge&logo=docker&logoColor=white)](docker-compose.yml)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)](Dockerfile)
[![Flask](https://img.shields.io/badge/Flask-Backend-000000?style=for-the-badge&logo=flask&logoColor=white)](app/server.py)
[![Port](https://img.shields.io/badge/Port-4455-FF6B6B?style=for-the-badge&logo=googlechrome&logoColor=white)](docker-compose.yml)
[![Google Calendar](https://img.shields.io/badge/Google%20Calendar-API-4285F4?style=for-the-badge&logo=googlecalendar&logoColor=white)](https://developers.google.com/calendar)
[![OpenWeatherMap](https://img.shields.io/badge/OpenWeatherMap-API-EB6E4B?style=for-the-badge&logo=openweathermap&logoColor=white)](https://openweathermap.org)
[![Self-Hosted](https://img.shields.io/badge/Self--Hosted-%E2%9C%94-brightgreen?style=for-the-badge)](https://github.com/jbkunama1/hAI.CalBoard)
[![Admin Panel](https://img.shields.io/badge/Admin-Panel-9c27b0?style=for-the-badge&logo=googlechrome&logoColor=white)](app/static/admin.html)

🇩🇪 Deutsch | [🇬🇧 English](README_EN.md)

</div>

---

## ⚡ Schnellstart (3 Schritte)

> Die `.env` braucht beim ersten Start **nur 2 Einträge**. Ohne `ADMIN_PASSWORD` und `SECRET_KEY` startet der Server nicht.
> Google, Wetter, Kalender und Themes richtest du danach im **Admin-Panel** ein.

### Schritt 1 – Minimale `.env` anlegen

```bash
cp .env.example .env
```

Dann `.env` öffnen und **nur diese zwei Zeilen** mit echten Werten füllen:

```env
ADMIN_PASSWORD=dein_sicheres_passwort
SECRET_KEY=irgendein_langer_zufaelliger_string_mindestens_32_zeichen
```

> Alle anderen Variablen (`GOOGLE_*`, `OPENWEATHER_API_KEY`, `CITY` etc.) können leer bleiben oder ganz weggelassen werden.

### Schritt 2 – Container starten

```bash
# Das externe Netzwerk muss vorher existieren (einmalig):
docker network create highfishNetwork

git clone https://github.com/jbkunama1/hAI.CalBoard.git
cd hAI.CalBoard
docker compose up -d
```

> Das fertige Image wird automatisch aus der **GitHub Container Registry** gezogen
> (`ghcr.io/jbkunama1/hai.calboard:latest`) – kein Build vor Ort nötig.
> Für einen lokalen Build: `build: .` in `docker-compose.yml` einkommentieren,
> dann `docker compose up -d --build` nutzen.

### Schritt 3 – Browser öffnen

```
http://deine-ip:4455
```

Admin-Panel: `http://deine-ip:4455/admin`

---

## ✨ Features

| Feature | Details |
|---|---|
| 🗓️ **Google Kalender** | Mehrere Kalender via OAuth2 Refresh Token, alle 5 Min aktualisiert, Termine pro Tag gruppiert |
| 🌤️ **Wetter** | OpenWeatherMap, aktuelles Wetter + 5-Tage-Vorhersage (Min/Max, Icon), alle 10 Min |
| 🕐 **Uhrzeit & Datum** | Sekundengenau, 24h/12h, wählbare Zeitzone und Datumsformate |
| 🖼️ **Hintergrund** | Picsum (ohne Key), Bing Bild des Tages, Unsplash (API-Key) oder eigene Bilder, Intervall einstellbar |
| 🎨 **3 Themes** | Classic, Weather, Compact |
| 🧩 **5 Layout-Presets** | Uhr oben, Uhr unten, Uhr zentriert, Wetter links, Kalender groß (für das Classic-Theme) |
| 📜 **On This Day** | Wikipedia-Ereignisse zum heutigen Datum, Sprache einstellbar, drei Einträge, rotierend |
| 🏠 **FHEM** | Sensor-Readings (Temperatur, Luftfeuchte, Tür, Wetter, Druck) aus der FHEM-JSON-API |
| 🐳 **Docker-Ready** | Fertiges GHCR-Image (amd64 + arm64), Port `4455`, Healthcheck auf `/health` |
| 🔒 **Sicher** | Pflicht-Secrets, Login-Rate-Limit, Secrets im Admin maskiert, OAuth-State-Prüfung |
| 🛠️ **Admin-Panel** | Passwortgeschütztes Web-UI unter `/admin` |

---

## 🛠️ Admin-Panel

Erreichbar unter **`http://deine-ip:4455/admin`**.

| Bereich | Funktion |
|---|---|
| 📅 **Google Kalender** | Client ID/Secret eintragen, OAuth-Flow starten, Kalender-IDs, Kalender laden |
| 🌤️ **Wetter** | OpenWeatherMap API Key und Stadt |
| ⚙️ **Anzeige** | Wetter, Kalender, Sekunden, OnThisDay (Sprache), FHEM (URL/User/Passwort), max. Events |
| 🖼️ **Hintergrund** | Modus (Picsum, Bing, Unsplash, Eigene Bilder), Wechselintervall, Helligkeit, Bild-Upload |
| 🎨 **Theme** | Classic, Weather oder Compact mit Vorschau |
| ✏️ **Schrift & Farbe** | Schriftart, Größen, Akzentfarbe, Zeit-/Datumsformat, Zeitzone |
| 🎛️ **Theme-Anpassung** | Farben, Abstände, Layout-Preset |

> Secrets (Client Secret, Refresh Token, API-Keys, FHEM-Passwort) werden im Admin nur maskiert (`********`) angezeigt. Beim Speichern bleibt ein maskierter oder leerer Wert unverändert.
> Alle Einstellungen liegen persistent in `/data/settings.json`, hochgeladene Bilder in `/data/uploads`.

### Verfügbare Themes

| Theme | Beschreibung |
|---|---|
| **Classic** | Uhr links, Wetter rechts, Eventliste unten (kombinierbar mit den Layout-Presets) |
| **Weather** | Wetter links, Uhr rechts, Termine darunter |
| **Compact** | Einspaltig, kleine Uhr, für kleine Displays |

---

## 🔑 Google OAuth einrichten

```text
1. https://console.cloud.google.com → Neues Projekt anlegen
2. APIs & Dienste → „Google Calendar API“ aktivieren
3. OAuth-Client-ID erstellen (Typ: Webanwendung)
4. Redirect URI setzen:
   http://deine-ip:4455/api/auth/google/callback
5. Client ID + Secret im Admin-Panel eintragen und speichern
6. „Google verbinden (OAuth)“ klicken
7. Zugriff erlauben → Refresh Token wird automatisch gespeichert
```

> Die Redirect URI muss exakt mit deiner IP oder Domain (inklusive `http`/`https` und Port) übereinstimmen.

---

## 🌤️ Wetter einrichten

```text
1. Kostenlosen Account auf https://openweathermap.org anlegen
2. API Key erzeugen
3. Im Admin-Panel unter „Wetter“ eintragen
4. Stadt festlegen → Speichern
```

---

## 🏠 FHEM & On This Day

- **FHEM:** Im Admin unter „Anzeige“ die URL der FHEM-JSON-API eintragen, z. B. `http://192.168.1.10:8083/fhem`, dazu User und Passwort. Angezeigt werden Readings, deren Name `temperature`, `humidity`, `door`, `weather` oder `pressure` enthält. Die Abfrage wird 30 Sekunden gecacht. Die Zugangsdaten sind nicht öffentlich abrufbar.
- **On This Day:** Quelle ist die Wikipedia-REST-API in der gewählten Sprache (`de`, `en`, …). Es werden drei Ereignisse angezeigt, die alle 8 Stunden wechseln.

---

## ⚙️ Umgebungsvariablen

> Vorlage: [`.env.example`](.env.example)

| Variable | Pflicht | Beschreibung |
|---|:---:|---|
| `ADMIN_PASSWORD` | ✅ | Zugang zum Admin-Panel (ohne Wert startet der Server nicht) |
| `SECRET_KEY` | ✅ | Flask Session-Key (mind. 32 Zeichen, ohne Wert startet der Server nicht) |
| `COOKIE_SECURE` | ⭕ | `1` = Session-Cookie nur über HTTPS (Standard `0`) |
| `GOOGLE_CLIENT_ID` | ⭕ | Optional, kann im Admin gesetzt werden |
| `GOOGLE_CLIENT_SECRET` | ⭕ | Optional, kann im Admin gesetzt werden |
| `GOOGLE_REFRESH_TOKEN` | ⭕ | Wird per OAuth automatisch gespeichert |
| `CALENDAR_IDS` | ⭕ | Startwert für die Kalender-IDs, im Admin überschreibbar |
| `OPENWEATHER_API_KEY` | ⭕ | Optional, kann im Admin gesetzt werden |
| `CITY` | ⭕ | Standardstadt fürs Wetter |
| `ONTHISDAY_LANGUAGE` | ⭕ | Wikipedia-Sprache für OnThisDay (Standard `de`) |
| `FHEM_URL` | ⭕ | FHEM JSON-API-URL, z. B. `http://fhem:8083/fhem` |
| `FHEM_USER` | ⭕ | FHEM Login-Benutzer (Standard `fhem`) |
| `FHEM_PASSWORD` | ⭕ | FHEM Login-Passwort |
| `SETTINGS_FILE` | ⭕ | Pfad der Einstellungsdatei (Standard `/data/settings.json`) |
| `UPLOAD_DIR` | ⭕ | Ordner für Hintergrundbilder (Standard: `uploads/` neben der Einstellungsdatei) |

> Die Umgebungsvariablen sind nur Startwerte. Sobald du im Admin speicherst, gelten die Werte aus `/data/settings.json`.

---

## 🔒 Sicherheit

- `ADMIN_PASSWORD` und `SECRET_KEY` sind Pflicht, es gibt keine Fallback-Werte.
- Login: zeitkonstanter Passwortvergleich, nach 5 Fehlversuchen innerhalb von 5 Minuten wird die IP gesperrt (HTTP 429).
- Secrets werden im Admin maskiert, FHEM-Zugangsdaten sind über `/api/settings` nicht abrufbar.
- Der OAuth-Flow prüft den `state`-Parameter und ist nur für eingeloggte Admins erreichbar.
- Der Container läuft als Nicht-Root-User.
- Das Dashboard (`/`) und seine Daten-Endpunkte (`/api/weather`, `/api/calendar`, `/api/onthisday`, `/api/fhem`) sind ohne Login lesbar. Betreibe die Instanz nur im LAN oder hinter einem Reverse Proxy mit Zugriffsschutz und HTTPS (dann `COOKIE_SECURE=1`).

---

## 🚀 Weitere Installationswege

### 📦 Portainer (empfohlen)

Das Container-Image wird bei jedem Push auf `main` automatisch von einem
[GitHub-Actions-Workflow](.github/workflows/docker-publish.yml) gebaut und nach
**`ghcr.io/jbkunama1/hai.calboard:latest`** gepusht. In Portainer brauchst du
deshalb nur das fertige Image – kein Git-Repo und kein Build.

1. **Portainer** → **Stacks** → **Add stack**
2. Name vergeben (z. B. `hAI-CalBoard`)
3. **Web editor** wählen und folgendes einfügen:

```yaml
services:
  calboard:
    image: ghcr.io/jbkunama1/hai.calboard:latest
    container_name: hAI-CalBoard
    ports:
      - "4455:8080"
    environment:
      ADMIN_PASSWORD: "dein_sicheres_passwort"
      SECRET_KEY: "ein_langer_zufaelliger_string_min_32"
      # COOKIE_SECURE: "1"   # nur hinter HTTPS
      # OPTIONAL:
      # GOOGLE_CLIENT_ID: ""
      # GOOGLE_CLIENT_SECRET: ""
      # GOOGLE_REFRESH_TOKEN: ""
      # CALENDAR_IDS: "primary"
      # OPENWEATHER_API_KEY: ""
      # CITY: "Pfinztal"
      # ONTHISDAY_LANGUAGE: "de"
      # FHEM_URL: "http://fhem:8083/fhem"
      # FHEM_USER: "fhem"
      # FHEM_PASSWORD: ""
    volumes:
      - calboard_data:/data
    networks:
      - highfishNetwork
    restart: unless-stopped

volumes:
  calboard_data:

networks:
  highfishNetwork:
    external: true
```

**⚠️ Netzwerk erstellen, bevor du den Stack startest!**

Da `highfishNetwork` als externes Netzwerk konfiguriert ist, muss es
bereits existieren:

```bash
docker network create highfishNetwork
```

4. Mindestens `ADMIN_PASSWORD` und `SECRET_KEY` setzen
5. **Deploy the stack**

> Hinweis: Wenn du das Image selbst bauen willst (z. B. mit Änderungen aus einem
> Fork), setze stattdessen `build: .` im Stack und deploye per Git-Template
> `https://github.com/jbkunama1/hAI.CalBoard`.

### 🔧 Bare Metal

```bash
git clone https://github.com/jbkunama1/hAI.CalBoard.git
cd hAI.CalBoard
pip install -r requirements.txt
cp .env.example .env
export $(cat .env | xargs)
export SETTINGS_FILE="$PWD/data/settings.json"
cd app && gunicorn --bind 0.0.0.0:4455 server:app
```

> Ohne `SETTINGS_FILE` versucht der Server, nach `/data/settings.json` zu schreiben.

---

## 🗂️ Projektstruktur

```text
hAI.CalBoard/
├── docker-compose.yml
├── Dockerfile
├── index.html            # GitHub-Pages-Promotion-Seite
├── demo.html             # Self-contained Live-Demo
├── .env.example
├── README.md
├── README_EN.md
├── CHANGELOG.md
├── requirements.txt
├── assets/               # Grafiken
├── docs/                 # Zusätzliche Dokumentation
├── game.gif              # Space-Shooter-GIF (vom Workflow aktualisiert)
├── .github/workflows/    # CI: Docker-Build (GHCR), GitHub Pages, TruffleHog
├── scripts/
│   ├── kiosk.sh
│   └── autostart.desktop
└── app/
    ├── server.py
    └── static/
        ├── index.html    # Dashboard
        └── admin.html    # Admin-Panel
```

---

## 🔄 Update-Intervalle

```text
🕐 Uhrzeit        → jede Sekunde
🌤️ Wetter         → alle 10 Minuten (Vorhersage mit)
🗓️ Kalender       → alle 5 Minuten
📜 On This Day    → stündlich neu geladen, Einträge wechseln alle 8 Stunden
🏠 FHEM           → jede Minute (Server cached 30 Sekunden)
🖼️ Hintergrund    → konfigurierbar (Standard: 30 Min)
```

---

## 🛠️ Troubleshooting

| Problem | Lösung |
|---|---|
| Container startet nicht oder beendet sich sofort | `docker logs hAI-CalBoard` prüfen, meist fehlen `ADMIN_PASSWORD` oder `SECRET_KEY` |
| `docker compose` bricht mit „ADMIN_PASSWORD fehlt“ ab | `.env` anlegen und beide Pflichtwerte setzen |
| Netzwerk `highfishNetwork` nicht gefunden | `docker network create highfishNetwork` |
| Admin-Login schlägt fehl | `ADMIN_PASSWORD` prüfen; nach 5 Fehlversuchen 5 Minuten warten (HTTP 429) |
| Login klappt nicht über `http://` | `COOKIE_SECURE=1` nur hinter HTTPS setzen, sonst auf `0` lassen |
| Kalender leer | Admin → Google Kalender → Verbindung prüfen, Kalender-IDs kontrollieren |
| Wetter lädt nicht | Admin → Wetter → API Key + Stadt prüfen |
| FHEM-Kachel fehlt | FHEM-URL im Admin prüfen, die Kachel bleibt ohne passende Readings verborgen |
| OnThisDay leer | Sprache im Admin prüfen (`de`, `en`), Server braucht Zugriff auf wikipedia.org |
| Port 4455 belegt | Port in `docker-compose.yml` anpassen |
| OAuth schlägt fehl | Redirect URI exakt prüfen: `/api/auth/google/callback` |
| Hintergrundbilder weg nach Update | Bis Version 1.1 lagen Uploads im Container und gehen beim Update verloren, ab 1.2 liegen sie im Volume unter `/data/uploads` |
| Einstellungen gehen verloren | Docker Volume `calboard_data` prüfen |

---

## 🤖 CI/CD – Automatischer Image-Build

Bei jedem Push auf `main` baut ein
[GitHub-Actions-Workflow](.github/workflows/docker-publish.yml) das Container-Image
und pusht es automatisch auf **`ghcr.io/jbkunama1/hai.calboard`**.

- **Tags:** `latest` (Branch `main`), `vX.Y.Z` (SemVer-Tags), `sha-<commit>` je Commit
- **Architekturen:** `linux/amd64` und `linux/arm64`
- **Cache:** Buildx GHA-Cache, `pull_request` baut nur (kein Push)
- **Secret-Scan:** Ein TruffleHog-Workflow prüft das Repo auf versehentlich eingecheckte Secrets.

### 🌐 GitHub Pages

Die Promotion-Seite ([`index.html`](index.html) samt [`demo.html`](demo.html))
wird automatisch gebaut und nach GitHub Pages deployt. Aktiviere in den
Repo-Einstellungen einmalig:

1. **Settings → Pages → Source:** „GitHub Actions"
2. Der Workflow [`.github/workflows/gh-pages.yml`](.github/workflows/gh-pages.yml) deployt bei jedem relevanten Push automatisch.

---

## 📺 DietPi / Kiosk-Betrieb

```bash
bash scripts/kiosk.sh
```

Oder:

```bash
mkdir -p ~/.config/autostart
cp scripts/autostart.desktop ~/.config/autostart/
```

---

## 📝 Lizenz

MIT License – © 2026 Daniel Lienhard

<div align="center">
Made with ❤️ in Pfinztal · Powered by Flask, Docker & Google Calendar API
</div>
