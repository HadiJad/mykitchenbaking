"""
recipes/context_processors.py
Adds site-wide values to every template context:

- SITE_NAME      : brand shown in header / footer / titles
- SITE_LOGO_URL  : URL of the logo uploaded in the panel (or '' to
                   let the template fall back to the built-in icon)
- SITE_SETTINGS  : the SiteSettings row (promo video, ...)
- LANGUAGES_FULL : the 4 site languages for the switcher
"""
from django.conf import settings
from django.utils.translation import get_language

from .seo import json_ld, public_base_url, public_scheme


SITE_NAME = 'My Kitchen Baking'
SITE_YOUTUBE = 'https://www.youtube.com/@MyKitchen.Baking'
SITE_TIKTOK = 'https://www.tiktok.com/@sweet_kitchen._'

# Header language menu: (code, label, flag ISO) in the required display order.
LANGUAGE_MENU = [
    ('en', 'English', 'gb'),
    ('de', 'Deutsch', 'de'),
    ('ar', 'العربية', 'sa'),
    ('fa', 'فارسی', 'ir'),
]


def site_info(request):
    logo_url = ''
    site_settings = None

    # Import here to avoid circular imports at startup.
    from .models import SiteSettings

    try:
        site_settings = SiteSettings.load()
        if site_settings.logo:
            logo_url = site_settings.logo.url
    except Exception:
        # DB not ready yet (e.g. first migrate) - just skip the logo.
        logo_url = ''
        site_settings = None

    # Site-wide structured data (WebSite + Organization). Per-page JSON-LD
    # (e.g. a Recipe) is added by the views/templates on top of this.
    site_base = public_base_url(request) if request else ''
    site_url = f'{site_base}/' if site_base else '/'
    logo_absolute = f'{site_base}{logo_url}' if (site_base and logo_url) else ''
    website_ld = {
        '@type': 'WebSite',
        '@id': f'{site_url}#website',
        'url': site_url,
        'name': SITE_NAME,
        'inLanguage': get_language() or settings.LANGUAGE_CODE,
        'potentialAction': {
            '@type': 'SearchAction',
            'target': f'{site_url}?q={{search_term_string}}',
            'query-input': 'required name=search_term_string',
        },
    }
    organization_ld = {
        '@type': 'Organization',
        '@id': f'{site_url}#organization',
        'name': SITE_NAME,
        'url': site_url,
        'sameAs': [SITE_YOUTUBE, SITE_TIKTOK],
    }
    if logo_absolute:
        organization_ld['logo'] = {'@type': 'ImageObject', 'url': logo_absolute}
    site_json_ld = json_ld({
        '@context': 'https://schema.org',
        '@graph': [website_ld, organization_ld],
    })

    return {
        'SITE_NAME': SITE_NAME,
        'SITE_YOUTUBE': SITE_YOUTUBE,
        'SITE_TIKTOK': SITE_TIKTOK,
        'SITE_LOGO_URL': logo_url,
        'SITE_SETTINGS': site_settings,
        'SITE_URL': site_url,
        'SITE_SCHEME': public_scheme(),
        'SITE_JSON_LD': site_json_ld,
        'GOOGLE_SITE_VERIFICATION': getattr(settings, 'GOOGLE_SITE_VERIFICATION', ''),
        'LANGUAGES_FULL': settings.LANGUAGES,
        'LANGUAGE_MENU': LANGUAGE_MENU,
        'ASSET_VERSION': getattr(settings, 'ASSET_VERSION', '1'),
    }
