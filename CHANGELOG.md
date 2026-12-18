# Changelog

Alle nennenswerten Änderungen an hAI.CalBoard werden in dieser Datei dokumentiert.
Format basiert auf [Keep a Changelog](https://keepachangelog.com/de/1.0.0/).

---

## [1.2.0] – 2026-12-18

### Added
- 🌅 5-Tage-Wettervorhersage (`/api/weather/forecast`) mit Min/Max, Icon und Beschreibung
- 🗂️ Kalendertermine pro Tag gruppiert mit Tagesüberschrift (DAKboard-Stil)
- 📜 „On This Day“: Wikipedia-Ereignisse (`/api/onthisday`), Sprache einstellbar, drei rotierende Einträge
- 🏠 FHEM-Integration (`/api/fhem`): Sensor-Readings aus der FHEM-JSON-API, 30 Sekunden Server-Cache
- ⚙️ Admin: Schalter für Wetter, Kalender, Sekunden, OnThisDay und FHEM, Felder für FHEM-URL/User/Passwort und OnThisDay-Sprache
- 🖼️ Hintergrundmodi Picsum, Bing Bild des Tages, Unsplash (API-Key) und eigene Bilder, Unsplash-Key-Feld im Admin
- 🩺 `/health`-Endpunkt, Healthcheck im Compose nutzt ihn
- 🍪 `COOKIE_SECURE` (Session-Cookie nur über HTTPS), `SETTINGS_FILE` und `UPLOAD_DIR`
- 🐳 Multi-Arch-Build (amd64 und arm64), TruffleHog-Workflow, ai-memory-Agentenregeln

### Changed
- 🛠️ Dashboard auf DAKboard-Stil umgebaut, ungenutzte Altdateien (`app.js`, `index_en.html`, `style.css`) entfernt
- 🎨 Dashboard bietet drei Themes (Classic, Weather, Compact) plus fünf Layout-Presets; Month, Focus und Split sind in dieser Version nicht enthalten, die Doku ist angepasst
- 🔁 Login-Session wird im Admin nach einem Reload weiterverwendet
- 📦 `requirements.txt` bereinigt (ungenutzte Pakete entfernt, Obergrenzen gesetzt)
- 🐳 Container läuft als Nicht-Root-User mit 1 Worker und 4 Threads; `docker-compose.yml` ohne `version`, mit erzwungenen Pflicht-Secrets
- 📘 README (DE/EN) an den tatsächlichen Funktionsstand angepasst

### Fixed
- 💥 `index.html`: Syntaxfehler und fehlende Funktionen `loadOnThisDay()`/`loadFhem()` – das Dashboard blieb leer
- 💾 Admin „Anzeige“ konnte nicht gespeichert werden (Zugriff auf nicht vorhandene Elemente); FHEM-/OnThisDay-Felder wurden nicht geladen und beim Speichern überschrieben
- 📜 OnThisDay las falsche Wikipedia-Felder (leere Liste, Fehler wurde den ganzen Tag gecacht) und ignorierte die Spracheinstellung
- 🖼️ Hochgeladene Hintergrundbilder lagen im Container und gingen beim Update verloren, sie liegen jetzt unter `/data/uploads`
- 🗓️ `CALENDAR_IDS` aus der Umgebung wurde ignoriert
- 🕒 Wettervorhersage nutzte die Container-Zeitzone statt der eingestellten Zeitzone
- 🔑 OAuth-Redirect-URI in der Doku korrigiert (`/api/auth/google/callback`)

### Security
- 🔒 FHEM-URL, -User und -Passwort wurden über das öffentliche `/api/settings` ausgeliefert – entfernt
- 🔒 Keine Fallback-Werte mehr für `SECRET_KEY` und `ADMIN_PASSWORD`, der Server startet ohne sie nicht
- 🔒 Zeitkonstanter Passwortvergleich, Login-Rate-Limit (5 Versuche in 5 Minuten), Session-Cookie mit `HttpOnly` und `SameSite=Lax`
- 🔒 Admin-API maskiert Secrets, speichert nur bekannte Einstellungs-Schlüssel und lässt Secrets bei maskierten oder leeren Werten unverändert
- 🔒 OAuth-Callback prüft `state` und verlangt Admin-Login
- 🔒 Kalendertitel und weitere Texte werden im Dashboard escaped (XSS)
- 🔒 Fehlerdetails werden nicht mehr an Clients ausgegeben, sondern geloggt

### Migration
- `ADMIN_PASSWORD` und `SECRET_KEY` müssen gesetzt sein.
- Bilder, die vor 1.2 hochgeladen wurden, sind nach dem Update nicht mehr vorhanden; die Einträge im Admin einmal löschen und neu hochladen.

---

## [1.1.1] – 2026-06-13

### Fixed
- 🐛 `theme`-Feld fehlte in `DEFAULT_SETTINGS` und `public_settings()` → Dashboard zeigte keine Theme-Klasse, nur heller Hintergrund
- 🌗 Bildschirmhelligkeit wird jetzt korrekt als CSS-Variable `--bg-brightness` gesetzt und per `filter: brightness()` angewendet (statt nicht-funktionalem rgba-Overlay)
- 🖼️ Unsplash-Integration: URL auf `source.unsplash.com/featured/1920x1080/?{query}` korrigiert, Cache-Buster `?_={timestamp}` ergänzt
- 📄 `index.html` komplett überarbeitet – alle 6 Themes, Brightness-Fix und Unsplash-Fix integriert
- 📝 `demo.html` – Layout-Switcher (Classic / Zentriert / Minimal) ergänzt
- ⚙️ `.env.example` – Pflichtfelder klar markiert, optionale Felder leer mit Kommentaren

---

## [1.1.0] – 2026-06-13

### Added
- 🎨 Neues Theme-System mit 6 Dashboard-Themes: Classic, Month, Focus, Weather, Compact und Split
- 🧩 Theme-Picker im Admin-Panel mit visuellen SVG-Vorschaukarten
- 📅 Monatsansicht mit vollflächigem Kalender-Raster und farbigen Event-Chips
- ⭐ Neues Split-Layout mit Uhr/Wetter links und Monatsraster rechts
- 📘 README.md und README_EN.md auf aktuellen Funktionsstand gebracht

### Changed
- 🛠️ Design-Bereich im Admin-Panel zu „Design & Theme" erweitert
- 📋 Dokumentation an aktuellen UI- und Feature-Stand angepasst
- 🧱 Dashboard-Frontend strukturell auf mehrere Theme-Layouts erweitert
- 🎯 Compact- und Weather-Theme nutzen themenspezifisch reduzierte Event-Anzahl

---

## [1.0.0] – 2026-06-12

### Added
- 🎞️ Dashboard mit Echtzeit-Uhrzeit, Datum, Google Kalender & Wetter
- 🛠️ Passwortgeschütztes Admin-Panel unter `/admin`
- 🔑 Google OAuth2-Flow direkt im Browser (inkl. CSRF-Schutz via State-Parameter)
- 🗓️ Kalender-Auswahl per Toggle im Admin-Panel
- 🎨 Design-Konfiguration: Schriftart, -größe, Akzentfarbe
- 🖼️ Hintergrund-Verwaltung: Unsplash-Query + eigene Bilder per Drag & Drop
- 🌤️ Wetter-Konfiguration (Stadt + API-Key) im Admin
- 🐳 Docker-Ready mit `docker-compose.yml` inkl. Healthcheck & Volume
- 📊 Status-Übersicht im Admin-Dashboard
- 🔒 Sicherheit: Keine Fallback-Secrets, SHA256-Passwortvergleich, Flask-Session
- 🔍 TruffleHog Secret-Scan Workflow (täglich + bei jedem Push)
- 📄 `requirements.txt` für Bare-Metal-Installation
- 📜 Kiosk-Startskript `scripts/kiosk.sh` für DietPi/LXDE
- 🌍 Erster Start leitet automatisch auf `/admin` weiter wenn Google nicht konfiguriert
- 📄 `README.md` (DE) & `README_EN.md` (EN) mit vollständiger Dokumentation
- 🎨 Logo

### Security
- `ADMIN_PASSWORD` & `SECRET_KEY` sind Pflicht – Server startet nicht ohne sie
- OAuth State-Parameter (CSRF-Schutz) via `secrets.token_urlsafe(32)`
- Secrets im Admin-Panel maskiert
- `.env` in `.gitignore` – nie im Repo
- TruffleHog Workflow aktiv
