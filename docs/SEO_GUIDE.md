# SEO & YouTube growth guide — My Kitchen Baking

This guide explains what is already implemented on the site and what still
needs to be done in Google / YouTube accounts. **No one can guarantee a #1
Google ranking** — ranking depends on content quality, competition, links and
ongoing work. The technical foundation below gives search engines everything
they need to crawl, understand and index the site correctly.

## 1. What is already done

| Item | Where |
|---|---|
| HTTPS with trusted Let's Encrypt certificate | Nginx + Cloudflare |
| HTTP → HTTPS 301 redirect | Nginx |
| HSTS + security headers | Nginx |
| Gzip compression + HTTP/2 | Nginx |
| Self-referencing canonical URLs | `templates/base.html` |
| Meta description + keywords per page | `templates/home.html`, `templates/detail.html` |
| Open Graph / Twitter cards | `templates/base.html` |
| `WebSite` + `Organization` JSON-LD (with YouTube/TikTok `sameAs`) | `recipes/context_processors.py` |
| `Recipe`, `HowToStep`, `VideoObject`, `BreadcrumbList` JSON-LD | `recipes/views.py` |
| `ItemList` JSON-LD on the home page | `recipes/views.py` |
| XML sitemap | `/sitemap.xml` |
| Dynamic robots.txt | `/robots.txt` |
| `noindex` on panel/admin pages | `templates/base.html` |
| Google Search Console verification hook | `GOOGLE_SITE_VERIFICATION` setting |

## 2. Google Search Console (required)

1. Open <https://search.google.com/search-console>.
2. Add a **Domain** property: `tedarts.top` (or a URL-prefix property for
   `https://mykitchenbaking.tedarts.top/`).
3. Verify the ownership:
   - **Domain property:** add the TXT record Cloudflare gives you.
   - **URL-prefix property:** copy the `google-site-verification` token and set
     it on the server, then restart the app:
     ```bash
     sudo systemctl edit mykitchen
     # add under [Service]:
     # Environment=GOOGLE_SITE_VERIFICATION=your-token-here
     sudo systemctl restart mykitchen
     ```
     The `<meta name="google-site-verification">` tag is rendered automatically.
4. Submit the sitemap:
   `https://mykitchenbaking.tedarts.top/sitemap.xml`
5. Use **URL Inspection → Request indexing** for the home page and each recipe.
6. Check **Page indexing** and **Core Web Vitals** every week.

## 3. YouTube growth

Ranking inside YouTube is separate from Google SEO. For every video:

- Put the main keyword at the **start of the title** (e.g.
  `Chocolate Cake Recipe | Easy Step-by-Step`).
- Write a 2–3 sentence description with the recipe name, ingredients and a link
  to the matching recipe page on the website.
- Add 8–15 relevant **tags** and the same keywords in the first lines of the
  description.
- Use a custom **thumbnail** with the finished dessert and short text.
- Add **chapters** (`00:00 Intro`, `00:30 Ingredients`, …).
- Put videos in **playlists** (Cakes, Pastries, Food).
- Add the website link and `https://mykitchenbaking.tedarts.top` in the channel
  description and video descriptions.
- Upload consistently (for example one recipe per week) and reply to comments.
- Add **end screens** and **cards** linking to related videos.

The site already links to the channel in the footer and declares the channel in
`Organization.sameAs` structured data.

## 4. Content checklist for Google

- Every recipe needs a unique title, description, ingredients and steps — do not
  copy text from other sites.
- Use original photos; give files descriptive names (`chocolate-cake.jpg`, not
  `IMG_1234.jpg`).
- Keep the recipe page focused: one recipe, one H1, clear ingredients and steps.
- Add internal links between related recipes (the site already shows related
  recipes automatically).
- Publish new recipes regularly; update old ones with better photos/text.
- Earn backlinks: share recipes on Pinterest, Instagram, food communities and
  ask bloggers to link to the recipe.
- Make sure the four languages are filled in the panel so each audience sees
  natural content (Persian is the fallback).

## 5. Cloudflare settings to check

In the Cloudflare dashboard for `tedarts.top`:

- **SSL/TLS → Overview:** `Full (strict)` is now possible because the origin has
  a trusted Let's Encrypt certificate.
- **SSL/TLS → Edge Certificates:** enable **Always Use HTTPS** and **HSTS**
  (the origin already sends HSTS).
- **Speed → Optimization:** enable **Brotli** and **Early Hints**.
- **Caching:** keep HTML on *DYNAMIC* (Cloudflare default) and cache
  `/static/*` and `/media/*` aggressively.
- **Security → Bots:** review the managed `robots.txt` if you want Google to see
  only your own rules. The origin `robots.txt` and sitemap line are still
  appended, so Google can find the sitemap.

## 6. Useful URLs

- Site: <https://mykitchenbaking.tedarts.top/>
- Sitemap: <https://mykitchenbaking.tedarts.top/sitemap.xml>
- Robots: <https://mykitchenbaking.tedarts.top/robots.txt>
- Google Search Console: <https://search.google.com/search-console>
- Bing Webmaster Tools: <https://www.bing.com/webmasters>
