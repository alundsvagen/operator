#!/usr/bin/env python3
"""Builds the newspaper-style homepage front and The Guest List:

  index.html                             the part between <!-- HOME:START --> and <!-- HOME:END -->
  guests/index.html                      both shows, newest guests first
  guests/stockholm-growth-fintech.html   Stockholm Growth and Fintech Podcast
  guests/belonging-economy.html          The Belonging Economy Podcast

Run from the repo root:   python3 _tools/build_guest_lists.py
Data: _tools/data/guests.json (guests newest first, optional "photo"; each
show's audience "stats"), _tools/data/topics.json (episode topics) and the
PAST_EVENTS / TOWN_HALL lists below (It Happened). Styles: /news.css.
To add a guest, put them at the top of their show's list and run this again.
"""
import datetime, json, re
from site_chrome import ROOT, SITE, E, head, header, tail

DATA = json.loads((ROOT / '_tools' / 'data' / 'guests.json').read_text(encoding='utf-8'))
TOPICS = json.loads((ROOT / '_tools' / 'data' / 'topics.json').read_text(encoding='utf-8'))
ARTICLES = sorted(json.loads((ROOT / '_tools' / 'data' / 'articles.json').read_text(encoding='utf-8')), key=lambda a: a['date'], reverse=True)
ASHOW = {'sgf': 'Stockholm Growth & Fintech', 'be': 'The Belonging Economy'}
SHOWS = {k: v for k, v in DATA.items() if isinstance(v, dict) and 'guests' in v}
STATS_DATE = DATA.get('stats_date', '')
TODAY = datetime.date.today()
MEM = 'https://form.fillout.com/t/8Kw4Rm7shNus'
NOTIFY = 'https://form.fillout.com/t/6ToGZDew52us'
SUGGEST = 'https://form.fillout.com/t/7T2cPRHJoZus'
STUDIO = 'https://alexandrastudio.se'
CL = 'https://res.cloudinary.com/dxhph3qls/image/upload/'
SHORT = {'stockholm-growth-fintech': 'Stockholm Growth & Fintech', 'belonging-economy': 'The Belonging Economy'}
TAB = {'stockholm-growth-fintech': 'The Finance Podcast', 'belonging-economy': 'The SME Podcast'}
PAGE = {'stockholm-growth-fintech': 'finance-podcast.html', 'belonging-economy': 'sme-podcast.html'}
TAB_ID = {'stockholm-growth-fintech': 'finance', 'belonging-economy': 'sme'}
TOPIC_SHOW = {'sgf': 'Stockholm Growth & Fintech', 'be': 'The Belonging Economy'}

# It Happened: the latest room, in photos (newest event first)
TOWN_HALL = {
    'title': 'End of Year Town Hall', 'date': '15 December 2026', 'href': '/end-of-year-tech-demo-2026.html',
    'headline': 'Stockholm\u2019s operators closed 2026 at the End of Year Town Hall',
    'dek': 'A full room at BDO in Stockholm, with talks from BDO, Moonrise, Epiminds and Anessa, and a long evening of conversations after.',
    'lead': ('/img/town-hall/audience.webp', 'Guests listening to the talks at the End of Year Town Hall, BDO, Stockholm.'),
    'photos': [
        ('/img/town-hall/talk-bdo.webp', 'The evening opened with a welcome from BDO.'),
        ('/img/town-hall/talk-moonrise.webp', 'Moonrise on being the Nordic banking partner.'),
        ('/img/town-hall/talk-epiminds.webp', 'Epiminds on agents, and the conversations only people can have.'),
        ('/img/town-hall/talk-anessa.webp', 'Anessa: \u201cNo more guesswork.\u201d'),
        ('/img/town-hall/mingle-room.webp', 'Between the talks.'),
        ('/img/town-hall/bar-and-tables.webp', 'Champagne at the bar.'),
        ('/img/town-hall/bdo-lounge.webp', 'Conversations in the BDO lounge.'),
        ('/img/town-hall/talk-epiminds-2.webp', 'Questions from the floor.'),
    ],
}
PAST_EVENTS = [
    ('/build-day.html', '/img/build-day-3.webp', 'Teams at the Embedded Finance Build Day',
     '25 August 2026', 'Embedded Finance Build Day', '91 went. 44 builders, 15 teams and 15 prototypes on real banking APIs.'),
    ('/cfo-breakfast.html', CL + 'v1782738044/Frame_18_plhrwm.png', 'A round table breakfast discussion',
     '4 September 2026', 'CEO + CFO Breakfast: Is Growth a Judgement Call?', '18 went. One table, one question, Chatham House rule.'),
    ('https://alexandrastudio.se/events/payment-layer-build-night.html', '/img/room-talk.webp', 'A speaker addressing a seated audience',
     '15 June 2026', 'The Payment Layer: Build Night', '30 went. An evening of builders and payments APIs.'),
    ('https://alexandrastudio.se/events/cmo-breakfast-trust-is-your-product.html', '/img/gathering-3.webp', 'Guests listening at a breakfast',
     '11 June 2026', 'CMO Breakfast: Trust Is Your Product', 'With the marketing leads of Mindler and Natural Cycles.'),
]
# The first section of the homepage: a wall of photos from the rooms and recordings
WALL = [
    ('/img/room-talk.webp', 'A speaker addressing a seated audience'),
    ('/img/build-day-6.webp', 'A builder presenting at the Build Day'),
    ('/img/gathering-3.webp', 'Guests listening at a gathering'),
    (CL + 'v1782738045/Frame_24_re4rdo.png', 'Guests seated at an Operator Network panel discussion'),
    ('/img/town-hall/talk-anessa.webp', 'A talk at the End of Year Town Hall'),
    ('/img/room-crowd.webp', 'A full room of guests mingling'),
    (CL + 'v1782738044/Frame_18_plhrwm.png', 'A curated roundtable discussion at a breakfast'),
    ('/img/build-day-5.webp', 'Teams presenting prototypes to the jury'),
    ('/img/town-hall/bdo-arches.webp', 'Conversations at BDO'),
    (CL + 'v1782737741/Frame_3_2_jxw3c1.png', 'A founder presenting a product to a small group'),
    ('/img/gathering-1.webp', 'Guests talking at a gathering'),
    ('/img/build-day-2.webp', 'Builders and mentors talking at the Build Day'),
    (CL + 'v1782738044/Frame_20_xu6ebv.png', 'Executives in conversation'),
    ('/img/town-hall/audience.webp', 'Guests listening at the End of Year Town Hall'),
    ('/img/build-day-1.webp', 'Three builders working on a laptop'),
]

# The three lead stories on the homepage
STORIES = [
    ('Industry Authority', 'The best people want to work where the ideas are',
     'When your leaders and specialists share what they know in public, candidates see a company that is ahead of its market, and a place worth building a career.',
     '/img/town-hall/selfie.webp', 'Guests smiling together at the End of Year Town Hall', '/guests/', 'Meet the guests'),
    ('Employee Advocacy', 'Every employee has a voice worth hearing',
     'Engineers, product managers and analysts know things your executives don\u2019t. Giving them a stage grows their careers and gives your company a human face, one post or episode at a time.',
     '/img/town-hall/talk-epiminds.webp', 'A product speaker presenting at the End of Year Town Hall', '/finance-podcast.html', 'Listen to the podcasts'),
    ('Authenticity', 'Real people beat polished copy',
     'Feeds are filling up with generic, automated content. Candidates and buyers look past it to hear how your people actually talk: on LinkedIn, on podcasts and on stage.',
     '/img/town-hall/mingle-room.webp', 'Guests in conversation between talks', '/events.html', 'See what happened'),
]
EXPLORE = [
    ('/guests/', '/img/town-hall/audience.webp', 'Guests listening to a talk', 'The Guest List',
     'The operators, founders and executives who have joined us on the mic.'),
    ('/finance-podcast.html', '/img/town-hall/talk-bdo.webp', 'A welcome talk at BDO', 'The Finance Podcast',
     'Fintech growth, regulation and go-to-market for Nordic finance.'),
    ('/sme-podcast.html', '/img/gathering-1.webp', 'Guests talking at a gathering', 'The SME Podcast',
     'Growth, community and SME journeys after AI, recorded in Stockholm.'),
    ('/events.html', '/img/dinner-table.webp', 'Executives around a long dinner table', 'IRL Executive Network',
     'Dinners, demo nights, breakfasts and build days in Stockholm.'),
    ('/build-day.html', '/img/build-day-5.webp', 'Teams presenting prototypes to the jury', 'The Build Day',
     '44 builders, 15 teams and 15 prototypes in one day.'),
    (MEM, '/img/room-listening.webp', 'Guests listening during a talk', 'Why Become a Member',
     'Join Stockholm\u2019s B2B operators, founders and executives.'),
]


def clean(s):
    return re.sub(r'[\u200b-\u200f\u2060\ufeff]', '', s or '').strip()


def nice_date(iso):
    d = datetime.date.fromisoformat(iso)
    return f'{d.day} {d:%B %Y}'


def is_new(iso):
    return bool(iso) and (TODAY - datetime.date.fromisoformat(iso)).days <= 21


def everyone():
    rows = [(g, slug) for slug, s in SHOWS.items() for g in s['guests']]
    return sorted(rows, key=lambda x: x[0].get('date', ''), reverse=True)


def n_guests():
    return sum(len(s['guests']) for s in SHOWS.values())


def total_subscribers():
    return sum(int(v.replace(',', '')) for s in SHOWS.values() for v, l in s.get('stats', []) if l == 'subscribers')


def ext(href):
    return ' target="_blank" rel="noopener"' if href.startswith('http') else ''


# ------------------------------------------------------------------ pieces

def art_img(a):
    if a.get('image'):
        return f'<img class="n-img" src="{E(a["image"])}" alt="" loading="lazy" decoding="async">'
    return f'<div class="n-noimg"><span>{E(ASHOW[a["show"]])}</span></div>'


def art_date(a):
    d = datetime.date.fromisoformat(a['date'])
    return f'{d.day} {d:%B %Y}'


def latest_articles():
    lead, mid, right = ARTICLES[0], ARTICLES[1:4], ARTICLES[4:7]

    def row(a):
        return (f'<a class="n-hover n-row" href="{E(a["url"])}" target="_blank" rel="noopener"><div>'
                f'<p class="n-kicker mute">{E(ASHOW[a["show"]])}</p><h3 class="n-h3" style="margin-top:4px">{E(a["title"])}</h3>'
                f'<p class="n-meta" style="margin-top:6px">{art_date(a)}</p></div>{art_img(a)}</a>')
    return f'''<div class="n-latest">
      <a class="n-hover lead" href="{E(lead["url"])}" target="_blank" rel="noopener">{art_img(lead).replace('class="n-img"', 'class="n-img" style="aspect-ratio:16/9"')}
        <p class="n-kicker mute" style="margin-top:12px">{E(ASHOW[lead["show"]])}</p>
        <h3 class="n-h3" style="margin-top:6px">{E(lead["title"])}</h3>
        <p class="n-dek" style="margin-top:8px">{E(lead["dek"])}</p>
        <p class="n-meta" style="margin-top:8px">{art_date(lead)}</p></a>
      <div class="n-stack">{''.join(row(a) for a in mid)}</div>
      <div class="n-stack">{''.join(row(a) for a in right)}</div>
    </div>'''


def guest_item(i, g, slug, show_label=True):
    name, co = clean(g['name']), clean(g['company'])
    co_html = (f'<a class="n-link" href="{E(g["company_url"])}" target="_blank" rel="noopener">{E(co)}</a>'
               if g.get('company_url') else E(co))
    ep = clean(g.get('episode'))
    ep = '' if ep.lower().startswith('listen to') else ep
    url = g.get('episode_url') or SHOWS[slug]['listen_url']
    ep_html = f'<a href="{E(url)}" target="_blank" rel="noopener">{E(ep or "Listen to the episode")}</a>'
    when = f' \u00b7 {nice_date(g["date"])}' if g.get('date') else ''
    pic = f'<img class="pic" src="{E(g["photo"])}" alt="" loading="lazy">' if g.get('photo') else ''
    new = '<span class="n-new">NEW</span>' if is_new(g.get('date')) else ''
    show = f'<p class="show">{E(SHORT[slug])}{when}</p>' if show_label else f'<p class="show">{when.strip(" \u00b7")}</p>'
    return f'''      <li class="n-guest">
        <span class="no">{i + 1}</span>
        <div class="who">{pic}<div><p class="name">{E(name)}{new}</p><p class="co">{co_html}</p></div></div>
        <p class="ep">{ep_html}</p>
        {show}
      </li>'''


def guest_list(rows, show_label=True):
    return '<ol class="n-guests">\n' + '\n'.join(guest_item(i, g, s, show_label) for i, (g, s) in enumerate(rows)) + '\n    </ol>'


def numbers(items):
    return '<div class="n-nums">' + ''.join(f'<div><p class="n-num">{E(v)}</p><p>{E(l)}</p></div>' for v, l in items) + '</div>'


def home_numbers():
    work = next((v for s in SHOWS.values() for v, l in s.get('stats', []) if 'work email' in l), '')
    banks = next(((v, l) for s in SHOWS.values() for v, l in s.get('stats', []) if 'banks' in l), None)
    items = [(f'{total_subscribers():,}', 'subscribers across two shows')]
    if banks:
        items.append(banks)
    items.append((str(len(TOPICS)), 'topics covered'))
    if work:
        items.append((work, 'of subscribers on a work email'))
    return items


def sec(title, href=None, more=None):
    t = f'<a href="{href}"{ext(href)}>{title}</a>' if href else title
    m = f'<a class="n-meta n-link" href="{href}"{ext(href)}>{more}</a>' if (href and more) else ''
    return f'<div class="n-sec"><h2>{t}</h2>{m}</div>'


def podcasts():
    cols = []
    for slug, s in SHOWS.items():
        rows = ''.join(f'<tr><td>{E(l[0].upper() + l[1:])}</td><td>{E(v)}</td></tr>' for v, l in s.get('stats', []))
        cols.append(f'''      <div>
        <p class="n-kicker mute">{TAB[slug]}</p>
        <a class="n-hover" href="/{PAGE[slug]}"><h3 class="n-h2" style="margin-top:6px">{E(SHORT[slug])}</h3></a>
        <p class="n-dek" style="margin-top:6px">{E(s["dek"])}</p>
        <table class="n-table"><tbody>{rows}</tbody></table>
        <p class="n-cap">Counted from the Substack subscriber export, {E(STATS_DATE)}.</p>
      </div>''')
    return '<div class="n-shows">\n' + '\n'.join(cols) + '\n    </div>'


def topics():
    return '<ul class="n-topics">' + ''.join(
        f'<li><a href="{E(t["url"])}" target="_blank" rel="noopener">{E(t["title"])}</a><small>{E(TOPIC_SHOW[t["show"]])}</small></li>'
        for t in TOPICS) + '</ul>'


def fig(src, alt, cap, cls='n-img', eager=False):
    return (f'<figure><img class="{cls}" src="{src}" alt="{E(alt)}" loading="{"eager" if eager else "lazy"}" decoding="async">'
            f'<figcaption class="n-cap">{E(cap)}</figcaption></figure>')


def it_happened():
    th = TOWN_HALL
    photos = ''.join(fig(s, c, c) for s, c in th['photos'])
    events = ''.join(f'''<a class="n-hover" href="{h}"{ext(h)}><img class="n-img" src="{src}" alt="{E(alt)}" loading="lazy">
          <p class="n-meta" style="margin-top:10px">{E(date)} \u00b7 Stockholm</p><h3 class="n-h3" style="margin-top:4px">{E(t)}</h3><p class="n-dek" style="font-size:15px;margin-top:4px">{E(d)}</p></a>'''
                     for h, src, alt, date, t, d in PAST_EVENTS)
    return f'''  {sec('It Happened', '/events.html', 'All past rooms')}
    <div class="n-spread">
      <div>{fig(th["lead"][0], th["lead"][1], th["lead"][1])}</div>
      <div>
        <p class="n-kicker">{E(th["title"])}</p>
        <a class="n-hover" href="{th["href"]}"><h3 class="n-h2" style="margin-top:8px">{E(th["headline"])}</h3></a>
        <p class="n-dek" style="margin-top:12px">{E(th["dek"])}</p>
        <p class="n-meta" style="margin-top:10px">{E(th["date"])} \u00b7 Stockholm</p>
      </div>
    </div>
    <div class="n-photos">{photos}</div>
    <p class="n-cap" style="margin-top:10px">{E(th["title"])}, {E(th["date"])}. Photos: The Operator Network.</p>
    <h3 class="n-kicker" style="margin-top:36px">Earlier rooms</h3>
    <div class="n-events">{events}</div>'''


def note():
    return f'''  <div class="n-note">
      <div>
        <p class="n-h3">Want to be in the next one?</p>
        <p class="n-dek" style="margin-top:4px">Join Stockholm\u2019s B2B operators, founders and executives, or get a short note when an event opens.</p>
      </div>
      <div style="display:flex;gap:10px;flex-wrap:wrap">
        <a class="n-btn" href="{MEM}" target="_blank" rel="noopener">Join the membership</a>
        <a class="n-btn line" href="{NOTIFY}" target="_blank" rel="noopener">Event notifications</a>
      </div>
    </div>'''


def how_invited():
    return f'''  <div class="n-note">
      <div>
        <p class="n-kicker">How guests are invited</p>
        <p class="n-dek" style="margin-top:8px">Every guest is invited by name, for a topic they care about, and knows who else is on the episode before they say yes. There's no sales pitch on the show, and anyone can say no. The podcasts are produced by <a class="n-link" href="{STUDIO}/">Alexandra Studio</a> and supported by companies who join episodes as named guests.</p>
      </div>
      <a class="n-btn line" href="{SUGGEST}" target="_blank" rel="noopener">Suggest a guest</a>
    </div>'''


def front():
    stories_html = ''.join(f'''
    <article><a class="n-hover" href="{href}"{ext(href)}>
      <img class="n-img" src="{img}" alt="{E(alt)}" loading="{'eager' if i == 0 else 'lazy'}" decoding="async">
      <p class="n-kicker" style="margin-top:14px">{E(k)}</p>
      <h2 class="n-h2">{E(h)}</h2></a>
      <p class="n-dek" style="margin-top:10px">{E(d)}</p>
      <a class="n-more" href="{href}"{ext(href)}>{E(more)} \u2192</a>
    </article>''' for i, (k, h, d, img, alt, href, more) in enumerate(STORIES))
    return f'''<div class="n-page">
<div class="n-wrap">
  <section class="n-first" aria-labelledby="first-title">
    <div class="n-first-head">
      <p class="n-kicker">The Operator Network</p>
      <h1 id="first-title" class="n-first-title">Knowledge Sharing with Industry Peers</h1>
    </div>
    <div class="wall n-wall">{''.join(f'<img src="{src}" alt="{E(alt)}" loading="{"eager" if i < 4 else "lazy"}" decoding="async">' for i, (src, alt) in enumerate(WALL))}</div>
  </section>

  <section class="n-era" aria-labelledby="era-title">
    <h2 id="era-title" class="n-era-title">The era of the<br>unique point of view.</h2>
    <div class="n-era-copy">
      <p>AI can write a thousand posts before lunch. It can\u2019t tell you what it learned closing a fraud case, launching in a new market or rebuilding a team after a merger. That knowledge lives with people.</p>
      <p>So the voices that matter now are specific ones. A head of AML on how a regulation really lands. An engineer on what broke at scale. An analyst on the number nobody else noticed.</p>
      <p>When companies let those people speak, everyone gains. Experts get credit. The company shows who it really is. And the whole industry can learn in this time of mass disruption.</p>
      <a class="n-pill" href="/about.html">Why we ask industry leaders <span aria-hidden="true"><svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><line x1="7" y1="17" x2="17" y2="7"/><polyline points="7 7 17 7 17 17"/></svg></span></a>
    </div>
  </section>

  <section class="n-stories" aria-label="Top stories">{stories_html}</section>

  {numbers(home_numbers())}

  {sec('Latest Articles', '/finance-podcast.html#articles', 'All articles')}
  {latest_articles()}

{it_happened()}

  {sec('The Guest List', '/guests/', 'See the full list')}
  {guest_list(everyone())}

  {sec('The Podcasts')}
  {podcasts()}

  {sec(f'The Range of Topics: {len(TOPICS)} and counting')}
  {topics()}

  {sec('Explore the Network')}
  <div class="n-cards">{''.join(f"""<a class="n-hover" href="{h}"{ext(h)}><img class="n-img" src="{src}" alt="{E(alt)}" loading="lazy"><h3 class="n-h3" style="margin-top:10px">{E(t)}</h3><p class="n-dek" style="font-size:15px;margin-top:4px">{E(d)}</p></a>""" for h, src, alt, t, d in EXPLORE)}</div>

{note()}
</div>
</div>'''


# ------------------------------------------------------------------ pages

def page(title, desc, path, ld_obj, body):
    return (head(title, desc, path, ld_obj, directory=False) + header('/guests/')
            + '<main id="main" class="n-page">\n' + body + '\n</main>\n' + tail(directory=False))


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


def top(kicker, h1, dek, buttons):
    return f'''  <header style="padding:28px 0 8px;max-width:760px">
    <p class="n-kicker">{kicker}</p>
    <h1 class="n-h1" style="margin-top:8px;font-size:clamp(34px,4.4vw,56px)">{h1}</h1>
    <p class="n-dek" style="margin-top:12px">{dek}</p>
    <div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:18px">{buttons}</div>
  </header>'''


def build_show(slug, show):
    rows = [(g, slug) for g in show['guests']]
    path = f'/guests/{slug}.html'
    companies = list(dict.fromkeys(clean(g['company']) for g in show['guests'] if g.get('company')))
    title = f'The Guest List: {show["show"]} | Operator Network'
    desc = (f'Everyone who has been a guest on the {show["show"]}, newest first, with guests '
            f'from companies like {", ".join(companies[:3])}.')
    other = next(k for k in SHOWS if k != slug)
    btns = (f'<a class="n-btn" href="{E(show["listen_url"])}" target="_blank" rel="noopener">Listen on Substack</a>'
            f'<a class="n-btn line" href="/guests/">All guests</a>'
            f'<a class="n-btn line" href="/guests/{other}.html">{E(SHORT[other])}</a>')
    nums = [tuple(x) for x in show.get('stats', [])]
    body = f'''<div class="n-wrap">
{top(E(show["show"]), 'The Guest List', E(show["dek"]) + ' Everyone who has taken a seat at the table, newest first.', btns)}
  {numbers(nums)}
  {sec('On the show')}
  {guest_list(rows, show_label=False)}
{how_invited()}
{note()}
  <div style="height:48px"></div>
</div>'''
    write(path, page(title, desc, path, ld(f'The Guest List: {show["show"]}', path, rows), body))


def build_index():
    rows = everyone()
    path = '/guests/'
    title = 'The Guest List: Operator Network Podcasts | Operator Network'
    desc = (f'The B2B founders, executives and operators who have been guests on the Operator Network podcasts, '
            f'Stockholm Growth and Fintech and The Belonging Economy, newest first.')
    btns = (f'<a class="n-btn" href="{SUGGEST}" target="_blank" rel="noopener">Suggest a guest</a>'
            + ''.join(f'<a class="n-btn line" href="/guests/{s}.html">{E(SHORT[s])}</a>' for s in SHOWS))
    body = f'''<div class="n-wrap">
{top('Operator Network podcasts', 'The Guest List', 'The operators, founders and executives shaping B2B, fintech and growth in the Nordics, on the record. Newest first.', btns)}
  {numbers(home_numbers())}
  {sec('Everyone on the list')}
  {guest_list(rows)}
  {sec('The Podcasts')}
  {podcasts()}
  {sec(f'The Range of Topics: {len(TOPICS)} and counting')}
  {topics()}
{how_invited()}
  <div style="height:48px"></div>
</div>'''
    write(path, page(title, desc, path, ld('The Guest List: Operator Network Podcasts', path, rows), body))


def build_home():
    p = ROOT / 'index.html'
    s = p.read_text(encoding='utf-8')
    new = f'<!-- HOME:START (built by _tools/build_guest_lists.py) -->\n{front()}\n<!-- HOME:END -->'
    s, n = re.subn(r'<!-- (?:HOME|WRAPPED):START.*?<!-- (?:HOME|WRAPPED):END -->', lambda m: new, s, flags=re.S)
    if not n:
        raise SystemExit('index.html has no <!-- HOME:START --> ... <!-- HOME:END --> markers')
    p.write_text(s, encoding='utf-8')


if __name__ == '__main__':
    for slug, show in SHOWS.items():
        build_show(slug, show)
    build_index()
    build_home()
    print(f'{n_guests()} guests, {len(TOPICS)} topics; guests pages and the homepage front')
