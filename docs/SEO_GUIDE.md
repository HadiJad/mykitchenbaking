# SEO & YouTube growth guide — My Kitchen Baking

This guide lists what the code already does and what must be done in Google,
YouTube and Cloudflare accounts. **No one can guarantee a #1 Google ranking.**
Ranking depends on original content, competition, backlinks, user signals and
ongoing work. The technical foundation below makes the site easy to crawl,
understand and index; the content and links decide where it ranks.

## 1. What is already implemented

| Item | Where |
|---|---|
| Self-referencing canonical URLs on `http://` | `templates/base.html`, `templates/detail.html` |
| Unique title / meta description per page | `templates/home.html`, `templates/detail.html` |
| Open Graph + Twitter card tags | `templates/base.html` |
| `WebSite` + `Organization` JSON-LD (YouTube/TikTok `sameAs`) | `recipes/context_processors.py` |
| `Recipe`, `HowToStep`, `VideoObject`, `BreadcrumbList` JSON-LD | `recipes/views.py` |
| `ItemList` JSON-LD on the home page | `recipes/views.py` |
| XML sitemap (recipes + home) | `/sitemap.xml` |
| **Google video sitemap** (recipes with YouTube links) | `/video-sitemap.xml` |
| Dynamic `robots.txt` with both sitemaps | `/robots.txt` |
| `noindex` on panel / admin / 404 / 500 / internal search pages | templates |
| Visible breadcrumbs + internal related recipes | `templates/detail.html` |
| Lazy-loaded card images, eager main recipe image | templates |
| Gzip + HTTP/2 (when HTTPS is used) + WhiteNoise compression | Nginx / Django |
| Four languages (EN, DE, FA, AR) | `config/settings.py`, panel |
| Google Search Console verification hook | `GOOGLE_SITE_VERIFICATION` setting |

> **HTTP notice:** the site is currently HTTP-first. Google generally prefers
> HTTPS and shows a “Not secure” warning in Chrome for HTTP pages. If ranking
> matters more than using HTTP, re-enable HTTPS — see `docs/DOMAIN_HTTP.md`
> § 5. The SEO code works with either scheme via `SITE_SCHEME`.

## 2. Google Search Console (required)

1. Open <https://search.google.com/search-console>.
2. Add a **Domain** property: `tedarts.top` (or a URL-prefix property for
   `http://mykitchenbaking.tedarts.top/`).
3. Verify ownership:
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
4. Submit both sitemaps:
   - `http://mykitchenbaking.tedarts.top/sitemap.xml`
   - `http://mykitchenbaking.tedarts.top/video-sitemap.xml`
5. Use **URL Inspection → Request indexing** for the home page and each recipe.
6. Check **Page indexing**, **Video pages** and **Core Web Vitals** every week.
7. Fix any “Video isn't on a watch page” / “Invalid video” messages that the
   Video pages report.

## 3. YouTube growth (separate from Google SEO)

Ranking inside YouTube is driven by watch time, click-through rate and
relevance — not by the website. For every video:

- Put the main keyword at the **start of the title**
  (e.g. `Chocolate Cake Recipe | Easy Step-by-Step`).
- Write a 2–3 sentence description with the recipe name, ingredients and a link
  to the matching recipe page on the website.
- Add 8–15 relevant **tags** and repeat the main keywords in the first lines of
  the description.
- Use a custom **thumbnail** with the finished dessert and short text.
- Add **chapters** (`00:00 Intro`, `00:30 Ingredients`, …).
- Put videos in **playlists** (Cakes, Pastries, Food).
- Add the website link `http://mykitchenbaking.tedarts.top` in the channel
  description and in every video description.
- Upload consistently (for example one recipe per week) and reply to comments.
- Add **end screens** and **cards** linking to related videos.
- Link each YouTube video to the same recipe page (`video_youtube` field in the
  panel). The site then emits `VideoObject` JSON-LD and lists it in
  `/video-sitemap.xml`, which helps Google index the video.

## 4. Content checklist for Google

- Every recipe needs a unique title, description, ingredients and steps — do not
  copy text from other sites.
- Use original photos; give files descriptive names (`chocolate-cake.jpg`, not
  `IMG_1234.jpg`).
- Keep the recipe page focused: one recipe, one H1, clear ingredients and steps.
- Fill all four languages in the panel so each audience sees natural content
  (Persian is the fallback).
- Publish new recipes regularly; update old ones with better photos/text.
- Earn backlinks: share recipes on Pinterest, Instagram, food communities and
  ask bloggers to link to the recipe.
- Add an author/about page with real contact details for E-E-A-T trust.

## 5. Cloudflare settings for the HTTP setup

In the Cloudflare dashboard for `tedarts.top`:

- **SSL/TLS → Edge Certificates → Always Use HTTPS:** **OFF** (otherwise
  Cloudflare redirects every visitor to HTTPS before Nginx sees the request).
- **SSL/TLS → Overview:** `Off` or `Flexible` while the origin is HTTP.
- **Speed → Optimization:** enable **Brotli** and **Early Hints**.
- **Caching:** keep HTML on *DYNAMIC* (Cloudflare default) and cache
  `/static/*` and `/media/*` aggressively.
- If you later restore HTTPS, use `Full (strict)` + HSTS.

## 6. Useful URLs

- Site: <http://mykitchenbaking.tedarts.top/>
- Sitemap: <http://mykitchenbaking.tedarts.top/sitemap.xml>
- Video sitemap: <http://mykitchenbaking.tedarts.top/video-sitemap.xml>
- Robots: <http://mykitchenbaking.tedarts.top/robots.txt>
- Google Search Console: <https://search.google.com/search-console>
- Google Rich Results Test: <https://search.google.com/test/rich-results>
- Bing Webmaster Tools: <https://www.bing.com/webmasters>
