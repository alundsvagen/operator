#!/usr/bin/env python3
"""Builds about.html: the page an invited guest lands on.

Written about the leaders we invite (never "you"), in the same layout as the
homepage's "The era of the unique point of view" section: Inter, a large
headline on the left, short copy offset to the right, black pill buttons,
with wide bands of bright event photos between sections.
Numbers come from _tools/data/guests.json.

Run from the repo root:   python3 _tools/build_about.py   (then build_chrome.py)
"""
import json
from site_chrome import ROOT, SITE, E, head, header, tail

DATA = json.loads((ROOT / '_tools' / 'data' / 'guests.json').read_text(encoding='utf-8'))
SHOWS = {k: v for k, v in DATA.items() if isinstance(v, dict) and 'guests' in v}
GUESTS = sorted((g for s in SHOWS.values() for g in s['guests']), key=lambda g: g.get('date', ''), reverse=True)
SGF = SHOWS['stockholm-growth-fintech'].get('stats', [])
BANKS = next(((v, l) for v, l in SGF if 'banks' in l), None)
WORK = next((v for v, l in SGF if 'work email' in l), '')
ORGS = next((v for v, l in SGF if l == 'organisations'), '')
STATS_DATE = DATA.get('stats_date', '')
TOTAL = sum(int(v.replace(',', '')) for s in SHOWS.values() for v, l in s.get('stats', []) if l == 'subscribers')
YES = ('mailto:alexandra@alexandrastudio.se?subject=Yes%2C%20I%27d%20like%20to%20join%20the%20podcast'
       '&body=Hi%20Alexandra%2C%0A%0AI%27d%20like%20to%20join.%20A%20topic%20I%20care%20about%3A%20')
ARROW = ('<span aria-hidden="true"><svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
         'stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><line x1="7" y1="17" x2="17" y2="7"/>'
         '<polyline points="7 7 17 7 17 17"/></svg></span>')

CSS = '''<style>
.ab{font-family:Inter,'Helvetica Neue',Arial,sans-serif;color:#0a0a0a}
.ab-band{max-width:1280px;margin:0 auto;padding:0 24px;display:grid;gap:12px}
.ab-band img{width:100%;height:100%;object-fit:cover;border-radius:18px;background:#eee}
.ab-band.hero img{aspect-ratio:21/9;object-position:center 35%}
.ab-band.two{grid-template-columns:1fr 1fr}.ab-band.two img{aspect-ratio:4/3}
.ab-band.three{grid-template-columns:1.3fr 1fr 1fr}.ab-band.three img{aspect-ratio:3/4}
@media(max-width:700px){.ab-band.three{grid-template-columns:1fr 1fr}.ab-band.three img:first-child{grid-column:1/-1;aspect-ratio:4/3}}
.ab-sub{font-size:clamp(18px,1.8vw,24px);color:#555;margin-top:14px;letter-spacing:-.01em}
.ab-lead{font-size:clamp(22px,2.1vw,28px)!important;line-height:1.3!important;font-weight:600;letter-spacing:-.02em}
.ab-items{display:grid;gap:28px 40px;margin-top:8px}
@media(min-width:640px){.ab-items{grid-template-columns:1fr 1fr}}
.ab-items h3{font-size:19px;font-weight:600;letter-spacing:-.01em}
.ab-items p{font-size:17px!important;line-height:1.5;color:#444;margin-top:6px!important}
.ab-nums{display:grid;grid-template-columns:1fr 1fr;gap:36px 40px;margin-top:8px}
.ab-nums b{display:block;font-size:clamp(44px,5vw,68px);font-weight:600;letter-spacing:-.04em;line-height:1}
.ab-nums span{display:block;font-size:16px;color:#555;margin-top:8px}
.ab-note{font-size:14px!important;color:#777;margin-top:24px!important}
.ab-names{display:flex;flex-wrap:wrap;gap:10px;margin:4px 0 0;padding:0;list-style:none}
.ab-names li{border:1px solid #e3e3e3;border-radius:999px;padding:9px 16px;font-size:16px;font-weight:600}
.ab-names li span{font-weight:400;color:#777;margin-left:6px}
.ab-link{display:inline-block;margin-top:22px;font-size:17px;text-decoration:underline;text-underline-offset:4px}
.ab-pills{display:flex;flex-wrap:wrap;gap:10px;margin-top:34px}
.ab-pills .n-pill{margin-top:0}
.n-pill.line{background:#fff;color:#0a0a0a;border:1px solid #0a0a0a}
.n-pill.line span{background:#0a0a0a;color:#fff}
.ab-keys{list-style:none;margin:0;padding:0;counter-reset:k}
.ab-keys li{display:grid;grid-template-columns:56px 1fr;gap:0 16px;padding:28px 0;border-top:1px solid #e3e3e3}
.ab-keys li:last-child{border-bottom:1px solid #e3e3e3}
.ab-keys li::before{counter-increment:k;content:"0" counter(k);font-size:15px;font-weight:600;color:#999;padding-top:10px}
.ab-keys h3{font-size:clamp(28px,3.2vw,44px);font-weight:600;line-height:1.08;letter-spacing:-.035em}
.ab-keys p{grid-column:2;font-size:clamp(17px,1.4vw,19px)!important;line-height:1.5;color:#555;margin-top:12px!important;max-width:40em}
.ab-keys-wrap{padding:clamp(24px,4vw,56px) 0 clamp(56px,8vw,112px)}
.ab-keys-wrap .n-kicker{margin-bottom:18px}
</style>'''


def band(kind, photos):
    return (f'<figure class="ab-band {kind}">'
            + ''.join(f'<img src="{s}" alt="{E(a)}" loading="lazy" decoding="async">' for s, a in photos) + '</figure>')


def era(title, body, first=False):
    return f'''  <section class="n-era"{' style="border-top:0;margin-top:0"' if first else ''}>
    <h2 class="n-era-title">{title}</h2>
    <div class="n-era-copy">{body}</div>
  </section>'''


def items(rows):
    return '<div class="ab-items">' + ''.join(f'<div><h3>{E(h)}</h3><p>{E(p)}</p></div>' for h, p in rows) + '</div>'


def build():
    path = '/about.html'
    title = 'About: We Ask Industry Leaders | Operator Network'
    desc = ('We ask industry leaders to speak on the Operator Network podcasts: authentic people with a point of view. '
            'Why their perspective is needed, what visibility does for them and their company, and how it works.')
    ld = {"@context": "https://schema.org", "@type": "AboutPage", "name": "We ask industry leaders", "url": SITE + path,
          "description": desc, "publisher": {"@type": "Organization", "name": "Operator Network", "url": SITE + "/"}}
    names = ''.join(f'<li>{E(g["name"].strip())}<span>{E(g["company"])}</span></li>' for g in GUESTS)
    nums = [(f'{TOTAL:,}', 'subscribers across two shows')]
    if BANKS:
        nums.append(BANKS)
    if WORK:
        nums.append((WORK, 'of subscribers on a work email'))
    if ORGS:
        nums.append((ORGS, 'organisations read Stockholm Growth & Fintech'))
    nums_html = '<div class="ab-nums">' + ''.join(f'<div><b>{E(v)}</b><span>{E(l)}</span></div>' for v, l in nums) + '</div>'

    body = f'''
<main id="main" class="ab">
<div class="n-wrap">
  <section class="n-first" style="padding-bottom:clamp(48px,6vw,80px)">
    <div class="n-first-head">
      <p class="n-kicker">About</p>
      <h1 class="n-first-title" style="font-size:clamp(34px,4.6vw,60px)">We ask industry leaders.</h1>
      <p class="ab-sub">For authentic people with a point of view.</p>
    </div>
  </section>
</div>

{band('hero', [('https://res.cloudinary.com/dxhph3qls/image/upload/v1782802448/pexels-reneterp-12919233_r9as78.jpg', 'A guest with a glass of champagne in conversation at an evening event')])}

<div class="n-wrap">
  <section class="ab-keys-wrap" aria-labelledby="why-asked">
    <p class="n-kicker" id="why-asked">Why we ask</p>
    <ol class="ab-keys">
      <li><h3>We found them, or someone recommended them.</h3><p>Every guest comes to us through our own research or a trusted introduction. Nobody is on the list by accident.</p></li>
      <li><h3>They\u2019re one step from someone we know.</h3><p>Our guests sit close to the network already: a colleague of a former guest, a partner, a peer someone vouched for.</p></li>
      <li><h3>They work in a moving industry, full of complexity and regulation.</h3><p>Finance, fintech and B2B change every quarter. The people who find their way through it have the most to teach.</p></li>
    </ol>
  </section>

{era('Who we ask.', """
      <p class="ab-lead">Not the loudest voices. The most useful ones.</p>
      <p>We invite the people their peers call when something is hard. The ones who built the process, defended it in front of a regulator and rebuilt it when the rules changed.</p>
      <p>A head of AML who knows how guidance plays out on an ordinary Tuesday. An engineer who scaled a payments platform. A founder who has been through the hard version of a funding round.</p>
      <p>When we choose a topic, we ask the person the field would think of first.</p>""", first=True)}
</div>

{band('three', [('/img/room-talk.webp', 'A speaker addressing a seated audience'), ('/img/build-day-1.webp', 'Three builders working through a problem on a laptop'), ('/img/build-day-6.webp', 'A builder presenting at the Build Day')])}

<div class="n-wrap">
{era('Why now.', """
      <p class="ab-lead">Never has a whole industry changed this fast.</p>
      <p>Jobs, teams and entire organisational structures are being redrawn at the same time. What keeps people on top of change this dramatic is each other: the conversations, the shared lessons, the peer who is one call away.</p>
      <p>Visibility has also become one of the clearest signs of who leads a profession. The people others look to are the ones whose thinking they can actually see.</p>
      <p>That is why a human point of view, built over years in the industry, is worth developing, keeping sharp and sharing.</p>""", first=True)}

{era('What it gives<br>the leader.', items([
    ('A name next to the expertise.', 'Proof of how they think, beyond what any CV or title can show.'),
    ('Respect before the first meeting.', 'Peers know their view before they shake hands.'),
    ('Something to share.', 'An episode and an article that are theirs to post and point to.'),
    ('Good company.', 'A place on a guest list of operators, founders and executives across Nordic and European finance.'),
]))}
</div>

{band('two', [('/img/gathering-1.webp', 'Guests talking at an Operator Network gathering'), ('/img/build-day-2.webp', 'Builders and mentors in conversation')])}

<div class="n-wrap">
{era('What it gives<br>their company.', items([
    ('Talent.', 'Strong people want to work where the thinking is sharp.'),
    ('Trust.', 'Customers, partners and regulators trust companies whose people explain their thinking in public.'),
    ('A human face.', 'One honest conversation does more than a brand campaign.'),
    ('Leadership.', 'The company becomes part of the conversation about where its field is going.'),
]), first=True)}

{era('Who listens.', nums_html + f'<p class="ab-note">Counted from the Substack subscriber exports, {E(STATS_DATE)}.</p>')}

{era('In good company.', f'<ul class="ab-names">{names}</ul><a class="ab-link" href="/guests/">See the Guest List</a>')}
</div>

{band('three', [('/img/dinner-table.webp', 'Executives around a long dinner table'), ('/img/gathering-3.webp', 'Guests listening at a gathering'), ('/img/build-day-5.webp', 'Teams presenting their prototypes to the jury')])}

<div class="n-wrap">
{era('How it works.', items([
    ('A topic they care about.', 'Something from their world they would want to talk about anyway.'),
    ('No surprises.', 'Every guest knows who else is in the conversation before saying yes.'),
    ('About 30 minutes.', 'A real conversation, recorded in Stockholm. Stories and opinions, not slides.'),
    ('No sales pitch.', 'Nobody pitches on the show. And anyone can say no, at any point.'),
]) + '<p class="ab-note">The podcasts are produced by <a href="https://alexandrastudio.se/" style="text-decoration:underline">Alexandra Studio</a> and supported by companies who join episodes as named guests. If a company is part of an episode, it is named in the invitation.</p>', first=True)}

{era('Every expert was<br>taught by someone.', f"""
      <p>A manager who took the time. A colleague who shared the shortcut. A talk that changed how they saw the work.</p>
      <p>Our guests are the people who now give that back.</p>
      <div class="ab-pills">
        <a class="n-pill" href="{YES}">Yes, I\u2019d like to join {ARROW}</a>
        <a class="n-pill line" href="/finance-podcast.html">The Finance Podcast {ARROW}</a>
        <a class="n-pill line" href="/sme-podcast.html">The SME Podcast {ARROW}</a>
      </div>""")}
</div>
</main>
'''
    page = (head(title, desc, path, ld, directory=False).replace('</head>', CSS + '\n</head>')
            + header('/about.html') + body + tail(directory=False))
    (ROOT / 'about.html').write_text(page, encoding='utf-8')
    print('built about.html')


if __name__ == '__main__':
    build()
