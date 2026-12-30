"""Shared <head>, header and footer for generated Operator Network pages
(the fintech directory and the guest lists).

The header, footer and page script are taken from index.html, so every
generated page stays identical to the homepage. The directory's own layout
lives in /dir/*.css (moved over from alexandrastudio.se); /dir/theme.css
re-skins it in Operator Network type and colour.

Used by build_database.py and build_guest_lists.py.
"""
import html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://theoperatornetwork.se'
STUDIO = 'https://alexandrastudio.se'
E = html.escape

INDEX = (ROOT / 'index.html').read_text(encoding='utf-8')

# Pages that live on this site. Any other root-relative link a builder writes
# (it was written for alexandrastudio.se) is pointed back at Alexandra Studio.
LOCAL = ('/trending.html', '/fintech-company/', '/fintech-companies/', '/fintech-awards.html',
         '/guests/', '/data/', '/dir/', '/#', '/"')


def _rootify(block):
    """Relative links in index.html -> root-relative so they work in sub-folders."""
    return re.sub(r'href="(?!https?:|/|#|mailto:)([^"]+)"', r'href="/\1"', block)


HEADER = _rootify(re.search(r'<header class="mast">.*?</header>', INDEX, re.S).group(0))
FOOTER = _rootify(re.search(r'<footer.*?</footer>', INDEX, re.S).group(0))
FAVICON = re.search(r'<link rel="icon"[^>]+>', INDEX).group(0)
PAGE_SCRIPT = re.search(r'<script>\s*document\.addEventListener\(.DOMContentLoaded.*?</script>', INDEX, re.S).group(0)
OG_DEFAULT = 'https://res.cloudinary.com/dxhph3qls/image/upload/v1782738044/Frame_18_plhrwm.png'


def _is_local(path):
    """True when a root-relative path is a page or folder of this site."""
    if path.startswith(LOCAL) or path == '/':
        return True
    first = path.lstrip('/').split('#')[0].split('?')[0].split('/')[0]
    return bool(first) and (ROOT / first).exists()


def localize(page):
    """Point links to pages that stayed on Alexandra Studio at alexandrastudio.se."""
    def fix(m):
        path = m.group(2)
        return m.group(0) if _is_local(path) else f'{m.group(1)}{STUDIO}{path}"'
    return re.sub(r'(href=")(/[^"]*)"', fix, page)


def header(current=None):
    h = HEADER
    if current:
        h = h.replace(f'<a href="{current}">', f'<a href="{current}" aria-current="page">', 1)
    return h


def _asset(p):
    """Builders ask for '/database.css' etc.; those files live in /dir/ here."""
    return '/dir' + p if p.startswith('/') and p.count('/') == 1 else p


def head(title, desc, path, ld, css=(), og_image=OG_DEFAULT, preconnect=(), directory=True):
    """directory=False: a plain Operator page (Tailwind + site.css only), no /dir/ styles."""
    title = title.replace('| Alexandra Studio', '| Operator Network')
    canonical = SITE + path
    sheets = (('/home.css',) + tuple(css) + ('/theme.css',)) if directory else tuple(css)
    links = '\n'.join(f'<link rel="stylesheet" href="{_asset(c)}">' for c in sheets)
    body_class = 'bg-white text-neutral-900' + (' dir-page' if directory else '')
    pre = '\n'.join(f'<link rel="preconnect" href="{p}">' for p in preconnect)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<script>document.documentElement.classList.add('js')</script>
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="author" content="Alexandra Grisanti">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{canonical}">
{FAVICON}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Operator Network">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{og_image}">
<meta property="og:locale" content="en_SE">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(title)}">
<meta name="twitter:description" content="{E(desc)}">
<meta name="twitter:image" content="{og_image}">
<script type="application/ld+json">
{json.dumps(ld, indent=2, ensure_ascii=False)}
</script>
<script src="https://cdn.tailwindcss.com"></script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link href="https://fonts.googleapis.com/css2?family=Libre+Franklin:wght@400;500;600;700&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;0,8..60,700;1,8..60,400&family=UnifrakturMaguntia&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/news.css">
<script defer src="/analytics.js"></script>
{pre}
{links}
<link rel="stylesheet" href="/site.css">
<link rel="stylesheet" href="/nav.css">
</head>
<body class="{body_class}">

'''


def tail(scripts=(), directory=True):
    fix = _asset if directory else (lambda x: x)
    s = '\n'.join(f'<script src="{fix(x)}" defer></script>' for x in (('/home.js',) if directory else ()) + tuple(scripts))
    return f'''
{FOOTER}

{s}
{PAGE_SCRIPT}

</body>
</html>
'''
