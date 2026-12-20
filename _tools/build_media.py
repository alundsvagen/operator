#!/usr/bin/env python3
"""Builds media.html: two tabs, one per podcast.

  The Finance Podcast   Stockholm Growth & Fintech   (media.html#finance)
  The SME Podcast       The Belonging Economy        (media.html#sme)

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
    hidden = ''  # the tab script hides the other panel; without it both show
    return f'''  <section class="n-panel" id="{tid}" role="tabpanel" aria-labelledby="tab-{tid}"{hidden}>
    <p class="n-kicker">{E(ASHOW[code])}</p>
    <h2 class="n-h1" style="margin-top:6px">{E(label)}</h2>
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

    {sec('Articles', show["listen_url"], 'All on Substack')}
    <div class="n-rail-grid">{arts}</div>
  </section>'''


TAB_JS = '''<script>
(function(){
  var root=document.getElementById('mediaTabs'); if(!root) return;
  root.classList.add('js-tabs');
  var tabs=[].slice.call(root.querySelectorAll('[role="tab"]'));
  function show(id, push){
    tabs.forEach(function(t){
      var on=t.getAttribute('aria-controls')===id;
      t.setAttribute('aria-selected', on?'true':'false'); t.tabIndex=on?0:-1;
      document.getElementById(t.getAttribute('aria-controls')).hidden=!on;
    });
    if(push) history.replaceState(null,'','#'+id);
  }
  tabs.forEach(function(t,i){
    t.addEventListener('click',function(){show(t.getAttribute('aria-controls'),true);});
    t.addEventListener('keydown',function(e){
      if(e.key!=='ArrowRight'&&e.key!=='ArrowLeft') return;
      var n=tabs[(i+(e.key==='ArrowRight'?1:tabs.length-1))%tabs.length]; n.focus(); n.click();
    });
  });
  var h=(location.hash||'').slice(1);
  show(tabs.some(function(t){return t.getAttribute('aria-controls')===h;})?h:tabs[0].getAttribute('aria-controls'),false);
  window.addEventListener('hashchange',function(){var x=location.hash.slice(1);if(document.getElementById(x)&&x!=='mediaTabs')show(x,false);});
})();
</script>'''


def build():
    path = '/media.html'
    title = 'Media: The Finance Podcast and The SME Podcast | Operator Network'
    desc = ('The Operator Network podcasts: The Finance Podcast (Stockholm Growth & Fintech) and The SME Podcast '
            '(The Belonging Economy). Media kits, guest lists and articles.')
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Operator Network media",
          "url": SITE + path, "description": desc,
          "hasPart": [{"@type": "PodcastSeries", "name": ASHOW[code], "alternateName": label,
                       "url": SHOWS[slug]['listen_url']} for _, label, slug, code, _, _ in TABS]}
    tabs = ''
    for i, (tid, label, *_rest) in enumerate(TABS):
        extra = '' if i == 0 else ' tabindex="-1"'
        tabs += (f'<button class="n-tab" type="button" role="tab" id="tab-{tid}" aria-controls="{tid}" '
                 f'aria-selected="{"true" if i == 0 else "false"}"{extra}>{E(label)}</button>')
    panels = '\n'.join(panel(*t, first=(i == 0)) for i, t in enumerate(TABS))
    page = head(title, desc, path, ld, directory=False) + header('/media.html') + f'''
<main id="main" class="n-page">
<div class="n-wrap" style="padding-bottom:48px">
  <header style="padding:28px 0 0;max-width:760px">
    <p class="n-kicker">Media</p>
    <h1 class="n-h1" style="margin-top:8px;font-size:clamp(34px,4.4vw,56px)">Our podcasts</h1>
    <p class="n-dek" style="margin-top:12px">Two shows where Stockholm\u2019s operators tell the stories behind what they built. Produced by <a class="n-link" href="https://alexandrastudio.se/">Alexandra Studio</a>, supported by companies who join as named guests.</p>
  </header>
  <div id="mediaTabs">
    <div class="n-tabs" role="tablist" aria-label="Podcasts">{tabs}</div>
{panels}
  </div>
  <div class="n-note">
    <div><p class="n-h3">Want a seat at the table?</p>
    <p class="n-dek" style="margin-top:4px">Join Stockholm\u2019s B2B operators, founders and executives.</p></div>
    <a class="n-btn" href="{MEM}" target="_blank" rel="noopener">Join the membership</a>
  </div>
</div>
</main>
{TAB_JS}
''' + tail(directory=False)
    (ROOT / 'media.html').write_text(page, encoding='utf-8')
    print('built media.html')


if __name__ == '__main__':
    build()
