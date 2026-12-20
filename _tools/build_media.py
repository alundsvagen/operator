#!/usr/bin/env python3
"""Builds media.html: the Operator Network's podcasts, newsletters and guest lists.

Run from the repo root:   python3 _tools/build_media.py
Tiles and photos are the lists below; the tile styles live in site.css.
"""
import datetime, json
from site_chrome import ROOT, SITE, E, head, header, tail

ARTICLES = sorted(json.loads((ROOT / '_tools' / 'data' / 'articles.json').read_text(encoding='utf-8')), key=lambda a: a['date'], reverse=True)
ASHOW = {'sgf': 'Stockholm Growth & Fintech', 'be': 'The Belonging Economy'}


def articles_html():
    out = []
    for code, name in ASHOW.items():
        cards = ''
        for a in [x for x in ARTICLES if x['show'] == code]:
            d = datetime.date.fromisoformat(a['date'])
            img = (f'<img class="n-img" src="{E(a["image"])}" alt="" loading="lazy" decoding="async">' if a.get('image')
                   else f'<div class="n-noimg"><span>{E(name)}</span></div>')
            cards += (f'<a class="n-hover n-art" href="{E(a["url"])}" target="_blank" rel="noopener">{img}'
                      f'<h3 class="n-h3" style="margin-top:10px">{E(a["title"])}</h3>'
                      f'<p class="n-dek" style="font-size:15px;margin-top:4px">{E(a["dek"])}</p>'
                      f'<p class="n-meta" style="margin-top:6px">{d.day} {d:%B %Y}</p></a>')
        out.append(f'<div class="n-sec"><h2>{E(name)}</h2><span class="n-meta">{sum(1 for x in ARTICLES if x["show"] == code)} articles</span></div>'
                   f'<div class="n-rail-grid">{cards}</div>')
    return '\n'.join(out)


MEM = 'https://form.fillout.com/t/8Kw4Rm7shNus'
CL = 'https://res.cloudinary.com/dxhph3qls/image/upload/'
ARR = ('<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" '
       'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="5" y1="12" x2="19" y2="12"/>'
       '<polyline points="12 5 19 12 12 19"/></svg>')

# (link, image, alt, kicker, title, blurb, external)
TILES = [
    ('/belonging-economy-podcast.html', '/img/stage-speaker.webp', 'The host speaking on stage with a microphone',
     'Podcast', 'The Belonging Economy', 'Growth, community and SME journeys after AI, recorded in Stockholm.', False),
    ('/stockholm-growth-fintech-newsletter.html', '/img/magazine-feature.webp', 'A printed magazine feature open on a table',
     'Newsletter &amp; podcast', 'Stockholm Growth and Fintech', 'Fintech growth, regulation and go-to-market for Nordic finance.', False),
    ('/guests/', '/img/stage-panel.webp', 'Two guests in conversation on stage',
     'The podcasts', 'The Guest List', 'Everyone who has taken a seat at the table, newest first.', False),
    ('https://belongingeconomy.substack.com/', '/img/room-listening.webp', 'Guests listening during a talk',
     'Listen', 'The Belonging Economy on Substack', 'Every episode and article, free to subscribe.', True),
    ('https://stockholmgrowthfintech.substack.com/', '/img/gathering-2.webp', 'A speaker at the front of a gathering',
     'Read', 'Stockholm Growth and Fintech on Substack', 'Speaker calls, event invitations and the latest episodes.', True),
    ('/trending.html', '/img/build-day-2.webp', 'Builders and mentors talking at the Build Day',
     'Directory', 'The Company Directory', '4,401 European fintech companies, searchable by sector and country.', False),
]

WALL = [
    ('/img/stage-speaker.webp', 'The host on stage'),
    (CL + 'v1782738045/Frame_24_re4rdo.png', 'Guests seated at an Operator Network panel discussion'),
    ('/img/room-talk.webp', 'A speaker addressing a seated audience'),
    ('/img/gathering-3.webp', 'Guests listening at a gathering'),
    (CL + 'v1782738044/Frame_18_plhrwm.png', 'A curated roundtable discussion at an Operator Network breakfast'),
    ('/img/build-day-6.webp', 'A builder presenting at the Build Day'),
    ('/img/room-crowd.webp', 'A full room of guests mingling'),
    (CL + 'v1782737741/Frame_3_2_jxw3c1.png', 'A founder presenting a product to a small group'),
    ('/img/dinner-guests.webp', 'Guests at a dinner table'),
    ('/img/gathering-1.webp', 'Guests talking at an Operator Network gathering'),
    ('/img/build-day-5.webp', 'Teams presenting prototypes to the jury'),
    (CL + 'v1782738044/Frame_20_xu6ebv.png', 'Close-up of executives in conversation at an Operator Network event'),
]


def tile(i, t):
    href, src, alt, kick, title, blurb, ext = t
    e = ' target="_blank" rel="noopener"' if ext else ''
    return f'''    <a href="{href}"{e} class="reveal tile group" style="--delay:{(i % 3) * .06:.2f}s">
      <img src="{src}" alt="{E(alt)}" loading="{'eager' if i < 3 else 'lazy'}" decoding="async">
      <span class="tile-shade" aria-hidden="true"></span>
      <span class="tile-text">
        <span class="tile-kicker">{kick}</span>
        <span class="tile-title">{title}</span>
        <span class="tile-blurb">{blurb}</span>
        <span class="tile-go">{'Open' if ext else 'Explore'} {ARR}</span>
      </span>
    </a>'''


def build():
    path = '/media.html'
    title = 'Media: Podcasts, Newsletters and Guests | Operator Network'
    desc = ('The Operator Network media: The Belonging Economy podcast, the Stockholm Growth and Fintech newsletter and '
            'podcast, the guest lists and the company directory.')
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Operator Network media",
          "url": SITE + path, "description": desc,
          "hasPart": [{"@type": "WebPage", "name": t[4].replace('&amp;', '&'),
                       "url": t[0] if t[0].startswith('http') else SITE + t[0]} for t in TILES]}
    tiles = '\n'.join(tile(i, t) for i, t in enumerate(TILES))
    wall = '\n'.join(f'    <img class="reveal" src="{s}" alt="{E(a)}" loading="lazy" decoding="async">' for s, a in WALL)
    page = head(title, desc, path, ld, directory=False) + header('/media.html') + f'''
<main id="main">
<section class="max-w-7xl mx-auto px-6 pt-14 pb-10">
  <div class="reveal flex flex-wrap gap-3 mb-8">
    <span class="badge">Media</span>
    <span class="badge badge-quiet">Podcasts · Newsletters · Guests</span>
  </div>
  <h1 class="reveal wordmark hero-wordmark max-w-6xl">
    <span class="wm-line"><span class="wm-inner">On the mic,</span></span>
    <span class="wm-line"><span class="wm-inner">in print.</span></span>
  </h1>
  <p class="reveal text-lg md:text-xl text-neutral-600 mt-8 max-w-2xl" style="--delay:.1s">Two podcasts and two newsletters where Stockholm's B2B operators tell the stories behind what they built. Produced by <a class="ink-link" href="https://alexandrastudio.se/">Alexandra Studio</a>, supported by companies who join as named guests.</p>
</section>

<section class="max-w-7xl mx-auto px-6 pb-16" aria-label="Podcasts, newsletters and guests">
  <div class="tiles">
{tiles}
  </div>
</section>

<section class="n-page" id="articles" aria-label="Articles">
  <div class="n-wrap" style="padding-bottom:24px">
  {articles_html()}
  </div>
</section>

<section class="max-w-7xl mx-auto px-6 py-12" aria-labelledby="wall-title">
  <h2 id="wall-title" class="reveal text-4xl md:text-5xl font-bold tracking-tight">Behind the recordings.</h2>
  <div class="wall mt-10">
{wall}
  </div>
</section>

<section class="max-w-7xl mx-auto px-6 pb-16">
  <div class="reveal bg-neutral-950 text-white rounded-3xl px-8 md:px-12 py-12 flex flex-col md:flex-row md:items-end md:justify-between gap-8">
    <div>
      <p class="text-3xl md:text-4xl font-bold tracking-tight">Want a seat at the table?</p>
      <p class="text-neutral-400 mt-3 max-w-xl">Join Stockholm's B2B operators, founders and executives.</p>
    </div>
    <a href="{MEM}" target="_blank" rel="noopener" class="btn-pop inline-flex items-center justify-center bg-white text-black text-sm font-medium px-6 py-3 rounded-full whitespace-nowrap">Join the membership</a>
  </div>
</section>
</main>
''' + tail(directory=False)
    (ROOT / 'media.html').write_text(page, encoding='utf-8')
    print('built media.html')


if __name__ == '__main__':
    build()
