#!/usr/bin/env python3
"""Puts the shared masthead and the article rail on every page.

  masthead   black bar: date and Stockholm time, the Operator Network logo,
             Join the membership, the nav, and a ticker of guests
             (from _tools/data/guests.json)
  rail       "Read" before the footer: four articles from the two newsletters
             (_tools/data/articles.json), a different mix on each page

Run LAST, after the other builders, from the repo root:
    python3 _tools/build_guest_lists.py
    python3 _tools/build_database.py
    python3 _tools/build_media.py
    python3 _tools/build_about.py
    python3 _tools/build_chrome.py
Styles: /news.css.
"""
import datetime, html, json, random, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = html.escape
GUESTS = json.loads((ROOT / '_tools' / 'data' / 'guests.json').read_text(encoding='utf-8'))
ARTICLES = json.loads((ROOT / '_tools' / 'data' / 'articles.json').read_text(encoding='utf-8'))
MEM = 'https://form.fillout.com/t/8Kw4Rm7shNus'
SHOW = {'sgf': 'Stockholm Growth & Fintech', 'be': 'The Belonging Economy'}
SKIP = {'apply.html', 'conversations.html'}          # redirect stubs


def clean(s):
    return re.sub(r'[\u200b-\u200f\u2060\ufeff]', '', s or '').strip()


def nice(iso):
    d = datetime.date.fromisoformat(iso)
    return f'{d.day} {d:%b %Y}'


def ticker():
    rows = [g for s in GUESTS.values() if isinstance(s, dict) and 'guests' in s for g in s['guests']]
    rows.sort(key=lambda g: g.get('date', ''), reverse=True)
    items = ''.join(f'<a href="/guests/">{E(clean(g["name"]))}<span>{E(clean(g["company"]))}</span></a>' for g in rows)
    copy = items.replace('<a href', '<a tabindex="-1" aria-hidden="true" href')
    return f'''  <div class="mast-ticker">
    <div class="mast-in mast-ticker-in">
      <a class="mast-ticker-label" href="/guests/">On the Guest List</a>
      <div class="mast-ticker-mask"><div class="mast-ticker-track">{items}{copy}</div></div>
    </div>
  </div>'''


def masthead():
    return f'''<header class="mast">
  <div class="mast-bar">
    <div class="mast-in">
      <div class="mast-top">
        <p class="mast-date" id="mastDate">Stockholm<span>The Operator Network</span></p>
        <a href="/" class="mast-logo" aria-label="Operator Network, home">Operator Network</a>
        <a href="{MEM}" target="_blank" rel="noopener" class="mast-join">Join the membership</a>
      </div>
      <nav class="mast-nav" aria-label="Main">
        <a href="/trending.html">Company Directory</a>
        <a href="/finance-podcast.html">The Finance Podcast</a>
        <a href="/sme-podcast.html">The SME Podcast</a>
        <a href="/about.html">About</a>
      </nav>
    </div>
  </div>
{ticker()}
  <script>(function(){{try{{var d=new Date(),tz='Europe/Stockholm',el=document.getElementById('mastDate');
    var day=d.toLocaleDateString('en-US',{{weekday:'long',month:'long',day:'numeric',year:'numeric',timeZone:tz}});
    var t=d.toLocaleTimeString('en-GB',{{hour:'2-digit',minute:'2-digit',timeZone:tz}});
    el.innerHTML=day+'<span>Stockholm, '+t+'</span>';}}catch(e){{}}
    var m=document.currentScript.parentNode,on=false;
    function f(){{var y=window.scrollY,c=on?y>8:y>120;if(c!==on){{on=c;m.classList.toggle('is-compact',c);}}}}
    window.addEventListener('scroll',f,{{passive:true}});f();}})();</script>
</header>'''


def article_card(a, size='s'):
    img = (f'<img class="n-img" src="{E(a["image"])}" alt="" loading="lazy" decoding="async">' if a.get('image')
           else f'<div class="n-noimg"><span>{E(SHOW[a["show"]])}</span></div>')
    return (f'<a class="n-hover n-art" href="{E(a["url"])}" target="_blank" rel="noopener">{img}'
            f'<p class="n-kicker mute" style="margin-top:10px">{E(SHOW[a["show"]])}</p>'
            f'<h3 class="n-h3" style="margin-top:4px">{E(a["title"])}</h3>'
            f'<p class="n-meta" style="margin-top:6px">{nice(a["date"])}</p></a>')


def rail(path):
    picks = random.Random(path).sample(ARTICLES, 4)
    cards = ''.join(article_card(a) for a in picks)
    return f'''<!-- ARTICLES:START (built by _tools/build_chrome.py) -->
<aside class="n-rail" aria-labelledby="rail-title">
  <div class="n-wrap">
    <div class="n-sec"><h2 id="rail-title">Read</h2><a class="n-meta n-link" href="/finance-podcast.html#articles">All articles</a></div>
    <div class="n-rail-grid">{cards}</div>
  </div>
</aside>
<!-- ARTICLES:END -->'''


def current(mast, rel):
    """Mark the nav link for the section this page belongs to."""
    if rel == 'about.html':
        href = '/about.html'
    elif rel == 'trending.html' or rel.startswith(('fintech-company/', 'fintech-companies/')) or rel == 'fintech-awards.html':
        href = '/trending.html'
    elif rel in ('finance-podcast.html', 'sme-podcast.html'):
        href = '/' + rel
    else:
        return mast
    return mast.replace(f'<a href="{href}">', f'<a href="{href}" aria-current="page">', 1)


def main():
    mast = masthead()
    n = 0
    for f in sorted(ROOT.rglob('*.html')):
        rel = f.relative_to(ROOT).as_posix()
        if rel.startswith(('.git/', '_tools/')) or rel in SKIP:
            continue
        s = f.read_text(encoding='utf-8')
        if '<header class="mast">' not in s:
            continue
        o = s
        s = re.sub(r'<header class="mast">.*?</header>', lambda m: current(mast, rel), s, count=1, flags=re.S)
        s = re.sub(r'\n?<!-- ARTICLES:START.*?<!-- ARTICLES:END -->\n?', '\n', s, flags=re.S)
        if rel != 'index.html':
            s = re.sub(r'(\n?<footer)', lambda m: '\n' + rail('/' + rel) + m.group(1), s, count=1)
        if s != o:
            f.write_text(s, encoding='utf-8')
            n += 1
    print(f'masthead and article rail on {n} pages')


if __name__ == '__main__':
    main()
