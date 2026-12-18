# 🖥️ hAI.CalBoard

<div align="center">

![hAI.CalBoard Logo](https://user-gen-media-assets.s3.amazonaws.com/gpt4o_images/efe4dd3d-88a7-4f27-ace9-72f4ef2db416.png)

**Self-hosted Smart Home Dashboard** – Google Calendar · Weather · Clock · Background Slideshow · Themes · FHEM

---

[![MIT License](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)](LICENSE)
[![Docker](https://img.shields.io/badge/Docker-Container-2496ED?style=for-the-badge&logo=docker&logoColor=white)](docker-compose.yml)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)](Dockerfile)
[![Flask](https://img.shields.io/badge/Flask-Backend-000000?style=for-the-badge&logo=flask&logoColor=white)](app/server.py)
[![Port](https://img.shields.io/badge/Port-4455-FF6B6B?style=for-the-badge&logo=googlechrome&logoColor=white)](docker-compose.yml)
[![Google Calendar](https://img.shields.io/badge/Google%20Calendar-API-4285F4?style=for-the-badge&logo=googlecalendar&logoColor=white)](https://developers.google.com/calendar)
[![OpenWeatherMap](https://img.shields.io/badge/OpenWeatherMap-API-EB6E4B?style=for-the-badge&logo=openweathermap&logoColor=white)](https://openweathermap.org)
[![Self-Hosted](https://img.shields.io/badge/Self--Hosted-✔-brightgreen?style=for-the-badge)](https://github.com/jbkunama1/hAI.CalBoard)
[![Admin Panel](https://img.shields.io/badge/Admin-Panel-9c27b0?style=for-the-badge&logo=googlechrome&logoColor=white)](app/static/admin.html)

[🇩🇪 Deutsch](README.md) | 🇬🇧 English

</div>

---

## ⚡ Quick Start (3 steps)

> On first launch, `.env` only needs **2 entries**. The server will not start without `ADMIN_PASSWORD` and `SECRET_KEY`.
> Google, weather, calendars and themes are configured afterwards in the **admin panel**.

### Step 1 – Create minimal `.env`

```bash
cp .env.example .env
```

Then edit `.env` and set these two values:

```env
ADMIN_PASSWORD=your_secure_password
SECRET_KEY=some_long_random_string_at_least_32_characters
```

### Step 2 – Start container

```bash
# The external network must exist first (once):
docker network create highfishNetwork

git clone https://github.com/jbkunama1/hAI.CalBoard.git
cd hAI.CalBoard
docker compose up -d
```

> The prebuilt image is pulled from the GitHub Container Registry
> (`ghcr.io/jbkunama1/hai.calboard:latest`). For a local build, uncomment `build: .`
> in `docker-compose.yml` and run `docker compose up -d --build`.

### Step 3 – Open browser

```text
http://your-ip:4455
```

Admin panel: `http://your-ip:4455/admin`

---

## ✨ Features

| Feature | Details |
|---|---|
| 🗓️ **Google Calendar** | Multiple calendars via OAuth2 refresh token, refreshed every 5 minutes, events grouped by day |
| 🌤️ **Weather** | OpenWeatherMap, current weather + 5-day forecast (min/max, icon), every 10 minutes |
| 🕐 **Clock & Date** | Second-precise, 24h/12h, selectable time zone and date formats |
| 🖼️ **Background** | Picsum (no key), Bing image of the day, Unsplash (API key) or your own images, configurable interval |
| 🎨 **3 Themes** | Classic, Weather, Compact |
| 🧩 **5 Layout presets** | Clock top, clock bottom, clock centered, weather left, large calendar (for the Classic theme) |
| 📜 **On This Day** | Wikipedia events for today, configurable language, three rotating entries |
| 🏠 **FHEM** | Sensor readings (temperature, humidity, door, weather, pressure) from the FHEM JSON API |
| 🐳 **Docker-Ready** | Prebuilt GHCR image (amd64 + arm64), port `4455`, healthcheck on `/health` |
| 🔒 **Secure** | Required secrets, login rate limit, masked secrets in admin, OAuth state check |
| 🛠️ **Admin Panel** | Password-protected web UI at `/admin` |

---

## 🛠️ Admin Panel

Available at **`http://your-ip:4455/admin`**.

| Section | Function |
|---|---|
| 📅 **Google Calendar** | Client ID/secret, start OAuth flow, calendar IDs, load calendars |
| 🌤️ **Weather** | OpenWeatherMap API key and city |
| ⚙️ **Display** | Weather, calendar, seconds, OnThisDay (language), FHEM (URL/user/password), max. events |
| 🖼️ **Background** | Mode (Picsum, Bing, Unsplash, custom images), interval, brightness, image upload |
| 🎨 **Theme** | Classic, Weather or Compact with previews |
| ✏️ **Font & Color** | Font, sizes, accent color, time/date format, time zone |
| 🎛️ **Theme customization** | Colors, spacing, layout preset |

> Secrets (client secret, refresh token, API keys, FHEM password) are shown masked (`********`) in the admin. Saving a masked or empty value leaves the stored secret unchanged.
> Settings are stored in `/data/settings.json`, uploaded images in `/data/uploads`.

### Available themes

| Theme | Description |
|---|---|
| **Classic** | Clock left, weather right, event list below (works with the layout presets) |
| **Weather** | Weather left, clock right, events below |
| **Compact** | Single column, small clock, for small displays |

---

## 🔑 Google OAuth setup

```text
1. Open https://console.cloud.google.com and create a new project
2. Enable the Google Calendar API
3. Create an OAuth client ID (Web application)
4. Set the redirect URI:
   http://your-ip:4455/api/auth/google/callback
5. Enter client ID and secret in the admin panel and save
6. Click "Connect Google (OAuth)"
7. Grant access → the refresh token is stored automatically
```

---

## 🌤️ Weather setup

```text
1. Create a free account at https://openweathermap.org
2. Generate an API key
3. Enter it in Admin → Weather
4. Set the city → Save
```

---

## 🏠 FHEM & On This Day

- **FHEM:** In the admin under "Display" enter the FHEM JSON API URL, e.g. `http://192.168.1.10:8083/fhem`, plus user and password. Readings whose name contains `temperature`, `humidity`, `door`, `weather` or `pressure` are shown. Requests are cached for 30 seconds. The credentials are not exposed publicly.
- **On This Day:** Source is the Wikipedia REST API in the selected language (`de`, `en`, ...). Three events are shown and rotate every 8 hours.

---

## ⚙️ Environment variables

> Template: [`.env.example`](.env.example)

| Variable | Required | Description |
|---|:---:|---|
| `ADMIN_PASSWORD` | ✅ | Access to the admin panel (the server does not start without it) |
| `SECRET_KEY` | ✅ | Flask session key (at least 32 characters, the server does not start without it) |
| `COOKIE_SECURE` | ⭕ | `1` = session cookie over HTTPS only (default `0`) |
| `GOOGLE_CLIENT_ID` | ⭕ | Optional, can be set in admin |
| `GOOGLE_CLIENT_SECRET` | ⭕ | Optional, can be set in admin |
| `GOOGLE_REFRESH_TOKEN` | ⭕ | Stored automatically via OAuth |
| `CALENDAR_IDS` | ⭕ | Initial calendar IDs, can be overridden in admin |
| `OPENWEATHER_API_KEY` | ⭕ | Optional, can be set in admin |
| `CITY` | ⭕ | Default city for the weather |
| `ONTHISDAY_LANGUAGE` | ⭕ | Wikipedia language for OnThisDay (default `de`) |
| `FHEM_URL` | ⭕ | FHEM JSON API URL, e.g. `http://fhem:8083/fhem` |
| `FHEM_USER` | ⭕ | FHEM login user (default `fhem`) |
| `FHEM_PASSWORD` | ⭕ | FHEM login password |
| `SETTINGS_FILE` | ⭕ | Path of the settings file (default `/data/settings.json`) |
| `UPLOAD_DIR` | ⭕ | Folder for background images (default: `uploads/` next to the settings file) |

> Environment variables are only initial values. Once you save in the admin, the values from `/data/settings.json` apply.

---

## 🔒 Security

- `ADMIN_PASSWORD` and `SECRET_KEY` are required, there are no fallback values.
- Login: constant-time password comparison; after 5 failed attempts within 5 minutes the IP is blocked (HTTP 429).
- Secrets are masked in the admin, FHEM credentials cannot be read via `/api/settings`.
- The OAuth flow checks the `state` parameter and is only reachable by logged-in admins.
- The container runs as a non-root user.
- The dashboard (`/`) and its data endpoints (`/api/weather`, `/api/calendar`, `/api/onthisday`, `/api/fhem`) are readable without login. Run the instance on your LAN only, or behind a reverse proxy with access control and HTTPS (then set `COOKIE_SECURE=1`).

---

## 🚀 Other installation methods

### 📦 Portainer

The image is built automatically on every push to `main` and published to
`ghcr.io/jbkunama1/hai.calboard:latest`.

1. **Stacks** → **Add stack**, choose a name
2. Use the **Web editor** and paste the content of `docker-compose.yml` (or the `image:` based service)
3. Set at least `ADMIN_PASSWORD` and `SECRET_KEY` as environment variables
4. Make sure the external network exists: `docker network create highfishNetwork`
5. Deploy the stack

### 🔧 Bare metal

```bash
git clone https://github.com/jbkunama1/hAI.CalBoard.git
cd hAI.CalBoard
pip install -r requirements.txt
cp .env.example .env
export $(cat .env | xargs)
export SETTINGS_FILE="$PWD/data/settings.json"
cd app && gunicorn --bind 0.0.0.0:4455 server:app
```

> Without `SETTINGS_FILE` the server tries to write to `/data/settings.json`.

---

## 🗂️ Project structure

```text
hAI.CalBoard/
├── docker-compose.yml
├── Dockerfile
├── index.html            # GitHub Pages promo page
├── demo.html             # self-contained live demo
├── .env.example
├── README.md
├── README_EN.md
├── CHANGELOG.md
├── requirements.txt
├── assets/               # graphics
├── docs/                 # additional documentation
├── game.gif              # space shooter GIF (updated by a workflow)
├── .github/workflows/    # CI: Docker build (GHCR), GitHub Pages, TruffleHog
├── scripts/
│   ├── kiosk.sh
│   └── autostart.desktop
└── app/
    ├── server.py
    └── static/
        ├── index.html    # dashboard
        └── admin.html    # admin panel
```

---

## 🔄 Update intervals

```text
🕐 Clock         → every second
🌤️ Weather       → every 10 minutes (forecast included)
🗓️ Calendar      → every 5 minutes
📜 On This Day   → reloaded hourly, entries rotate every 8 hours
🏠 FHEM          → every minute (server caches for 30 seconds)
🖼️ Background    → configurable (default: 30 min)
```

---

## 🛠️ Troubleshooting

| Problem | Solution |
|---|---|
| Container does not start or exits immediately | Check `docker logs hAI-CalBoard`, usually `ADMIN_PASSWORD` or `SECRET_KEY` is missing |
| `docker compose` aborts with "ADMIN_PASSWORD fehlt" | Create `.env` and set both required values |
| Network `highfishNetwork` not found | `docker network create highfishNetwork` |
| Admin login fails | Check `ADMIN_PASSWORD`; after 5 failed attempts wait 5 minutes (HTTP 429) |
| Login does not work over `http://` | Only set `COOKIE_SECURE=1` behind HTTPS, otherwise leave it at `0` |
| Calendar is empty | Admin → Google Calendar → check connection and calendar IDs |
| Weather not loading | Admin → Weather → check API key + city |
| FHEM tile missing | Check the FHEM URL in the admin; the tile stays hidden without matching readings |
| OnThisDay empty | Check the language in the admin (`de`, `en`); the server needs access to wikipedia.org |
| Port 4455 already in use | Change the port in `docker-compose.yml` |
| OAuth fails | Verify the redirect URI exactly: `/api/auth/google/callback` |
| Background images gone after an update | Up to 1.1 uploads lived inside the container and were lost on update; from 1.2 they are stored in the volume under `/data/uploads` |
| Settings are lost | Check the Docker volume `calboard_data` |

---

## 📺 DietPi / Kiosk mode

```bash
bash scripts/kiosk.sh
```

Or:

```bash
mkdir -p ~/.config/autostart
cp scripts/autostart.desktop ~/.config/autostart/
```

---

## 📝 License

MIT License – © 2026 Daniel Lienhard

<div align="center">
Made with ❤️ in Pfinztal · Powered by Flask, Docker & Google Calendar API
</div>
