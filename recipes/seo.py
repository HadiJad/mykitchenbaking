"""
recipes/seo.py
====================================================
Small helpers shared by the views and the context processor to build
clean, valid SEO data (JSON-LD, sitemaps, video embeds).
====================================================
"""
import json
from urllib.parse import parse_qs, urlparse

from django.conf import settings


def public_scheme():
    """Public URL scheme used everywhere (http unless overridden)."""
    return getattr(settings, 'SITE_SCHEME', 'http')


def public_base_url(request=None):
    """Build the canonical origin, e.g. http://example.com (no trailing slash).

    The scheme always comes from SITE_SCHEME so an upstream proxy that sends
    X-Forwarded-Proto=https cannot silently turn HTTP pages into HTTPS ones.
    """
    host = request.get_host() if request is not None else ''
    scheme = public_scheme()
    return f'{scheme}://{host}' if host else scheme


def text_lines(value):
    """Split a multiline text into a clean list of non-empty lines."""
    if not value:
        return []
    return [
        line.strip()
        for line in str(value).replace('\r', '\n').split('\n')
        if line.strip()
    ]


def json_ld(data):
    """Serialize a dict for an inline application/ld+json script safely.

    Escaping "<" prevents user content from closing the <script> element.
    """
    return json.dumps(data, ensure_ascii=False).replace('<', '\\u003C')


def youtube_embed(url):
    """Turn a normal YouTube watch/shorts URL into an embed URL."""
    url = (url or '').strip()
    if not url:
        return ''
    try:
        parsed = urlparse(url)
        host = (parsed.hostname or '').lower()
        video_id = ''
        if host == 'youtu.be':
            video_id = parsed.path.strip('/').split('/')[0]
        elif host.endswith('youtube.com'):
            if parsed.path.startswith(('/shorts/', '/embed/', '/live/')):
                parts = [p for p in parsed.path.split('/') if p]
                video_id = parts[1] if len(parts) > 1 else ''
            else:
                video_id = parse_qs(parsed.query).get('v', [''])[0]
        if video_id:
            return f'https://www.youtube.com/embed/{video_id}'
    except ValueError:
        pass
    return url
