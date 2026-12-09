# My Kitchen Baking Project — Complete Documentation (English)

> Last updated: 2026-12 (v4 — golden-ratio redesign, WhiteNoise static fix, cache-busting)
> v3 added port 8004 + `change_port.sh`; v2 added video links, promo video, site settings and help buttons.
> This document is the full map of the project: where every file lives, what it does, and how to modify / update it.
> Persian document: `docs/DOCUMENTATION_FA.md`

---

## 1) What is this project?

"My Kitchen Baking" is a Django website that shows recipes (cakes, pastries, food) with photos, ingredients, preparation steps, optional social video links (YouTube / TikTok / Instagram / Facebook), a home-page promo video and SEO hashtags.

Key features and where they live:

| Feature | Implementation location |
|---|---|
| Recipe cards with photo, ingredients, steps | `recipes/views.py` (`home`, `recipe_detail`) + `templates/home.html`, `templates/detail.html` |
| Social video links per recipe — only filled ones are shown | `video_links` property in `recipes/models.py` + "Watch the video" card in `templates/detail.html` + 4 URL fields in `recipes/forms.py` |
| Promo video on the home page (golden-ratio layout) | `SiteSettings.promo_video` in `recipes/models.py` + `.promo` section in `templates/home.html` + upload form in `templates/panel/settings.html` |
| Site logo (default: shipped image, replaceable in the panel) | `SiteSettings.logo` + `templates/panel/settings.html` + `SITE_LOGO_URL` in `recipes/context_processors.py` |
| Management panel with username/password login | `templates/registration/login.html` + `recipes/views.py` (`panel_*` functions) |
| Login menu in the header for visitors | `.main-nav` in `templates/base.html` |
| Help ("?") button on every panel page | `.help-btn` buttons + hidden `#help-*` blocks in `templates/panel/*` + dialog logic in `static/js/app.js` |
| Dark / light mode toggle on all pages | `#theme-toggle` button in `templates/base.html` + `static/js/app.js` + color variables in `static/css/style.css` |
| Whole-project language switch (EN, DE, FA, AR) | `.lang-switch` links in `templates/base.html` + `set_language` view in `recipes/views.py` + `locale/*` catalogs |
| Compact clock & date next to the language switcher, in the active language | `.clock--compact` in `templates/base.html` + `updateClock` in `static/js/app.js` |
| Jalali date for Persian, Gregorian for EN/DE, Hijri for Arabic | `CAL_BY_LANG` array in `static/js/app.js` |
| Search & category filtering | `home` view in `recipes/views.py` + search form in `templates/home.html` |
| SEO hashtags — meta tags only, never shown to visitors | `meta_keywords` block in `templates/detail.html` + `keyword_list` property in `recipes/models.py` |
| Fibonacci (golden ratio 1.618) layout | `.golden-grid` class and `--phi` variable in `static/css/style.css` |
| One-command Ubuntu install + default superuser | `install.sh` in the project root |
| Public port 8004 + one-command port change | `install.sh` (`PUBLIC_PORT`) + `change_port.sh` + Nginx config |

Important defaults:

- Languages: `en`, `de`, `fa`, `ar` — see `config/settings.py` (`LANGUAGES`).
- Content fallback: Persian first, then English (`MODELTRANSLATION_FALLBACK_LANGUAGES = {'default': ('fa', 'en')}`). To show every visitor their own language, fill all 4 language tabs of each recipe — the demo recipes ship fully translated.
- Database: SQLite in `db.sqlite3` (no extra service needed).
- Default superuser: username `admin` / password `admin+123` (created by `install.sh`).
- **Public port: `8004`** — after installation the site is at `http://SERVER_IP:8004/`.
  The internal Gunicorn port is `8005` (bound to 127.0.0.1 only, visitors never touch it).
  Change the public port any time with `sudo ./change_port.sh <new-port>` — see section 7.1.

---

## 2) Full directory map

```
my-kitchen-baking/
├── install.sh                  ← Automated Ubuntu installer (Gunicorn + Nginx on port 8004 + superuser)
├── change_port.sh              ← Change the public port of a running installation (e.g. 8004 → 9000)
├── requirements.txt            ← Python packages
├── README.md                   ← Short intro & quick commands
├── manage.py                   ← Django management entry point
├── db.sqlite3                  ← Database file (ships with 3 fully translated demo recipes; deletable)
├── config/                     ← Project configuration
│   ├── settings.py             ← All settings (languages, DB, paths)
│   ├── local_settings.py       ← (server-only) overrides such as DEBUG=False
│   ├── urls.py                 ← Root URL map + panel login/logout
│   ├── wsgi.py                 ← Gunicorn entry point
│   └── asgi.py                 ← ASGI entry point (currently unused)
├── recipes/                    ← Main app: models, views, forms
│   ├── models.py               ← Category, Recipe (+4 video links), SiteSettings (logo, promo video)
│   ├── translation.py          ← Registers the 4-language translated fields
│   ├── views.py                ← Public pages + panel + language switching + settings page
│   ├── urls.py                 ← App routes (home, detail, panel, set-lang, settings)
│   ├── forms.py                ← Recipe / category / site-settings forms
│   ├── admin.py                ← Built-in Django admin (django-admin)
│   ├── apps.py                 ← App config
│   ├── context_processors.py   ← Global template vars (SITE_NAME, SITE_LOGO_URL, SITE_SETTINGS)
│   ├── templatetags/
│   │   ├── __init__.py
│   │   └── recipe_extras.py    ← Template filters: to_lines, get_field
│   └── migrations/             ← DB migrations (0001–0003)
├── templates/                  ← HTML templates
│   ├── base.html               ← Master layout: nav + login menu, lang switcher, compact clock, theme toggle, toasts, help dialog, footer
│   ├── home.html               ← Home: hero + promo video + search + categories + cards + pagination
│   ├── detail.html             ← Recipe page: photo, ingredients, steps, video links (golden ratio)
│   ├── 404.html / 500.html     ← Error pages
│   ├── registration/
│   │   └── login.html          ← Panel login page
│   └── panel/
│       ├── dashboard.html      ← Stats + recipe table + settings card + category manager + help
│       ├── recipe_form.html    ← Add/edit form: 4 language tabs + video links + help
│       ├── settings.html       ← Site logo & promo video upload + help
│       └── recipe_confirm_delete.html ← Delete confirmation + help
├── static/
│   ├── css/style.css           ← All styling: palette, dark/light, RTL, Fibonacci, video buttons, promo, help dialog
│   └── js/app.js               ← JS: theme, clock/date, toasts, confirms, language tabs, help dialog
├── locale/                     ← UI translation catalogs (en/de/fa/ar)
├── media/
│   ├── recipes/…               ← Uploaded recipe photos
│   ├── site/…                  ← Site logo
│   └── promo/…                 ← Promo video
├── staticfiles/                ← Collected static files (generated; don't edit)
└── docs/
    ├── DOCUMENTATION_FA.md     ← Persian documentation
    └── DOCUMENTATION_EN.md     ← This document
```

---

## 3) File-by-file reference

### 3.1) `config/settings.py`
- **Languages**: the `LANGUAGES` list — see section 4 to add a language.
- **Content fallback**: `MODELTRANSLATION_FALLBACK_LANGUAGES = {'default': ('fa', 'en')}`.
- **Database**: `DATABASES` block (currently SQLite).
- **Media paths**: `MEDIA_URL`, `MEDIA_ROOT`.
- **Static files**: served by **WhiteNoise** (`whitenoise.middleware.WhiteNoiseMiddleware`) — Django serves CSS/JS itself, gzip-compressed, even with `DEBUG=False`. Nginx only proxies to Gunicorn; it has no `alias` for `static/` (the project lives under `/root`, which the Nginx worker cannot read).
- **Asset cache-busting**: `ASSET_VERSION = '3.1'` — appended to `style.css` / `app.js` URLs (`?v=3.1`). After editing `static/css/style.css` or `static/js/app.js`, bump this number so browsers drop their cached old copy.
- **Per-server settings**: if `config/local_settings.py` exists it overrides everything here (install.sh creates it with `DEBUG=False` and a random `SECRET_KEY`).

### 3.2) `recipes/models.py`
- `Category`: `name` (translated), `slug` (unique, auto-generated in `save()`), `order`.
- `Recipe`: `category`, `title`, `description`, `ingredients`, `steps`, `hashtags`, `image`, the four optional video-link URL fields (`video_youtube`, `video_tiktok`, `video_instagram`, `video_facebook`), `is_published`, `created_at`, `updated_at`.
  - `keyword_list` → hashtags as a clean list for `<meta name="keywords">`.
  - `video_links` → returns ONLY the platforms the admin filled (name + URL + CSS class); the template loops over it, so empty links never appear.
- `SiteSettings`: single-row table (`SiteSettings.load()`) with `logo` (ImageField) and `promo_video` (FileField). Edited at `/panel/settings/`.
- **Adding a field**: add it to the model → if translatable, register it in `translation.py` → run `python manage.py makemigrations recipes && python manage.py migrate` → add it to `recipes/forms.py` (`TRANSLATED_NAMES` tuple or `Meta.fields`) → update `recipe_form.html` / `detail.html` if needed.

### 3.3) `recipes/translation.py`
Declares which model fields are stored in 4 languages (creates `title_fa`, `title_en`, … columns). Any new translatable field must be registered here. The video links are NOT translated (a URL is language-independent).

### 3.4) `recipes/forms.py`
- `RecipeForm`: panel form. Per-language fields are generated from the `LANGS` and `TRANSLATED_NAMES` tuples; the 4 video URL fields use `dir="ltr"` inputs. `clean()` requires a title in at least one language.
- `CategoryForm`: category form with the 4 localized name fields.
- `SiteSettingsForm`: logo + promo video upload.

### 3.5) `recipes/views.py`
| View | Purpose |
|---|---|
| `home` | Recipe list + multi-language search + category filter + pagination (9 per page) |
| `recipe_detail` | Single recipe + 3 related recipes |
| `set_language` | Switches the whole project language via the `django_language` cookie and redirects back |
| `panel_dashboard` | Stats + recipe table + settings mini card + category manager |
| `recipe_create` / `recipe_update` / `recipe_delete` | Recipe CRUD (staff only) |
| `category_add` / `category_delete` | Category management |
| `panel_settings` | Site logo + promo video (single `SiteSettings` row) |

### 3.6) `recipes/urls.py` — Route map

| Route | Name | Purpose |
|---|---|---|
| `/` | `home` | Home page |
| `/recipe/<id>/` | `recipe_detail` | Recipe page |
| `/set-lang/<code>/?next=…` | `set_language` | Language switch |
| `/panel/` | `panel_dashboard` | Management dashboard |
| `/panel/login/` | `panel_login` | Login (defined in `config/urls.py`) |
| `/panel/logout/` | `panel_logout` | Logout (defined in `config/urls.py`) |
| `/panel/recipes/new/` | `recipe_create` | Create recipe |
| `/panel/recipes/<id>/edit/` | `recipe_update` | Edit recipe |
| `/panel/recipes/<id>/delete/` | `recipe_delete` | Delete recipe |
| `/panel/categories/add/`, `/panel/categories/<id>/delete/` | — | Categories |
| `/panel/settings/` | `panel_settings` | Logo & promo video |
| `/django-admin/` | — | Built-in Django admin |

### 3.7) `templates/base.html`
Shared layout for every page: brand + logo (`SITE_LOGO_URL`), navigation with the **Login menu** for visitors and the panel link for staff, **compact clock/date beside the language switcher**, four language buttons (`.lang-switch`), theme toggle (`#theme-toggle`), toasts, the shared **help `<dialog>`** and the footer. `<html lang>` and `dir="rtl|ltr"` switch automatically with the selected language.

### 3.8) `templates/home.html` & `templates/detail.html`
- `home.html`: hero, **promo video section** (only when a video was uploaded; the video takes the 1.618 column and the text the 1 column), search form (`?q=`), category chips (`?cat=`), card grid, pagination.
- `detail.html`: Fibonacci layout `.golden-grid` (main : side = 1.618 : 1); ingredients list via `to_lines`, numbered steps, **"Watch the video" card with one button per filled platform**, "Info" side card, `meta keywords`. Hashtags are NOT rendered to visitors — they exist only in the `<meta>` tags.

### 3.9) `templates/panel/*`
- `dashboard.html`: stat cards, recipe table, **site-settings mini card (logo preview + promo status + link)**, category form, **"?" help button**.
- `recipe_form.html`: common section (photo, category, **4 video-link inputs**, published) + 4 language tabs + SEO-hashtag hint + help button.
- `settings.html`: logo upload (with preview + format guide in the help) and promo-video upload with preview.
- `recipe_confirm_delete.html`: confirmation + help button.

Every panel page contains a hidden `<div id="help-…">` whose content the "?" button shows inside the shared dialog (`#help-dialog` in `base.html`).

### 3.10) `static/css/style.css`
- **Palette**: every color is a CSS variable in `:root` (light: cream/caramel) and `[data-theme="dark"]` (dark chocolate). To re-theme, edit only these variables.
- **Fonts**: `Nunito` for Latin, `Vazirmatn` for Persian/Arabic (loaded from Google Fonts in `base.html`).
- **Fibonacci**: `--phi: 1.618` plus `.golden-grid`, `.promo-grid`, `.golden-grid--panel` and `calc(var(--phi) * …)` spacing.
- **New blocks**: `.clock--compact`, `.video-links` / `.video-btn--<platform>`, `.video-input-grid`, `.promo` / `.promo-media`, `.help-btn` / `.help-dialog`, `.settings-mini`.
- **RTL**: the `[dir="rtl"]` section at the end of the file.

### 3.11) `static/js/app.js`
1. **Theme**: toggles `data-theme` and persists it in `localStorage` (applied pre-paint to avoid flicker).
2. **Clock/date**: `CAL_BY_LANG` maps `fa` → `persian` (Jalali), `ar` → `islamic-umalqura` (Hijri), `en`/`de` → `gregory`; updates every second; digits and month names fully localized; also localizes `.card-date[data-iso]`.
3. **Toasts**: auto-hide + close button.
4. **Confirm dialogs**: any form with `data-confirm` gets a JS confirm.
5. **Language tabs**: used by the recipe form.
6. **Help dialog**: `.help-btn[data-help-target]` copies the hidden help block into `#help-dialog` and opens it; backdrop click or "Got it" closes it.

### 3.12) `locale/`
- `django.po` is the source catalog, `django.mo` the compiled one.
- To add/change strings: write the English string (`msgid`) in templates/views using `{% trans %}` or `_()`, then add the translation to each `po` file and compile:
  - On the server (GNU gettext installed): `python manage.py compilemessages`
  - Without gettext: `pybabel compile -d locale -l fa -D django -f` (repeat per language)
- Restart the service after changing translations.

### 3.13) `install.sh`
Automated install: system packages, venv, pip requirements, migrations, collectstatic, site-settings row, default superuser creation, a systemd service (`mykitchen.service` running Gunicorn on `127.0.0.1:8005`), an Nginx config listening on **public port `8004`** (`client_max_body_size 60M` for video uploads), a UFW rule for port 8004 and printing the final URLs. Re-running it after an update applies new migrations and refreshes static files without touching your data. Both port variables live at the top of the file:
```bash
PUBLIC_PORT="8004"     # Nginx public port  -> http://SERVER_IP:8004/
GUNICORN_PORT="8005"   # Gunicorn internal  -> 127.0.0.1:8005 (never exposed)
```

### 3.14) `change_port.sh`
Changes the public port of an already-installed site in one command (`sudo ./change_port.sh 9000`): it rewrites the Nginx config, opens/closes the UFW rules, updates `PUBLIC_PORT` inside `install.sh` (so future re-runs keep the port) and reloads Nginx. The internal Gunicorn port is not touched. See section 7.1.

---

## 4) How-to guides

### Replacing the site logo
1. Log in → Management panel → "Logo & promo video settings" (`/panel/settings/`).
2. Upload a **square JPG/PNG, at least 256×256 px, max 2 MB** (the "?" button on that page shows the same guide).
3. Save — header, login page and favicon update immediately.

### Uploading the promo video
1. Same settings page → "Promo video" → MP4 or WebM, max ~50 MB.
2. Save — the golden-ratio promo section appears at the top of the home page. To remove it, tick "Clear" and save.

### Adding video links to a recipe
1. Edit a recipe → "Video links (optional)" → paste full YouTube / TikTok / Instagram / Facebook URLs.
2. Save. Visitors see one button per filled platform; empty platforms are never rendered.

### Adding a new language (e.g. French)
1. `config/settings.py` → `LANGUAGES`: add `('fr', 'Français')`.
2. `static/js/app.js` → `CAL_BY_LANG`: `'fr': 'gregory'`, `LOCALE_BY_LANG`: `'fr': 'fr-FR'`.
3. `recipes/forms.py` → `LANGS = ('fa', 'en', 'de', 'ar', 'fr')`.
4. Translations: `python manage.py makemessages -l fr` (needs gettext) or create `locale/fr/LC_MESSAGES/django.po` manually and compile it.
5. Migrations: `python manage.py makemigrations recipes && python manage.py migrate` (creates the `*_fr` columns).
6. Templates read the language list from `LANGUAGES_FULL`, so the new tab appears automatically.

### Changing the color palette
Edit only the CSS variables at the top of `static/css/style.css` (`:root` and `[data-theme="dark"]`). The whole design is a Fibonacci / golden-ratio system: spacing & radii use Fibonacci numbers (8/13/21/34/55/89), the type scale multiplies by phi (1.618), grids split 61.8% / 38.2% (`--phi-fr: 1.618fr`), and animations run 0.618s. After editing CSS, bump `ASSET_VERSION` in `config/settings.py` and refresh static files (`collectstatic`), then restart the service.

### Cards per page
`recipes/views.py` → `Paginator(recipes, 9)`.

### Site name / brand
`recipes/context_processors.py` (`SITE_NAME`).

### Updating an existing installation (applying this update on the server)
```bash
# inside the NEW extracted folder (or the existing one after copying the new files)
sudo ./install.sh
```
`install.sh` is idempotent: it runs the new migrations (`0003_…` adds the video-link columns and the settings table), refreshes `staticfiles/`, compiles translations and restarts the service. Your `db.sqlite3`, `media/` and `config/local_settings.py` are left untouched. Then run once so old static files are cleaned:
```bash
sudo systemctl restart mykitchen
```

### Changing the public port
Fastest way — one command on the server, from the project folder:
```bash
sudo ./change_port.sh 9000        # 8004 → 9000, site moves to http://SERVER_IP:9000/
```
Manual way (what the script does, and the full list of places a port lives) — see section 7.1.

### Backups
The database is a single file: `cp db.sqlite3 backup-$(date +%F).sqlite3` (stop the service briefly for a consistent copy). Photos and videos live in `media/`.

---

## 5) Content workflow (how the admin manages content)

1. Open the site — the header shows a **Login** menu for visitors; log in at `/panel/login/` with `admin` / `admin+123`.
2. Click "New recipe" → fill the language tabs (Persian required; German/English/Arabic recommended so every visitor sees their language) → photo, category → optionally paste video links → "Save".
3. The recipe appears on the home page immediately (when "Published" is checked).
4. Hashtags are comma-separated and used ONLY for `<meta name="keywords">`; visitors never see them.
5. Upload the logo and the promo video once at `/panel/settings/`.
6. Press the "?" button on any panel page if you are unsure what a field does.
7. Edit/delete from the dashboard table; deletion requires confirmation.

---

## 6) Recommended post-install hardening
1. Change the `admin` password (`python manage.py changepassword admin` or via `/django-admin/`).
2. Keep `DEBUG=False` (install.sh already sets it) and a unique `SECRET_KEY`.
3. Add your domain to `ALLOWED_HOSTS` in `config/local_settings.py`.
4. Schedule periodic backups of `db.sqlite3` and `media/`.

---

## 7) Installing on Ubuntu with install.sh

```bash
tar -xzf my-kitchen-baking.tar.gz && cd my-kitchen-baking
chmod +x install.sh
sudo ./install.sh
```

The script installs `python3-venv python3-pip nginx gettext`, creates a venv, installs packages, runs migrations, collects static files, ensures the site-settings row, creates the default superuser (`admin` / `admin+123`), installs a systemd unit (`mykitchen.service`) running Gunicorn on `127.0.0.1:8005`, configures Nginx on **public port 8004** (60 MB upload limit for videos), opens port 8004 in UFW (if active), and prints the final URLs and credentials.

Expected output:
```
Website:       http://<SERVER_IP>:8004/
Panel (login): http://<SERVER_IP>:8004/panel/login/
Django admin:  http://<SERVER_IP>:8004/django-admin/
Username: admin   Password: admin+123
```

Service management:
```bash
sudo systemctl status|restart|stop mykitchen
sudo systemctl reload nginx
sudo tail -f /var/log/mykitchen-error.log   # error log
```

### 7.1) Port configuration — every place the port lives

The site is published on **public port 8004**. Two ports are involved:

| Port | Role | Defined in |
|---|---|---|
| **8004** | Public port — Nginx listens here; visitors browse `http://SERVER_IP:8004/` | `install.sh` → `PUBLIC_PORT="8004"`, written into `/etc/nginx/sites-available/mykitchen` (`listen 8004;`) |
| **8005** | Internal port — Gunicorn binds to `127.0.0.1:8005` only; Nginx proxies to it. Never exposed to the internet, normally never changed | `install.sh` → `GUNICORN_PORT="8005"`, written into `/etc/systemd/system/mykitchen.service` (`--bind 127.0.0.1:8005`) |

To change the public port (example: 8004 → 9000):

**Option A — one command (recommended):**
```bash
cd /path/to/my-kitchen-baking
sudo ./change_port.sh 9000
```
The script updates the Nginx config, swaps the UFW rules (opens 9000, closes 8004), updates `PUBLIC_PORT` in `install.sh` and reloads Nginx. Nothing else changes — content, database and media are untouched.

**Option B — manually, file by file:**
1. `/etc/nginx/sites-available/mykitchen` — change `listen 8004;` → `listen 9000;`.
2. Firewall: `sudo ufw allow 9000/tcp && sudo ufw delete allow 8004/tcp` (if UFW is active).
3. `install.sh` in the project folder — change `PUBLIC_PORT="8004"` → `"9000"` so a future re-run of the installer keeps port 9000.
4. `sudo nginx -t && sudo systemctl reload nginx`.
5. If a cloud provider (AWS / Azure / Hetzner / ...) is in front of the server, open port 9000 in its firewall / security group too.

**Development mode (no Nginx):** the port is given directly on the command line:
```bash
python manage.py runserver 0.0.0.0:8004     # http://localhost:8004/
```

Notes:
- Ports below 1024 are privileged; port 80 requires root (install.sh already runs as root).
- Changing `GUNICORN_PORT` requires editing `/etc/systemd/system/mykitchen.service` and then `sudo systemctl daemon-reload && sudo systemctl restart mykitchen` AND the `proxy_pass` line in the Nginx config — only needed in rare conflicts; prefer changing only `PUBLIC_PORT`.

---

## 8) Troubleshooting
- **500 after changing translations**: restart the service, or re-run `runserver` in development.
- **Images / videos not loading**: the `media/` folder must sit next to the project. Uploads are served by Django (`config/urls.py`) and proxied by Nginx, so they work even when the project is under `/root`.
- **A language still shows fallback content**: that language tab of the recipe is empty — open the recipe, fill the missing tab (e.g. Deutsch), save. Fallback order is Persian → English.
- **Translations not applied**: the `.mo` file was not compiled or the service was not restarted.
- **Video upload fails**: check the 50 MB limit and Nginx `client_max_body_size 60M` (set by install.sh).
- **Style / colors not loading**: now practically impossible — WhiteNoise serves static files from Django itself. If it still happens: run `collectstatic` again (`sudo ./install.sh`), bump `ASSET_VERSION` in `config/settings.py` (browser cache), and hard-refresh with Ctrl+F5.
- **Site unreachable on port 8004**: check `sudo nginx -t`, `sudo systemctl status nginx`, and the cloud provider firewall — port 8004 must be open; re-run `sudo ./install.sh` or `sudo ./change_port.sh 8004` to restore the config.
- **Forgot the password**: `python manage.py changepassword admin`.
- **Category slug UNIQUE error**: slugs are auto-generated; leave the slug field empty and let the app build one.

---

## 9) Technical notes for developers
- Translated fields have dedicated DB columns; the original column (`title`) is kept in sync with the default language (Persian) automatically — do not edit it manually.
- Language switching uses the `django_language` cookie read by `LocaleMiddleware`; this is why *everything* (buttons, messages, alerts, dates, panel help texts) renders in the chosen language.
- Dates are built in the browser with `Intl.DateTimeFormat` using the calendar of the active language; if a browser lacks the Hijri calendar, the code falls back gracefully (try/catch in `app.js`).
- The Fibonacci / golden-ratio layout (cards, recipe page, promo video) is pure CSS — no plugins involved.
- `video_links` is a Python property, so future platforms can be added by extending one tuple in `recipes/models.py`.
- If you restrict `ALLOWED_HOSTS`, make sure the domain is present in `config/local_settings.py`.
