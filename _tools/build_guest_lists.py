#!/usr/bin/env python3
"""Builds The Guest List in the Wrapped style, and the homepage block that shows it:

  guests/index.html                      both shows, newest guests first
  guests/stockholm-growth-fintech.html   Stockholm Growth and Fintech Podcast
  guests/belonging-economy.html          The Belonging Economy Podcast
  index.html                             the part between <!-- WRAPPED:START --> and <!-- WRAPPED:END -->

Run from the repo root:   python3 _tools/build_guest_lists.py
Data: _tools/data/guests.json (guests, newest first, with an optional "photo"
URL; each show's audience "stats") and _tools/data/topics.json (episode topics).
To add a guest, put them at the top of their show's list and run this again.
Styles: /wrapped.css. Motion: /wrapped.js.
"""
import datetime, json, re
from site_chrome import ROOT, SITE, E, head, header, tail

DATA = json.loads((ROOT / '_tools' / 'data' / 'guests.json').read_text(encoding='utf-8'))
TOPICS = json.loads((ROOT / '_tools' / 'data' / 'topics.json').read_text(encoding='utf-8'))
SHOWS = {k: v for k, v in DATA.items() if isinstance(v, dict) and 'guests' in v}
STATS_DATE = DATA.get('stats_date', '')
TODAY = datetime.date.today()
MEM = 'https://form.fillout.com/t/8Kw4Rm7shNus'
SUGGEST = 'https://form.fillout.com/t/7T2cPRHJoZus'
STUDIO = 'https://alexandrastudio.se'
SHORT = {'stockholm-growth-fintech': 'Stockholm Growth & Fintech', 'belonging-economy': 'The Belonging Economy'}
SWIRL = {'stockholm-growth-fintech': 's1', 'belonging-economy': 's3'}
ARROW = ('<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" '
         'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="7" y1="17" x2="17" y2="7"/>'
         '<polyline points="7 7 17 7 17 17"/></svg>')
ARR_R = ('<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" '
         'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="5" y1="12" x2="19" y2="12"/>'
         '<polyline points="12 5 19 12 12 19"/></svg>')
BLOBS = '<div class="w-blobs" aria-hidden="true"><span></span><span></span><span></span></div><div class="w-grain" aria-hidden="true"></div>'


def clean(s):
    return re.sub(r'[\u200b-\u200f\u2060\ufeff]', '', s or '').strip()


def initials(name):
    parts = [p for p in re.split(r'[\s-]+', clean(name)) if p]
    return (parts[0][0] + (parts[-1][0] if len(parts) > 1 else '')).upper()


def nice_date(iso):
    d = datetime.date.fromisoformat(iso)
    return f'{d.day} {d:%B %Y}'


def is_new(iso):
    return bool(iso) and (TODAY - datetime.date.fromisoformat(iso)).days <= 21


def everyone():
    """All guests across shows, newest first: (guest, show slug)."""
    rows = [(g, slug) for slug, s in SHOWS.items() for g in s['guests']]
    return sorted(rows, key=lambda x: x[0].get('date', ''), reverse=True)


def n_guests():
    return sum(len(s['guests']) for s in SHOWS.values())


def total_subscribers():
    tot = 0
    for s in SHOWS.values():
        for val, lab in s.get('stats', []):
            if lab == 'subscribers':
                tot += int(val.replace(',', ''))
    return tot


# ------------------------------------------------------------------ pieces

def card(i, g, slug):
    name, co = clean(g['name']), clean(g['company'])
    co_html = (f'<a href="{E(g["company_url"])}" target="_blank" rel="noopener">{E(co)}</a>'
               if g.get('company_url') else E(co))
    ep = clean(g.get('episode'))
    ep = '' if ep.lower().startswith('listen to') else ep
    ep_label = ep or 'Listen to the episode'
    art = (f'<img src="{E(g["photo"])}" alt="{E(name)}" loading="lazy" decoding="async">' if g.get('photo')
           else f'<span class="wcard-ini" aria-hidden="true">{E(initials(name))}</span>')
    new = '<span class="wcard-new">NEW</span>' if is_new(g.get('date')) else ''
    date = f'<time datetime="{g["date"]}">{nice_date(g["date"])}</time>' if g.get('date') else ''
    return f'''      <li class="wcard w-in s{i % 6 + 1}" style="--d:{(i % 4) * .07:.2f}s">
        <div class="wcard-art">{art}<span class="wcard-rank">#{i + 1:02d}</span>{new}</div>
        <div class="wcard-body">
          <p class="wcard-show">{E(SHORT[slug])}</p>
          <h3>{E(name)}</h3>
          <p class="wcard-co">{co_html}</p>
          <p class="wcard-ep"><a href="{E(g.get("episode_url") or SHOWS[slug]["listen_url"])}" target="_blank" rel="noopener">{E(ep_label)} {ARROW}</a>{date}</p>
        </div>
      </li>'''


def cards(rows):
    return '<ol class="w-cards">\n' + '\n'.join(card(i, g, slug) for i, (g, slug) in enumerate(rows)) + '\n    </ol>'


def stat_strip(items):
    cls = ['w-c1', 'w-c2', 'w-c3', 'w-c4']
    return '<dl class="w-stats w-in">' + ''.join(
        f'<div class="w-stat"><dd class="w-num {cls[i % 4]}" data-count="{E(v)}">{E(v)}</dd><dt><p>{E(l)}</p></dt></div>'
        for i, (v, l) in enumerate(items)) + '</dl>'


def popularity():
    blocks = []
    colors = ['w-c1', 'w-c2', 'w-c3', 'w-c4']
    for i, (slug, s) in enumerate(SHOWS.items()):
        grid = ''.join(f'<div><p class="lab">{E(l)}</p><p class="val {colors[j % 4]}" data-count="{E(v)}">{E(v)}</p></div>'
                       for j, (v, l) in enumerate(s.get('stats', [])))
        blocks.append(f'''      <article class="w-show w-in {SWIRL[slug]}" style="--d:{i * .1:.1f}s">
        <div class="w-show-top"><h3>{E(SHORT[slug])}</h3></div>
        <div class="w-show-grid">{grid}</div>
        <div class="w-show-foot"><span>{len(s["guests"])} guests · counted {E(STATS_DATE)}</span><a href="{E(s["listen_url"])}" target="_blank" rel="noopener">Listen {ARROW}</a></div>
      </article>''')
    return '<div class="w-shows">\n' + '\n'.join(blocks) + '\n    </div>'


def topics():
    colors = ['w-c1', 'w-c2', 'w-c3', 'w-c4', 'w-c5', 'w-c6']

    def pill(i, t, hidden=False):
        show = 'SG&amp;F' if t['show'] == 'sgf' else 'BELONGING'
        extra = ' tabindex="-1" aria-hidden="true"' if hidden else ''
        return (f'<a class="w-pill {colors[i % 6]}" href="{E(t["url"])}" target="_blank" rel="noopener"{extra}>'
                f'<span>{E(t["title"])}</span><small>{show}</small></a>')
    half = (len(TOPICS) + 1) // 2
    out = []
    for r, row in enumerate([TOPICS[:half], TOPICS[half:]]):
        pills = ''.join(pill(i + r * 3, t) for i, t in enumerate(row))
        copy = ''.join(pill(i + r * 3, t, True) for i, t in enumerate(row))  # seamless loop
        out.append(f'<div class="w-marquee"><div class="w-track{" rev" if r else ""}">{pills}{copy}</div></div>')
    return '\n    '.join(out)


def section_guests(rows, title, link=None):
    more = f'<a href="{link}" class="w-btn w-btn-light">See the full guest list {ARR_R}</a>' if link else ''
    return f'''<section class="w-dark" aria-labelledby="w-guests-title">
  <div class="w-blobs soft" aria-hidden="true"><span></span><span></span><span></span></div>
  <div class="max-w-7xl mx-auto px-6 py-16 md:py-24">
    <div class="flex flex-wrap items-end justify-between gap-6">
      <div>
        <p class="w-kicker lime">On the record</p>
        <h2 id="w-guests-title" class="w-h2 mt-5">{title}</h2>
      </div>
      {more}
    </div>
    <div class="mt-12">
    {cards(rows)}
    </div>
  </div>
</section>'''


def section_popularity():
    return f'''<section class="w-dark" aria-labelledby="w-pop-title">
  <div class="max-w-7xl mx-auto px-6 py-16 md:py-24 border-t border-white/10">
    <p class="w-kicker cyan">The numbers</p>
    <h2 id="w-pop-title" class="w-h2 mt-5">The industry<br>is listening.</h2>
    <p class="w-lead mt-6">{total_subscribers():,} people subscribe to our two shows, almost all of them on a work email, at banks, fintechs and B2B companies across the Nordics.</p>
    <div class="mt-12">
    {popularity()}
    </div>
  </div>
</section>'''


def section_topics():
    return f'''<section class="w-dark" aria-labelledby="w-topics-title">
  <div class="w-blobs soft" aria-hidden="true"><span></span><span></span><span></span></div>
  <div class="max-w-7xl mx-auto px-6 pt-16 md:pt-24 border-t border-white/10">
    <p class="w-kicker">The range</p>
    <h2 id="w-topics-title" class="w-h2 mt-5">{len(TOPICS)} topics<br>and counting.</h2>
    <p class="w-lead mt-6">From stablecoins and Swedish regulation to brand, community and growth after AI. Tap a topic to listen or read.</p>
  </div>
  <div class="py-12 md:py-16 space-y-4">
    {topics()}
  </div>
</section>'''


def section_how():
    return f'''<section class="w-dark" aria-labelledby="w-how-title">
  <div class="max-w-7xl mx-auto px-6 py-16 border-t border-white/10 grid md:grid-cols-2 gap-10">
    <div>
      <p class="w-kicker cyan">How guests are invited</p>
      <h2 id="w-how-title" class="text-3xl md:text-5xl font-black tracking-tight mt-5">Same table.<br>Everyone knows who's there.</h2>
    </div>
    <div class="w-lead space-y-4">
      <p>Every guest is invited by name, for a topic they care about, and knows who else is on the episode before they say yes. There's no sales pitch on the show, and anyone can say no.</p>
      <p>The podcasts are produced by <a class="underline underline-offset-4" href="{STUDIO}/">Alexandra Studio</a> and supported by companies who join episodes as named guests. If a company is on the episode, it's in the invite.</p>
      <div class="flex flex-wrap gap-3 pt-2">
        <a href="{SUGGEST}" target="_blank" rel="noopener" class="w-btn w-btn-lime">Suggest a guest {ARR_R}</a>
        <a href="{MEM}" target="_blank" rel="noopener" class="w-btn w-btn-line">Join the membership</a>
      </div>
    </div>
  </div>
</section>'''


def hero(h1_html, lead, stats, ctas, kicker, tag='h1'):
    return f'''<section class="w-dark" aria-labelledby="w-hero-title">
  {BLOBS}
  <div class="max-w-7xl mx-auto px-6 pt-16 md:pt-24 pb-14">
    <p class="w-kicker">{kicker}</p>
    <{tag} id="w-hero-title" class="w-h1 mt-6">{h1_html}</{tag}>
    <p class="w-lead mt-8">{lead}</p>
    <div class="flex flex-wrap gap-3 mt-8">{ctas}</div>
    <div class="mt-14">{stat_strip(stats)}</div>
  </div>
</section>'''


def home_stats():
    work = next((v for s in SHOWS.values() for v, l in s.get('stats', []) if 'work email' in l), '')
    items = [(str(n_guests()), 'guests on the record'), (f'{total_subscribers():,}', 'subscribers across two shows'),
             (str(len(TOPICS)), 'topics covered')]
    if work:
        items.append((work, 'of subscribers on a work email'))
    return items


# ------------------------------------------------------------------ pages

EXTRA_HEAD = '<link rel="stylesheet" href="/wrapped.css">'


def page(title, desc, path, ld_obj, body):
    h = head(title, desc, path, ld_obj, directory=False).replace('</head>', EXTRA_HEAD + '\n</head>')
    return (h + header('/guests/') + '<main id="main" class="bg-black">\n' + body + '\n</main>\n'
            + tail(('/wrapped.js',), directory=False))


def ld(name, path, rows):
    return {"@context": "https://schema.org", "@type": "ItemList", "name": name, "url": SITE + path,
            "numberOfItems": len(rows), "itemListOrder": "https://schema.org/ItemListOrderDescending",
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1,
                 "item": {"@type": "Person", "name": clean(g['name']),
                          **({"image": g['photo']} if g.get('photo') else {}),
                          **({"worksFor": {"@type": "Organization", "name": clean(g['company']),
                                           **({"url": g['company_url']} if g.get('company_url') else {})}}
                             if g.get('company') else {})}}
                for i, (g, _) in enumerate(rows)]}


def write(path, html):
    out = ROOT / path.lstrip('/')
    if path.endswith('/'):
        out = out / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding='utf-8')


def build_show(slug, show):
    rows = [(g, slug) for g in show['guests']]
    path = f'/guests/{slug}.html'
    companies = list(dict.fromkeys(clean(g['company']) for g in show['guests'] if g.get('company')))
    title = f'The Guest List: {show["show"]} | Operator Network'
    desc = (f'Everyone who has been a guest on the {show["show"]}, newest first: {len(rows)} guests '
            f'from companies like {", ".join(companies[:3])}.')
    other = next(k for k in SHOWS if k != slug)
    ctas = (f'<a href="{E(show["listen_url"])}" target="_blank" rel="noopener" class="w-btn w-btn-light">Listen on Substack {ARROW}</a>'
            f'<a href="/guests/" class="w-btn w-btn-line">All guests</a>'
            f'<a href="/guests/{other}.html" class="w-btn w-btn-line">{E(SHORT[other])} guests</a>')
    stats = [(str(len(rows)), 'guests so far')] + [tuple(x) for x in show.get('stats', [])[:3]]
    body = (hero('The Guest<br><span class="w-underline">List.</span>',
                 f'{E(show["dek"])} Everyone who has taken a seat at the table, newest first.', stats, ctas,
                 E(show['show']))
            + section_guests(rows, 'On the show.')
            + section_how())
    write(path, page(title, desc, path, ld(f'The Guest List: {show["show"]}', path, rows), body))


def build_index():
    rows = everyone()
    path = '/guests/'
    title = 'The Guest List: Operator Network Podcasts | Operator Network'
    desc = (f'The B2B founders, executives and operators who have been guests on the Operator Network podcasts, '
            f'Stockholm Growth and Fintech and The Belonging Economy. {len(rows)} guests, newest first.')
    ctas = (f'<a href="{SUGGEST}" target="_blank" rel="noopener" class="w-btn w-btn-lime">Suggest a guest {ARR_R}</a>'
            + ''.join(f'<a href="/guests/{slug}.html" class="w-btn w-btn-line">{E(SHORT[slug])}</a>' for slug in SHOWS))
    body = (hero('The Guest<br><span class="w-underline">List.</span>',
                 'A people\'s database of the leaders shaping B2B, fintech and growth in the Nordics: the operators, founders and executives who joined us on the mic.',
                 home_stats(), ctas, 'Operator Network podcasts')
            + section_guests(rows, 'Everyone on the list.')
            + section_popularity() + section_topics() + section_how())
    write(path, page(title, desc, path, ld('The Guest List: Operator Network Podcasts', path, rows), body))


def build_home_block():
    """The homepage's Wrapped block: hero, newest guests, numbers, topics."""
    rows = everyone()[:8]
    ctas = (f'<a href="/guests/" class="w-btn w-btn-lime">See the Guest List {ARR_R}</a>'
            f'<a href="{MEM}" target="_blank" rel="noopener" class="w-btn w-btn-line">Join the membership</a>')
    block = (hero('Industry B2B<br><span class="w-underline">Thought Leaders.</span>',
                  'The Operator Network is a people\'s database of the leaders shaping B2B in Stockholm: the operators, founders and executives with real stories, on the record.',
                  home_stats(), ctas, 'The Guest List · Stockholm')
             + section_guests(rows, 'Now on the<br>Guest List.', '/guests/')
             + section_popularity() + section_topics())
    p = ROOT / 'index.html'
    s = p.read_text(encoding='utf-8')
    new = f'<!-- WRAPPED:START (built by _tools/build_guest_lists.py) -->\n{block}\n<!-- WRAPPED:END -->'
    s, n = re.subn(r'<!-- WRAPPED:START.*?<!-- WRAPPED:END -->', lambda m: new, s, flags=re.S)
    if not n:
        raise SystemExit('index.html has no <!-- WRAPPED:START --> ... <!-- WRAPPED:END --> markers')
    p.write_text(s, encoding='utf-8')


if __name__ == '__main__':
    for slug, show in SHOWS.items():
        build_show(slug, show)
    build_index()
    build_home_block()
    print(f'{n_guests()} guests, {len(TOPICS)} topics; guests/index.html, '
          + ', '.join(f'guests/{s}.html' for s in SHOWS) + ' and the homepage block')
