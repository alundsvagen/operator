#!/usr/bin/env python3
"""Builds The Guest List pages for the Operator Network podcasts:

  guests/index.html                      both shows, newest guests first
  guests/stockholm-growth-fintech.html   Stockholm Growth and Fintech Podcast
  guests/belonging-economy.html          The Belonging Economy Podcast

Run from the repo root:   python3 _tools/build_guest_lists.py
Data: _tools/data/guests.json. To add a guest, add them at the top of their
show's "guests" list (newest first) and run this script again.
"""
import datetime, json, re
from site_chrome import ROOT, SITE, E, head, header, tail

DATA = json.loads((ROOT / '_tools' / 'data' / 'guests.json').read_text(encoding='utf-8'))
TODAY = datetime.date.today()
JOIN_FORM = 'https://form.fillout.com/t/7T2cPRHJoZus'
STUDIO = 'https://alexandrastudio.se'
PHOTOS = [
    ('https://res.cloudinary.com/dxhph3qls/image/upload/v1782738045/Frame_24_re4rdo.png',
     'Guests seated at an Operator Network panel discussion'),
    ('https://res.cloudinary.com/dxhph3qls/image/upload/v1782738044/Frame_20_xu6ebv.png',
     'Close-up of executives in conversation at an Operator Network event'),
    ('https://res.cloudinary.com/dxhph3qls/image/upload/v1782738045/Frame_25_ar3oao.png',
     'Executives around a dinner table'),
]
ARROW = ('<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" '
         'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="7" y1="17" x2="17" y2="7"/>'
         '<polyline points="7 7 17 7 17 17"/></svg>')
CSS = '''<style>
.gl-avatar{width:56px;height:56px;border-radius:999px;display:flex;align-items:center;justify-content:center;
  font-weight:700;font-size:1.05rem;letter-spacing:-.01em;color:#fff;background:#0a0a0a;flex:none}
.gl-card{transition:transform .45s cubic-bezier(.16,1,.3,1),box-shadow .45s ease}
.gl-card:hover{transform:translateY(-4px);box-shadow:0 18px 40px -22px rgba(0,0,0,.35)}
.gl-new{font-size:.72rem;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:rgb(0,113,63)}
</style>'''


def clean(s):
    return re.sub(r'[\u200b-\u200f\u2060\ufeff]', '', s or '').strip()


def initials(name):
    parts = [p for p in re.split(r'[\s-]+', clean(name)) if p]
    return (parts[0][0] + (parts[-1][0] if len(parts) > 1 else '')).upper()


def nice_date(iso):
    d = datetime.date.fromisoformat(iso)
    return f'{d.day} {d:%B %Y}'


def is_new(iso):
    return iso and (TODAY - datetime.date.fromisoformat(iso)).days <= 21


def card(g, show=None):
    name, co = clean(g['name']), clean(g['company'])
    co_html = (f'<a class="ink-link" href="{E(g["company_url"])}" target="_blank" rel="noopener">{E(co)}</a>'
               if g.get('company_url') else E(co))
    ep = clean(g.get('episode')) or 'Listen to the episode'
    new = '<p class="gl-new mb-3">New episode</p>' if is_new(g.get('date')) else ''
    show_line = f'<p class="kicker mt-5">{E(show)}</p>' if show else ''
    date = (f'<time class="block text-sm text-neutral-500 mt-1" datetime="{g["date"]}">{nice_date(g["date"])}</time>'
            if g.get('date') else '')
    return f'''      <li class="reveal gl-card border rounded-3xl p-7 bg-white flex flex-col">
        {new}<div class="flex items-center gap-4">
          <span class="gl-avatar" aria-hidden="true">{E(initials(name))}</span>
          <div>
            <h3 class="text-xl font-semibold tracking-tight">{E(name)}</h3>
            <p class="text-neutral-600 mt-1">{co_html}</p>
          </div>
        </div>
        {show_line}
        <p class="mt-auto pt-6"><a class="font-medium inline-flex items-center gap-2 hover:underline" href="{E(g.get("episode_url") or "#")}" target="_blank" rel="noopener">{E(ep)} {ARROW}</a>{date}</p>
      </li>'''


def photo_strip():
    imgs = '\n'.join(
        f'    <img class="reveal img-pop rounded-3xl w-full aspect-[4/3] object-cover bg-neutral-200" style="--delay:{i*.08:.2f}s" '
        f'src="{src}" alt="{E(alt)}" loading="{"eager" if i == 0 else "lazy"}">'
        for i, (src, alt) in enumerate(PHOTOS))
    return f'''<section class="max-w-6xl mx-auto px-6 pb-6">
  <div class="grid sm:grid-cols-3 gap-4">
{imgs}
  </div>
</section>'''


HOW = f'''<section class="max-w-6xl mx-auto px-6 py-14">
  <div class="reveal grid md:grid-cols-2 gap-10 border rounded-3xl px-8 md:px-12 py-10">
    <div>
      <p class="kicker">How guests are invited</p>
      <h2 class="text-3xl md:text-4xl font-bold tracking-tight mt-3">Same table. Everyone knows who's there.</h2>
    </div>
    <div class="text-lg text-neutral-700 space-y-4">
      <p>Every guest is invited by name, for a topic they care about, and knows who else is on the episode before they say yes. There's no sales pitch on the show, and anyone can say no.</p>
      <p>The podcasts are produced by <a class="ink-link" href="{STUDIO}/">Alexandra Studio</a> and supported by companies who join episodes as named guests. If a company is on the episode, it's in the invite.</p>
    </div>
  </div>
</section>'''


def cta(slug=None):
    other = ''
    if slug:
        o = next(k for k in DATA if k != slug)
        other = (f'<a href="/guests/{o}.html" class="btn-pop inline-flex items-center justify-center border border-white/40 '
                 f'text-white text-sm font-medium px-6 py-3 rounded-full whitespace-nowrap">{E(DATA[o]["show"])} guests</a>')
    return f'''<section class="max-w-6xl mx-auto px-6 pb-14">
  <div class="reveal bg-neutral-950 text-white rounded-3xl px-8 md:px-12 py-12 flex flex-col md:flex-row md:items-end md:justify-between gap-8">
    <div>
      <p class="text-3xl md:text-4xl font-bold tracking-tight">Know someone who should be on the list?</p>
      <p class="text-neutral-400 mt-3 max-w-xl">We look for operators with real stories: what they built, what broke, what they'd do differently. Suggest a guest, or yourself.</p>
    </div>
    <div class="flex flex-wrap gap-3">
      <a href="{JOIN_FORM}" target="_blank" rel="noopener" class="btn-pop inline-flex items-center justify-center bg-white text-black text-sm font-medium px-6 py-3 rounded-full whitespace-nowrap">Suggest a guest</a>
      {other}
    </div>
  </div>
</section>'''


def ld(name, path, guests):
    return {"@context": "https://schema.org", "@type": "ItemList", "name": name, "url": SITE + path,
            "numberOfItems": len(guests), "itemListOrder": "https://schema.org/ItemListOrderDescending",
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1,
                 "item": {"@type": "Person", "name": clean(g['name']),
                          **({"worksFor": {"@type": "Organization", "name": clean(g['company']),
                                           **({"url": g['company_url']} if g.get('company_url') else {})}}
                             if g.get('company') else {})}}
                for i, g in enumerate(guests)]}


def write(path, page):
    out = ROOT / path.lstrip('/')
    if path.endswith('/'):
        out = out / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding='utf-8')


def build_show(slug, show):
    guests = show['guests']
    path = f'/guests/{slug}.html'
    title = f'The Guest List: {show["show"]} | Operator Network'
    companies = []
    for g in guests:
        c = clean(g['company'])
        if c and c not in companies:
            companies.append(c)
    desc = (f'Everyone who has been a guest on the {show["show"]}, newest first: {len(guests)} guests '
            f'from companies like {", ".join(companies[:3])}.')
    newest = nice_date(guests[0]['date']) if guests and guests[0].get('date') else ''
    subs = f'{show["subscribers"]:,}' if show.get('subscribers') else ''
    stats = [(str(len(guests)), 'guests so far')]
    if subs:
        stats.append((subs, 'subscribers'))
    if newest:
        stats.append((newest.rsplit(' ', 1)[0], 'newest episode'))
    stat_html = '\n'.join(f'    <div class="bg-white p-7"><dd class="stat-num">{E(a)}</dd><dd class="text-neutral-600 mt-2">{E(b)}</dd></div>'
                          for a, b in stats)
    cards = '\n'.join(card(g) for g in guests)
    page = head(title, desc, path, ld(f'The Guest List: {show["show"]}', path, guests), directory=False) + CSS + header('/guests/') + f'''
<main id="main">
<section class="max-w-6xl mx-auto px-6 pt-16 pb-10">
  <div class="reveal flex flex-wrap gap-3 mb-8">
    <a href="/guests/" class="badge">All guests →</a>
    <span class="badge badge-quiet">{E(show["show"])}</span>
  </div>
  <h1 class="reveal text-5xl md:text-7xl font-extrabold tracking-tight leading-[1.02]">The Guest List</h1>
  <p class="reveal text-xl text-neutral-600 mt-6 max-w-2xl" style="--delay:.1s">{E(show["dek"])} Here's everyone who has taken a seat at the table, newest first.</p>
  <div class="reveal flex flex-wrap gap-3 mt-8" style="--delay:.15s">
    <a href="{E(show["listen_url"])}" target="_blank" rel="noopener" class="btn-pop inline-flex items-center gap-2 bg-black text-white text-sm font-medium px-6 py-3 rounded-full">Listen on Substack {ARROW}</a>
  </div>
</section>

{photo_strip()}

<section class="max-w-6xl mx-auto px-6 py-10">
  <dl class="reveal grid grid-cols-1 sm:grid-cols-{len(stats)} gap-px bg-neutral-200 border rounded-3xl overflow-hidden">
{stat_html}
  </dl>
  <p class="reveal text-sm text-neutral-400 mt-4">Updated {nice_date(TODAY.isoformat())}.</p>
</section>

<section class="max-w-6xl mx-auto px-6 py-8" aria-labelledby="list-title">
  <h2 id="list-title" class="reveal text-3xl md:text-4xl font-bold tracking-tight">On the show</h2>
  <ol class="grid sm:grid-cols-2 lg:grid-cols-3 gap-5 mt-8">
{cards}
  </ol>
</section>

{HOW}

{cta(slug)}
</main>
''' + tail(directory=False)
    write(path, page)


def build_index():
    path = '/guests/'
    everyone = sorted(((g, s['show']) for s in DATA.values() for g in s['guests']),
                      key=lambda x: x[0].get('date', ''), reverse=True)
    title = 'The Guest List: Operator Network Podcasts | Operator Network'
    desc = (f'The founders, executives and operators who have been guests on the Operator Network podcasts, '
            f'Stockholm Growth and Fintech and The Belonging Economy. {len(everyone)} guests, newest first.')
    shows = '\n'.join(f'''    <a href="/guests/{slug}.html" class="reveal gl-card block border rounded-3xl p-8 bg-white" style="--delay:{i*.08:.2f}s">
      <p class="kicker">{len(s["guests"])} guests{f" · {s['subscribers']:,} subscribers" if s.get("subscribers") else ""}</p>
      <h3 class="text-2xl md:text-3xl font-bold tracking-tight mt-3">{E(s["show"])}</h3>
      <p class="text-neutral-600 mt-3">{E(s["dek"])}</p>
      <p class="font-medium mt-6 inline-flex items-center gap-2">See the guest list {ARROW}</p>
    </a>''' for i, (slug, s) in enumerate(DATA.items()))
    cards = '\n'.join(card(g, show) for g, show in everyone)
    page = head(title, desc, path, ld('The Guest List: Operator Network Podcasts', path, [g for g, _ in everyone]), directory=False) + CSS + header('/guests/') + f'''
<main id="main">
<section class="max-w-6xl mx-auto px-6 pt-16 pb-10">
  <div class="reveal flex flex-wrap gap-3 mb-8">
    <a href="/belonging-economy-podcast.html" class="badge">About the podcast →</a>
    <span class="badge badge-quiet">Recorded in Stockholm</span>
  </div>
  <h1 class="reveal text-5xl md:text-7xl font-extrabold tracking-tight leading-[1.02]">The Guest List</h1>
  <p class="reveal text-xl text-neutral-600 mt-6 max-w-2xl" style="--delay:.1s">The operators, founders and executives who have joined us on the mic. They're why the network exists: people with real stories, told to peers.</p>
</section>

{photo_strip()}

<section class="max-w-6xl mx-auto px-6 py-10">
  <div class="grid md:grid-cols-2 gap-5">
{shows}
  </div>
</section>

<section class="max-w-6xl mx-auto px-6 py-8" aria-labelledby="list-title">
  <h2 id="list-title" class="reveal text-3xl md:text-4xl font-bold tracking-tight">Newest guests</h2>
  <ol class="grid sm:grid-cols-2 lg:grid-cols-3 gap-5 mt-8">
{cards}
  </ol>
</section>

{HOW}

{cta()}
</main>
''' + tail(directory=False)
    write(path, page)


if __name__ == '__main__':
    for slug, show in DATA.items():
        build_show(slug, show)
    build_index()
    print(f'{sum(len(s["guests"]) for s in DATA.values())} guests; guests/index.html and '
          + ', '.join(f'guests/{s}.html' for s in DATA))
