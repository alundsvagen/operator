#!/usr/bin/env python3
"""Builds the two podcast pages (each in the nav):

  finance-podcast.html   The Finance Podcast: Stockholm Growth & Fintech
  sme-podcast.html       The SME Podcast: The Belonging Economy
  media.html             old address: sends visitors to the right page

Each tab has the show's media kit numbers, its guest list and its articles.
Data comes from _tools/data/guests.json and _tools/data/articles.json.
Run from the repo root:   python3 _tools/build_media.py   (then build_chrome.py)
"""
from site_chrome import ROOT, SITE, E, head, header, tail
from build_guest_lists import (SHOWS, ARTICLES, ASHOW, MEM, SUGGEST, STATS_DATE, guest_list, numbers, sec,
                               art_img, art_date)

TABS = [
    # (tab id, tab label, show slug, article code, media kit page, line)
    ('finance', 'The Finance Podcast', 'stockholm-growth-fintech', 'sgf', '/stockholm-growth-fintech-newsletter.html',
     'Stockholm Growth & Fintech: fintech growth, regulation and go-to-market for Nordic finance, with the founders and executives building it.'),
    ('sme', 'The SME Podcast', 'belonging-economy', 'be', '/belonging-economy-podcast.html',
     'The Belonging Economy: growth, community and the journeys of small and medium-sized businesses after AI, recorded in Stockholm.'),
]


def panel(tid, label, slug, code, kit, line, first):
    show = SHOWS[slug]
    rows = [(g, slug) for g in show['guests']]
    nums = [tuple(x) for x in show.get('stats', [])]
    arts = ''.join(f'''<a class="n-hover n-art" href="{E(a["url"])}" target="_blank" rel="noopener">{art_img(a)}
        <h3 class="n-h3" style="margin-top:10px">{E(a["title"])}</h3>
        <p class="n-dek" style="font-size:15px;margin-top:4px">{E(a["dek"])}</p>
        <p class="n-meta" style="margin-top:6px">{art_date(a)}</p></a>''' for a in ARTICLES if a['show'] == code)
    return f'''  <section class="n-panel" id="{tid}">
    <p class="n-kicker">{E(ASHOW[code])}</p>
    <h1 class="n-h1" style="margin-top:6px;font-size:clamp(34px,4.4vw,56px)">{E(label)}</h1>
    <p class="n-dek" style="margin-top:10px;max-width:760px">{E(line)}</p>
    <div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:18px">
      <a class="n-btn" href="{E(show["listen_url"])}" target="_blank" rel="noopener">Listen on Substack</a>
      <a class="n-btn line" href="{kit}">Full media kit</a>
      <a class="n-btn line" href="{SUGGEST}" target="_blank" rel="noopener">Suggest a guest</a>
    </div>

    {sec('Media kit', kit, 'Who reads it')}
    {numbers(nums)}
    <p class="n-cap" style="margin-top:8px">Counted from the Substack subscriber export, {E(STATS_DATE)}.</p>

    {sec('The Guest List', f'/guests/{slug}.html', 'Guest list page')}
    {guest_list(rows, show_label=False)}

    <div id="articles">{sec('Articles', show["listen_url"], 'All on Substack')}</div>
    <div class="n-rail-grid">{arts}</div>
  </section>'''


PAGES = {'finance': 'finance-podcast.html', 'sme': 'sme-podcast.html'}
STUB = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Podcasts | Operator Network</title>
<meta name="robots" content="noindex, follow">
<link rel="canonical" href="https://theoperatornetwork.se/finance-podcast.html">
<meta http-equiv="refresh" content="0; url=finance-podcast.html">
<script>location.replace(location.hash === '#sme' ? 'sme-podcast.html' : 'finance-podcast.html');</script>
</head>
<body><p>The podcasts have moved: <a href="finance-podcast.html">The Finance Podcast</a> and <a href="sme-podcast.html">The SME Podcast</a>.</p></body>
</html>
"""


def build():
    for t in TABS:
        tid, label, slug, code, kit, line = t
        path = '/' + PAGES[tid]
        title = {'finance': 'The Finance Podcast: A Nordic Fintech Podcast from Stockholm | Operator Network', 'sme': 'The SME Podcast: Growth and Community for Nordic SMEs | Operator Network'}.get(tid, f'{label}: {ASHOW[code]} | Operator Network')
        desc = f'{line} Media kit, guest list and articles.'
        ld = {"@context": "https://schema.org", "@type": "PodcastSeries", "name": ASHOW[code], "alternateName": label,
              "url": SITE + path, "sameAs": SHOWS[slug]['listen_url'], "description": line}
        page = head(title, desc, path, ld, directory=False) + header(path) + f'''
<main id="main" class="n-page">
<div class="n-wrap" style="padding-bottom:48px">
{panel(*t, first=True)}
  <div class="n-note">
    <div><p class="n-h3">Want a seat at the table?</p>
    <p class="n-dek" style="margin-top:4px">Join Stockholm\u2019s B2B operators, founders and executives.</p></div>
    <a class="n-btn" href="{MEM}" target="_blank" rel="noopener">Join the membership</a>
  </div>
</div>
</main>
''' + tail(directory=False)
        (ROOT / PAGES[tid]).write_text(page, encoding='utf-8')
    (ROOT / 'media.html').write_text(STUB, encoding='utf-8')
    print('built finance-podcast.html, sme-podcast.html and the media.html redirect')


if __name__ == '__main__':
    build()
