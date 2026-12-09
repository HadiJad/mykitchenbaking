# Domain + HTTP deployment

This is the setup for **http://mykitchenbaking.tedarts.top**.

The project is **HTTP-first**: Nginx never redirects plain HTTP to HTTPS, Django
builds `http://` canonical URLs / sitemap entries, and no HSTS header is sent.
HTTP is the public address of the site.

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
sudo nginx -t && sudo systemctl reload nginx
```

The shipped config listens on **port 80** and proxies to Gunicorn. It does **not**
redirect to HTTPS.

> The file also contains an **optional** 443 listener. It is there only so a
> Cloudflare zone that is still in `Full` / `Full (strict)` mode does not break.
> Once Cloudflare is set to HTTP (step 3), you may delete the second
> `server { ... }` block to remove HTTPS from the origin completely.

## 3. Cloudflare: make HTTP actually public

Cloudflare currently redirects visitors to HTTPS **at its edge**, before the
request ever reaches Nginx. Change these settings in the Cloudflare dashboard
for the `tedarts.top` zone:

1. **SSL/TLS → Edge Certificates → Always Use HTTPS:** **OFF**
2. **SSL/TLS → Overview:** choose **Off** (or **Flexible** if Cloudflare forces
   a mode). The origin is HTTP-only now.
3. Optional: **SSL/TLS → Edge Certificates → HSTS:** disable / remove.
4. Keep the DNS record **Proxied** (orange cloud) if you want Cloudflare
   caching and protection.

Without step 3, `http://mykitchenbaking.tedarts.top/` will keep returning
`301` to `https://` even though the server itself accepts HTTP.

### Important HSTS warning

The old HTTPS setup sent this header:

```
Strict-Transport-Security: max-age=31536000; includeSubDomains; preload
```

Browsers that already received it will keep forcing HTTPS for up to one year,
and the `preload` flag can keep the domain in the browser HSTS preload list.
Removing the header stops future HSTS, but it cannot clear a browser's stored
HSTS entry. If you need HTTP for every visitor immediately, use a domain /
subdomain that was never opened over HTTPS, or submit a removal request at
<https://hstspreload.org/removal/> (takes weeks/months to propagate).

## 4. Verify

```bash
curl -I http://mykitchenbaking.tedarts.top/            # expect 200, not 301
curl -s http://mykitchenbaking.tedarts.top/robots.txt  # Sitemap lines use http
curl -s http://mykitchenbaking.tedarts.top/sitemap.xml | head
curl -s http://mykitchenbaking.tedarts.top/video-sitemap.xml | head
```

## 5. Re-enabling HTTPS later

If you decide to restore HTTPS (recommended for Google trust and security):

1. Restore `SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')` in
   `config/settings.py` and set `SITE_SCHEME=https`.
2. Obtain the certificate again:
   ```bash
   sudo certbot certonly --webroot -w /var/www/html \
     -d mykitchenbaking.tedarts.top \
     --non-interactive --agree-tos --register-unsafely-without-email \
     --deploy-hook 'systemctl reload nginx'
   ```
3. In Cloudflare set **SSL/TLS → Overview** to `Full (strict)` and enable
   **Always Use HTTPS** + **HSTS**.
4. Put the `301 http → https` redirect back in the Nginx port-80 block.
