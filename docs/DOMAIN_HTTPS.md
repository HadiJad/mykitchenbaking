# Domain + HTTPS deployment

This is the exact setup used for **https://mykitchenbaking.tedarts.top**.

## 1. DNS (Cloudflare)

| Type | Name | Content | Proxy |
|---|---|---|---|
| A | `mykitchenbaking` | `68.168.218.160` | Proxied (orange cloud) |

## 2. Nginx origin

The site itself runs with Gunicorn on `127.0.0.1:8005` (see `install.sh`).
Add the public domain listener:

```bash
sudo cp deploy/nginx-mykitchen-domain.conf /etc/nginx/sites-available/mykitchen-domain
sudo ln -sf /etc/nginx/sites-available/mykitchen-domain /etc/nginx/sites-enabled/mykitchen-domain
```

Do not enable this file before the certificate exists (see step 3), otherwise
`nginx -t` fails because the certificate paths are missing.

## 3. Trusted Let's Encrypt certificate

```bash
sudo apt-get install -y certbot
sudo mkdir -p /var/www/html/.well-known/acme-challenge
sudo certbot certonly --webroot -w /var/www/html \
  -d mykitchenbaking.tedarts.top \
  --non-interactive --agree-tos --register-unsafely-without-email \
  --deploy-hook 'systemctl reload nginx'
```

Certbot installs a systemd timer, so the certificate renews automatically.
Test it with:

```bash
sudo certbot renew --dry-run
```

## 4. Enable and reload

```bash
sudo nginx -t && sudo systemctl reload nginx
```

The HTTP listener returns `301` to HTTPS, and the HTTPS listener sends HSTS.

## 5. Cloudflare settings

- **SSL/TLS → Overview:** `Full (strict)` — the origin now has a trusted
  Let's Encrypt certificate.
- **SSL/TLS → Edge Certificates:** enable **Always Use HTTPS**.
- **Speed → Optimization:** enable **Brotli**.
- Keep the proxy status **Proxied** (orange cloud).

## 6. Verify

```bash
curl -I https://mykitchenbaking.tedarts.top/
curl -I http://mykitchenbaking.tedarts.top/          # expect 301
curl -s https://mykitchenbaking.tedarts.top/sitemap.xml | head
```

If the domain changes, update `server_name` in both server blocks, the
certificate paths and the certbot `-d` value.
