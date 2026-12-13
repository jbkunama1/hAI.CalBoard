import os
import sys
import json
import time
import uuid
import hmac
import threading
import requests
from datetime import datetime, timedelta
from flask import Flask, jsonify, request, send_from_directory, session
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request as GoogleRequest
from googleapiclient.discovery import build
from functools import wraps
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

SECRET_KEY = os.environ.get('SECRET_KEY', '')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', '')
if not SECRET_KEY or not ADMIN_PASSWORD:
    sys.exit('FATAL: ADMIN_PASSWORD und SECRET_KEY muessen gesetzt sein.')

app = Flask(__name__, static_folder='static')
app.secret_key = SECRET_KEY
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Lax',
    SESSION_COOKIE_SECURE=os.environ.get('COOKIE_SECURE', '0') == '1',
    MAX_CONTENT_LENGTH=16 * 1024 * 1024,
)

SETTINGS_FILE = os.environ.get('SETTINGS_FILE', '/data/settings.json')
UPLOAD_DIR = os.environ.get('UPLOAD_DIR', os.path.join(os.path.dirname(SETTINGS_FILE), 'uploads'))
MASK = '********'
SECRET_KEYS = ('google_client_secret', 'google_refresh_token', 'openweather_api_key',
               'bg_unsplash_key', 'fhem_password')

DEFAULT_SETTINGS = {
    'font_family': 'Segoe UI',
    'font_size_time': '7.5',
    'font_size_date': '1.5',
    'font_size_events': '1.0',
    'bg_mode': 'picsum',
    'bg_unsplash_query': 'nature,landscape',
    'bg_unsplash_key': '',
    'bg_interval': 30,
    'bg_brightness': 0.45,
    'accent_color': '#4caf50',
    'show_weather': True,
    'show_calendar': True,
    'show_seconds': False,
    'calendar_ids': os.environ.get('CALENDAR_IDS', ''),
    'max_events': 8,
    'city': os.environ.get('CITY', 'Pfinztal'),
    'google_client_id': os.environ.get('GOOGLE_CLIENT_ID', ''),
    'google_client_secret': os.environ.get('GOOGLE_CLIENT_SECRET', ''),
    'google_refresh_token': os.environ.get('GOOGLE_REFRESH_TOKEN', ''),
    'openweather_api_key': os.environ.get('OPENWEATHER_API_KEY', ''),
    'custom_bg_images': [],
    'layout': 'default',
    'time_format': '24h',
    'date_format': 'long',
    'overlay_style': 'dark',
    'event_style': 'card',
    'theme': 'classic',
    'timezone': 'Europe/Berlin',
    'theme_time_color': '#ffffff',
    'theme_date_color': 'rgba(255,255,255,0.75)',
    'theme_event_bg': 'rgba(255,255,255,0.10)',
    'theme_accent_opacity': '1.0',
    'theme_padding': '36',
    'theme_event_gap': '8',
    'theme_layout_preset': 'time-top',
    'show_onthisday': True,
    'onthisday_language': os.environ.get('ONTHISDAY_LANGUAGE', 'de'),
    'show_fhem': True,
    'fhem_url': os.environ.get('FHEM_URL', ''),
    'fhem_user': os.environ.get('FHEM_USER', 'fhem'),
    'fhem_password': os.environ.get('FHEM_PASSWORD', ''),
}

PUBLIC_KEYS = [
    'font_family', 'font_size_time', 'font_size_date', 'font_size_events',
    'bg_mode', 'bg_unsplash_query', 'bg_interval', 'bg_brightness', 'accent_color',
    'show_weather', 'show_calendar', 'show_seconds', 'max_events', 'city',
    'custom_bg_images', 'layout', 'time_format', 'date_format', 'overlay_style',
    'event_style', 'theme', 'timezone',
    'theme_time_color', 'theme_date_color', 'theme_event_bg',
    'theme_accent_opacity', 'theme_padding', 'theme_event_gap',
    'theme_layout_preset',
    'show_onthisday', 'onthisday_language', 'show_fhem',
]

_settings_cache = None
_settings_lock = threading.Lock()
_cache_lock = threading.Lock()
_onthisday_cache = {}
_fhem_cache = {'ts': 0, 'data': None}
_login_attempts = {}
MAX_ATTEMPTS = 5
WINDOW = 300


def load_settings():
    global _settings_cache
    with _settings_lock:
        if _settings_cache is not None:
            return _settings_cache
        try:
            with open(SETTINGS_FILE, 'r') as f:
                data = json.load(f)
            merged = {**DEFAULT_SETTINGS, **data}
        except (FileNotFoundError, json.JSONDecodeError):
            merged = dict(DEFAULT_SETTINGS)
        _settings_cache = merged
        return merged


def save_settings(settings):
    global _settings_cache
    with _settings_lock:
        os.makedirs(os.path.dirname(SETTINGS_FILE), exist_ok=True)
        tmp = SETTINGS_FILE + '.tmp'
        with open(tmp, 'w') as f:
            json.dump(settings, f, indent=2)
        os.replace(tmp, SETTINGS_FILE)
        _settings_cache = settings


def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('authenticated'):
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated


def _client_ip():
    return request.headers.get('X-Forwarded-For', request.remote_addr or '?').split(',')[0].strip()


def _rate_limited(ip):
    now = time.time()
    attempts = [t for t in _login_attempts.get(ip, []) if now - t < WINDOW]
    _login_attempts[ip] = attempts
    return len(attempts) >= MAX_ATTEMPTS


@app.route('/')
def index():
    return send_from_directory('static', 'index.html')


@app.route('/admin')
def admin():
    return send_from_directory('static', 'admin.html')


@app.route('/health')
def health():
    return jsonify({'status': 'ok'})


@app.route('/uploads/<path:filename>')
def uploads(filename):
    return send_from_directory(UPLOAD_DIR, filename)


@app.route('/api/login', methods=['POST'])
def login():
    ip = _client_ip()
    if _rate_limited(ip):
        return jsonify({'error': 'Too many attempts'}), 429
    data = request.get_json(silent=True) or {}
    pw = str(data.get('password', ''))
    if hmac.compare_digest(pw.encode(), ADMIN_PASSWORD.encode()):
        _login_attempts.pop(ip, None)
        session.clear()
        session['authenticated'] = True
        return jsonify({'ok': True})
    _login_attempts.setdefault(ip, []).append(time.time())
    return jsonify({'error': 'Wrong password'}), 403


@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'ok': True})


@app.route('/api/onthisday')
def onthisday():
    s = load_settings()
    tz = s.get('timezone') or 'Europe/Berlin'
    try:
        now = datetime.now(ZoneInfo(tz))
    except Exception:
        now = datetime.utcnow()
    lang = (s.get('onthisday_language') or 'de').lower()
    if not lang.isalpha() or len(lang) > 3:
        lang = 'de'
    month, day = now.month, now.day
    slot = now.hour // 8
    key = f'{lang}-{month}-{day}-{slot}'
    with _cache_lock:
        cached = _onthisday_cache.get(key)
    if cached is None:
        events = []
        try:
            resp = requests.get(
                f'https://{lang}.wikipedia.org/api/rest_v1/feed/onthisday/events/{month}/{day}',
                timeout=5, headers={'User-Agent': 'hAI.CalBoard/1.2'})
            resp.raise_for_status()
            raw = resp.json().get('events', [])
            for e in raw:
                pages = e.get('pages') or []
                heading = pages[0].get('normalizedtitle') or pages[0].get('title', '') if pages else ''
                events.append({'year': e.get('year'), 'heading': heading, 'text': e.get('text', '')})
            events = [events[(slot * 3 + i) % len(events)] for i in range(min(3, len(events)))]
            with _cache_lock:
                for k in [k for k in _onthisday_cache if not k.startswith(f'{lang}-{month}-{day}-')]:
                    del _onthisday_cache[k]
                _onthisday_cache[key] = events
        except Exception as ex:
            app.logger.warning('onthisday failed: %s', ex)
        cached = events
    return jsonify({'date': f'{month}-{day}', 'language': lang, 'events': cached})


@app.route('/api/fhem')
def fhem():
    s = load_settings()
    fhem_url = s.get('fhem_url', '')
    if not fhem_url:
        return jsonify({'enabled': False}), 200
    with _cache_lock:
        if _fhem_cache['data'] is not None and time.time() - _fhem_cache['ts'] < 30:
            return jsonify(_fhem_cache['data'])
    auth = None
    if s.get('fhem_user') and s.get('fhem_password'):
        auth = (s['fhem_user'], s['fhem_password'])
    try:
        r = requests.get(f'{fhem_url}?cmd=jsonlist2', auth=auth, timeout=5)
        r.raise_for_status()
        raw = r.json()
    except Exception as ex:
        app.logger.warning('fhem failed: %s', ex)
        return jsonify({'enabled': False}), 200
    result = []
    for d in raw.get('Results') or []:
        picked = {}
        for name, meta in (d.get('Readings') or {}).items():
            if any(t in name.lower() for t in ('temperature', 'humidity', 'door', 'weather', 'pressure')):
                picked[name] = meta.get('Value', '')
        if picked:
            result.append({'name': d.get('Name', '?'), 'type': d.get('Type', ''), 'readings': picked})
    ret = {'enabled': True, 'devices': result}
    with _cache_lock:
        _fhem_cache.update(ts=time.time(), data=ret)
    return jsonify(ret)


@app.route('/api/settings')
def settings():
    s = load_settings()
    return jsonify({k: s[k] for k in PUBLIC_KEYS if k in s})


@app.route('/api/admin/settings', methods=['GET'])
@require_auth
def admin_get_settings():
    s = dict(load_settings())
    for k in SECRET_KEYS:
        if s.get(k):
            s[k] = MASK
    return jsonify(s)


@app.route('/api/admin/settings', methods=['POST'])
@require_auth
def admin_save_settings():
    data = request.get_json(silent=True) or {}
    current = dict(load_settings())
    for k, v in data.items():
        if k not in DEFAULT_SETTINGS:
            continue
        if k in SECRET_KEYS and (v == MASK or v == ''):
            continue
        current[k] = v
    save_settings(current)
    with _cache_lock:
        _fhem_cache.update(ts=0, data=None)
    return jsonify({'ok': True})


@app.route('/api/admin/upload-bg', methods=['POST'])
@require_auth
def upload_bg():
    if 'file' not in request.files:
        return jsonify({'error': 'No file'}), 400
    f = request.files['file']
    ext = (f.filename or '').rsplit('.', 1)[-1].lower()
    if ext not in ('jpg', 'jpeg', 'png', 'webp', 'gif'):
        return jsonify({'error': 'Invalid type'}), 400
    filename = str(uuid.uuid4()) + '.' + ext
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    f.save(os.path.join(UPLOAD_DIR, filename))
    s = dict(load_settings())
    url = '/uploads/' + filename
    s['custom_bg_images'] = list(s.get('custom_bg_images', [])) + [url]
    save_settings(s)
    return jsonify({'ok': True, 'url': url})


@app.route('/api/admin/delete-bg', methods=['POST'])
@require_auth
def delete_bg():
    data = request.get_json(silent=True) or {}
    url = data.get('url', '')
    s = dict(load_settings())
    images = list(s.get('custom_bg_images', []))
    if url in images:
        images.remove(url)
        s['custom_bg_images'] = images
        save_settings(s)
        if url.startswith('/uploads/'):
            name = os.path.basename(url)
            try:
                os.remove(os.path.join(UPLOAD_DIR, name))
            except OSError:
                pass
    return jsonify({'ok': True})


@app.route('/api/background')
def background_proxy():
    try:
        r = requests.get(
            'https://www.bing.com/HPImageArchive.aspx',
            params={'format': 'js', 'idx': 0, 'n': 1, 'mkt': 'de-DE'},
            timeout=5
        )
        data = r.json()
        full_url = 'https://www.bing.com' + data['images'][0]['url']
        img = requests.get(full_url, timeout=10)
        return img.content, 200, {'Content-Type': 'image/jpeg', 'Cache-Control': 'public, max-age=3600'}
    except Exception as e:
        app.logger.warning('background failed: %s', e)
        return jsonify({'error': 'upstream error'}), 502


@app.route('/api/weather')
def weather():
    s = load_settings()
    api_key = s.get('openweather_api_key', '')
    city = s.get('city', 'Berlin')
    if not api_key:
        return jsonify({'error': 'No API key'}), 400
    try:
        r = requests.get(
            'https://api.openweathermap.org/data/2.5/weather',
            params={'q': city, 'appid': api_key, 'units': 'metric', 'lang': 'de'},
            timeout=5
        )
        return jsonify(r.json())
    except Exception as e:
        app.logger.warning('weather failed: %s', e)
        return jsonify({'error': 'upstream error'}), 500


@app.route('/api/weather/forecast')
def weather_forecast():
    s = load_settings()
    api_key = s.get('openweather_api_key', '')
    city = s.get('city', 'Berlin')
    if not api_key:
        return jsonify({'error': 'No API key'}), 400
    try:
        tz = ZoneInfo(s.get('timezone') or 'Europe/Berlin')
        r = requests.get(
            'https://api.openweathermap.org/data/2.5/forecast',
            params={'q': city, 'appid': api_key, 'units': 'metric', 'lang': 'de'},
            timeout=5
        )
        data = r.json()
        daily = {}
        for entry in data.get('list', []):
            date = datetime.fromtimestamp(entry['dt'], tz).date().isoformat()
            temp = entry['main']['temp']
            if date not in daily:
                daily[date] = {'temp_min': temp, 'temp_max': temp,
                               'icon': entry['weather'][0]['icon'],
                               'description': entry['weather'][0]['description']}
            else:
                daily[date]['temp_min'] = min(daily[date]['temp_min'], temp)
                daily[date]['temp_max'] = max(daily[date]['temp_max'], temp)
        forecast = [{
            'date': d,
            'temp_min': round(daily[d]['temp_min']),
            'temp_max': round(daily[d]['temp_max']),
            'icon': daily[d]['icon'],
            'description': daily[d]['description']
        } for d in sorted(daily)[:5]]
        return jsonify({'forecast': forecast})
    except Exception as e:
        app.logger.warning('forecast failed: %s', e)
        return jsonify({'error': 'upstream error'}), 500


@app.route('/api/calendar')
def calendar():
    s = load_settings()
    client_id = s.get('google_client_id', '')
    client_secret = s.get('google_client_secret', '')
    refresh_token = s.get('google_refresh_token', '')
    if not all([client_id, client_secret, refresh_token]):
        return jsonify({'events': [], 'error': 'Google not configured'})
    try:
        creds = Credentials(token=None, refresh_token=refresh_token, client_id=client_id,
                            client_secret=client_secret, token_uri='https://oauth2.googleapis.com/token')
        creds.refresh(GoogleRequest())
        service = build('calendar', 'v3', credentials=creds, cache_discovery=False)
        tz = s.get('timezone', 'Europe/Berlin')
        now = datetime.now(ZoneInfo(tz))
        time_min = now.isoformat()
        time_max = (now + timedelta(days=30)).isoformat()
        calendar_ids = s.get('calendar_ids', '')
        if calendar_ids:
            ids = [x.strip() for x in calendar_ids.split(',') if x.strip()]
        else:
            cal_list = service.calendarList().list().execute()
            ids = [c['id'] for c in cal_list.get('items', [])]
        all_events = []
        for cal_id in ids:
            try:
                result = service.events().list(calendarId=cal_id, timeMin=time_min, timeMax=time_max,
                                               maxResults=50, singleEvents=True, orderBy='startTime').execute()
                for ev in result.get('items', []):
                    start = ev.get('start', {})
                    all_events.append({
                        'id': ev.get('id'),
                        'title': ev.get('summary', '(kein Titel)'),
                        'start': start.get('dateTime') or start.get('date'),
                        'allDay': 'date' in start,
                        'color': ev.get('colorId'),
                        'calendarId': cal_id
                    })
            except Exception as ex:
                app.logger.warning('calendar %s failed: %s', cal_id, ex)
        all_events.sort(key=lambda e: e['start'] or '')
        return jsonify({'events': all_events[:int(s.get('max_events', 8))]})
    except Exception as e:
        app.logger.warning('calendar failed: %s', e)
        return jsonify({'events': [], 'error': 'calendar error'})


@app.route('/api/auth/google')
@require_auth
def google_auth():
    s = load_settings()
    client_id = s.get('google_client_id', '')
    if not client_id:
        return 'Google Client ID fehlt', 400
    state = uuid.uuid4().hex + uuid.uuid4().hex
    session['oauth_state'] = state
    redirect_uri = request.host_url.rstrip('/') + '/api/auth/google/callback'
    params = urlencode({
        'client_id': client_id,
        'redirect_uri': redirect_uri,
        'response_type': 'code',
        'scope': 'https://www.googleapis.com/auth/calendar.readonly',
        'access_type': 'offline',
        'prompt': 'consent',
        'state': state,
    })
    from flask import redirect
    return redirect('https://accounts.google.com/o/oauth2/v2/auth?' + params)


@app.route('/api/auth/google/callback')
@require_auth
def google_callback():
    expected = session.pop('oauth_state', None)
    got = request.args.get('state', '')
    if not expected or not hmac.compare_digest(expected, got):
        return 'Ungueltiger State', 400
    code = request.args.get('code')
    if not code:
        return 'Kein Code erhalten', 400
    s = dict(load_settings())
    redirect_uri = request.host_url.rstrip('/') + '/api/auth/google/callback'
    r = requests.post('https://oauth2.googleapis.com/token', data={
        'code': code,
        'client_id': s.get('google_client_id'),
        'client_secret': s.get('google_client_secret'),
        'redirect_uri': redirect_uri,
        'grant_type': 'authorization_code'
    }, timeout=10)
    tokens = r.json()
    refresh_token = tokens.get('refresh_token')
    if refresh_token:
        s['google_refresh_token'] = refresh_token
        save_settings(s)
        return '<script>window.close();window.opener&&window.opener.location.reload();</script><p>Google verbunden! Du kannst dieses Fenster schliessen.</p>'
    return 'Fehler beim Token-Austausch', 400


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
