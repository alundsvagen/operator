#!/usr/bin/env python3
"""Builds about.html: the page an invited guest lands on.

It speaks to someone who has just been asked onto one of the podcasts (picture
a Head of AML): why their knowledge matters, why visibility is good for them
and for their company, and why they were the obvious person to ask.
Styled like the article pages (/articles.css), with bright event photos.

Run from the repo root:   python3 _tools/build_about.py   (then build_chrome.py)
"""
import json
from site_chrome import ROOT, SITE, E, head, header, tail

DATA = json.loads((ROOT / '_tools' / 'data' / 'guests.json').read_text(encoding='utf-8'))
SHOWS = {k: v for k, v in DATA.items() if isinstance(v, dict) and 'guests' in v}
GUESTS = sorted((g for s in SHOWS.values() for g in s['guests']), key=lambda g: g.get('date', ''), reverse=True)
SGF = dict((l, v) for v, l in SHOWS['stockholm-growth-fintech'].get('stats', []))
BANKS = next(((v, l) for v, l in SHOWS['stockholm-growth-fintech'].get('stats', []) if 'banks' in l), ('', ''))
WORK = SGF.get('on a work email', '')
ORGS = SGF.get('organisations', '')
STATS_DATE = DATA.get('stats_date', '')
TOTAL = sum(int(v.replace(',', '')) for s in SHOWS.values() for v, l in s.get('stats', []) if l == 'subscribers')
YES = ('mailto:alexandra@alexandrastudio.se?subject=Yes%2C%20I%27d%20like%20to%20join%20the%20podcast'
       '&body=Hi%20Alexandra%2C%0A%0AI%27d%20like%20to%20join.%20A%20topic%20I%20care%20about%3A%20')

CSS = '''<style>
/* About page: the article layout with wide photo bands between sections */
.about-band{max-width:1180px;margin:34px auto;padding:0 24px;display:grid;gap:12px}
.about-band img{width:100%;height:100%;object-fit:cover;border-radius:18px;background:#eee}
.about-band.two{grid-template-columns:1fr 1fr}
.about-band.three{grid-template-columns:1.3fr 1fr 1fr}
.about-band.hero img{aspect-ratio:21/9;object-position:center 35%}
.about-band.two img{aspect-ratio:4/3}
.about-band.three img{aspect-ratio:3/4}
.about-band figcaption{grid-column:1/-1;font-size:.85rem;color:#737373;margin-top:-2px}
@media(max-width:700px){.about-band.two,.about-band.three{grid-template-columns:1fr 1fr}.about-band.three img:first-child{grid-column:1/-1;aspect-ratio:4/3}}
.about-quote{font-size:clamp(1.5rem,2.6vw,2.1rem);line-height:1.25;font-weight:700;letter-spacing:-.02em;margin:34px 0;padding-left:20px;border-left:4px solid #0a0a0a}
.post-body ul.about-names{display:flex;flex-wrap:wrap;gap:8px 10px;margin:16px 0 8px;padding:0;list-style:none}
.post-body ul.about-names li{margin:0}
.post-body ul.about-names li::marker{content:''}
.about-names li{border:1px solid #e5e5e5;border-radius:999px;padding:7px 14px;font-weight:600;font-size:.95rem}
.about-names li span{font-weight:400;color:#737373;margin-left:6px}
.about-cta{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px}
.about-cta a{display:inline-flex;align-items:center;padding:12px 20px;border-radius:999px;font-weight:600;font-size:.95rem}
.about-cta .dark{background:#0a0a0a;color:#fff}
.about-cta .line{border:1px solid #0a0a0a;color:#0a0a0a}
.post-callout.is-dark .about-cta a.light{background:#fff;color:#0a0a0a}
</style>'''


def band(kind, photos, caption=''):
    imgs = ''.join(f'<img src="{s}" alt="{E(a)}" loading="lazy" decoding="async">' for s, a in photos)
    cap = f'<figcaption>{E(caption)}</figcaption>' if caption else ''
    return f'<figure class="about-band {kind}">{imgs}{cap}</figure>'


def build():
    path = '/about.html'
    title = 'About: We Ask Industry Leaders | Operator Network'
    desc = ('We ask industry leaders to speak on the Operator Network podcasts: authentic people with a point of view. '
            'Why their perspective is needed, what visibility does for them and their company, and how it works.')
    ld = {"@context": "https://schema.org", "@type": "AboutPage", "name": "We ask industry leaders", "url": SITE + path,
          "description": desc, "publisher": {"@type": "Organization", "name": "Operator Network", "url": SITE + "/"}}
    names = ''.join(f'<li>{E(g["name"].strip())}<span>{E(g["company"])}</span></li>' for g in GUESTS)
    page = head(title, desc, path, ld, directory=False).replace('</head>', '<link rel="stylesheet" href="/articles.css">\n' + CSS + '\n</head>') \
        + header('/about.html') + f'''
<main id="main">
<article class="post">

  <div class="post-wrap">
    <nav class="post-crumbs" aria-label="Breadcrumb">
      <ol>
        <li><a href="/">Operator Network</a></li>
        <li aria-current="page">About</li>
      </ol>
    </nav>
    <header class="post-head">
      <p class="post-kicker">About</p>
      <h1>We ask industry leaders</h1>
      <p class="post-dek">This is for authentic people with a point of view: the practitioners who know how their field really works. Here is who we invite, why their perspective matters beyond their own team, and what speaking does for them and for their company.</p>
      <p class="post-meta">
        <span>By <strong>Alexandra Grisanti</strong>, host</span>
        <span>Updated <time datetime="2026-12-20">20 December 2026</time></span>
        <span>4 min read</span>
      </p>
    </header>
  </div>

  {band('hero', [('https://res.cloudinary.com/dxhph3qls/image/upload/v1782802448/pexels-reneterp-12919233_r9as78.jpg', 'A guest with a glass of champagne in conversation at an evening event')])}

  <div class="post-wrap">
    <section class="post-answer" aria-labelledby="short-answer">
      <h2 id="short-answer">The short answer</h2>
      <p>Our guests do the work that others only write about. They know how the rules play out on an ordinary Tuesday, in a real organisation, with real customers and real consequences. That knowledge rarely leaves the building, and the industry is poorer for it.</p>
      <p>One conversation on the record puts a leader\u2019s perspective in front of <strong>{TOTAL:,} subscribers</strong> across Nordic finance and B2B, almost all of them on a work email. It takes about half an hour, there is no sales pitch, and every guest knows who else is in the conversation before saying yes.</p>
    </section>
  </div>

  <div class="post-wrap post-body">

    <h2 id="who-we-ask">Who we ask</h2>
    <p>We don't invite people because of their follower count. We invite the people their peers call when something is hard: the ones who have built the process, defended it in front of a regulator and rebuilt it when the rules changed.</p>
    <p>Think of anti-money laundering. Regulation moves faster than any handbook, and every institution reads it a little differently. The people who know what actually works, what the guidance means in practice and where the real risks hide are the heads of AML, compliance, risk and fraud who live with it every day. Their peers rarely get to hear them think out loud. That is the conversation we want to record.</p>
    <p>The same is true for the engineer who has scaled a payments platform, the product lead who launched in three markets, the founder who has been through the hard version of a funding round. When we choose a topic, we ask the person the field would think of first.</p>

    <p class="about-quote">A leader\u2019s experience is the industry\u2019s knowledge. Most of it has never been written down.</p>

  </div>

  {band('three', [('/img/room-talk.webp', 'A speaker addressing a seated audience'), ('/img/build-day-1.webp', 'Three builders working through a problem on a laptop'), ('/img/build-day-6.webp', 'A builder presenting at the Build Day')])}

  <div class="post-wrap post-body">

    <h2 id="why-now">Why it matters now</h2>
    <p>Feeds are filling up with automated, generic content. Anyone can publish a polished post about regulation in seconds. What nobody can generate is judgment earned over years in the job, and readers can tell the difference. The voices people trust in 2027 will be the practitioners who were willing to speak plainly.</p>
    <p>Every field also needs people who carry it forward. The next generation of AML analysts, risk managers and product leads learns from today\u2019s leaders. An episode passes that knowledge on to people the speaker will never meet, and makes them the person someone remembers when they are stuck.</p>

    <h2 id="for-leaders">What it does for the leader</h2>
    <ul>
      <li><strong>A name next to the expertise.</strong> A recorded conversation is lasting proof of how someone thinks, in a way a CV or job title can\u2019t show.</li>
      <li><strong>Peers who know their view before they meet.</strong> The next conference panel, advisory seat or hard conversation starts from respect.</li>
      <li><strong>Something to share.</strong> The episode and articles are theirs to post, send and point to.</li>
      <li><strong>Good company.</strong> A place on a guest list of operators, founders and executives from across Nordic and European finance.</li>
    </ul>

  </div>

  {band('two', [('/img/gathering-1.webp', 'Guests talking at an Operator Network gathering'), ('/img/build-day-2.webp', 'Builders and mentors in conversation')])}

  <div class="post-wrap post-body">

    <h2 id="for-the-company">What it does for their company</h2>
    <p>When an expert speaks openly about their field, it reflects on the organisation behind them.</p>
    <ul>
      <li><strong>Talent.</strong> Skilled people want to work where the thinking is sharp. Hearing a head of function speak clearly about hard problems is one of the strongest signals a candidate gets.</li>
      <li><strong>Trust.</strong> Customers, partners and regulators trust organisations whose people explain their thinking in public, not only in documents.</li>
      <li><strong>A human face.</strong> Behind every compliant, careful company there are people who care. An honest conversation shows that better than a brand campaign.</li>
      <li><strong>Leadership in the field.</strong> The company becomes associated with the conversation about where its field is going, not just with following it.</li>
    </ul>

    <h2 id="who-listens">Who listens</h2>
    <p>The two shows reach {TOTAL:,} subscribers. Stockholm Growth &amp; Fintech alone has <strong>{BANKS[0]} {BANKS[1]}</strong>, and {WORK} of subscribers use a work email address. They are our guests\u2019 peers, future colleagues and the people who will cite them.</p>
    <div class="post-stats">
      <div class="post-stat"><b>{TOTAL:,}</b><span>subscribers across two shows</span></div>
      <div class="post-stat"><b>{BANKS[0]}</b><span>{BANKS[1]}</span></div>
      <div class="post-stat"><b>{WORK}</b><span>on a work email</span></div>
      <div class="post-stat"><b>{ORGS}</b><span>organisations reading Stockholm Growth &amp; Fintech</span></div>
    </div>
    <p style="font-size:.9rem;color:#737373">Counted from the Substack subscriber exports, {STATS_DATE}.</p>

    <h2 id="company">In good company</h2>
    <p>Recent guests on the list:</p>
    <ul class="about-names">{names}</ul>
    <p><a href="/guests/">See the full Guest List</a></p>

  </div>

  {band('three', [('/img/dinner-table.webp', 'Executives around a long dinner table'), ('/img/gathering-3.webp', 'Guests listening at a gathering'), ('/img/build-day-5.webp', 'Teams presenting their prototypes to the jury')])}

  <div class="post-wrap post-body">

    <h2 id="how">How it works</h2>
    <div class="post-split">
      <div><span class="tag">01</span><h3>A topic they care about</h3><p>We pick something from the guest\u2019s world that they would want to talk about anyway.</p></div>
      <div><span class="tag">02</span><h3>No surprises</h3><p>Every guest knows who else is in the conversation before saying yes. Everyone is named in the invitation.</p></div>
      <div><span class="tag">03</span><h3>About 30 minutes</h3><p>A real conversation, recorded in Stockholm. Stories and opinions, not slides.</p></div>
      <div><span class="tag">04</span><h3>No sales pitch</h3><p>Nobody pitches on the show. And anyone can say no, at any point.</p></div>
    </div>
    <p>The podcasts are produced by <a href="https://alexandrastudio.se/">Alexandra Studio</a> and supported by companies who join episodes as named guests. If a company is part of an episode, it is named in the invitation.</p>

    <div class="post-callout is-dark">
      <h3>Every expert was taught by someone</h3>
      <p>A manager who took the time, a colleague who shared the shortcut, a speaker whose talk changed how they saw the work. Our guests are the people who now give that back.</p>
      <div class="about-cta">
        <a class="light" href="{YES}">Yes, I'd like to join</a>
        <a class="line" style="color:#fff;border-color:rgba(255,255,255,.5)" href="/finance-podcast.html">Listen to The Finance Podcast</a>
        <a class="line" style="color:#fff;border-color:rgba(255,255,255,.5)" href="/sme-podcast.html">Listen to The SME Podcast</a>
      </div>
    </div>

  </div>
</article>
</main>
''' + tail(directory=False)
    (ROOT / 'about.html').write_text(page, encoding='utf-8')
    print('built about.html')


if __name__ == '__main__':
    build()
