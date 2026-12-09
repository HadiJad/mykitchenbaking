# My Kitchen Baking — Recipe website (Django)

**Live site:** http://mykitchenbaking.tedarts.top

> The site is **HTTP-first**: Nginx does not redirect to HTTPS and canonical /
> sitemap URLs use `http://`. To make HTTP reachable through Cloudflare, turn
> off **Always Use HTTPS** in the Cloudflare dashboard. Full steps and how to
> restore HTTPS later: `docs/DOMAIN_HTTP.md`.

A multilingual recipe website (cakes, pastries & food) with photos, ingredients,
preparation steps, social video links (YouTube / TikTok / Instagram / Facebook),
a promo video section and SEO hashtags — plus a friendly management panel.

**Languages:** English · Deutsch · فارسی · العربية  (RTL supported)
**Calendars:** Persian (Jalali) · Gregorian · Hijri (Umm al-Qura) — auto per language
**Theme:** Dark / Light mode on every page, one click
**Panel:** add / edit / delete recipes, photos and video links at `/panel/`,
upload the site logo and the promo video at `/panel/settings/`,
a "?" help button on every panel page explains what to do
**SEO:** hashtags are used only for `<meta name="keywords">` — visitors never see them
**Docs:** `docs/DOCUMENTATION_FA.md` (فارسی) · `docs/DOCUMENTATION_EN.md` (English) ·
`docs/SEO_GUIDE.md` (SEO & YouTube checklist) · `docs/DOMAIN_HTTP.md` (domain + HTTP setup)

## Quick install on Ubuntu

```bash
tar -xzf my-kitchen-baking.tar.gz && cd my-kitchen-baking
chmod +x install.sh
sudo ./install.sh
```

The installer prints the final URLs. **The site runs on public port 8004** (Gunicorn is internal on 127.0.0.1:8005). Default panel login:

| URL | Credentials |
|---|---|
| `http://SERVER_IP:8004/panel/login/` | `admin` / `admin+123` |
| `http://SERVER_IP:8004/django-admin/` | `admin` / `admin+123` |

> If the site is behind a cloud provider, open port **8004** in its firewall / security group too.

## Changing the port later

```bash
sudo ./change_port.sh 9000     # site moves to http://SERVER_IP:9000/
```

The script rewrites the Nginx config, swaps the UFW rules, updates `PUBLIC_PORT` inside `install.sh` and reloads Nginx. Full port reference (every file the port lives in): `docs/DOCUMENTATION_EN.md` § 7.1 / `docs/DOCUMENTATION_FA.md` § ۷٫۱.

## Updating an existing installation

Extract the new archive, copy your old `media/` folder and `config/local_settings.py`
into the new folder (or simply run `install.sh` again inside the updated folder) and run:

```bash
sudo ./install.sh
```

It applies the new database migrations, refreshes static files and restarts the
service — your content, images and settings are kept.

## Local development

```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 0.0.0.0:8004     # http://localhost:8004/
```
