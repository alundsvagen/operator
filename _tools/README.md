# How theoperatornetwork.se is built

The site is static HTML on GitHub Pages (repo `alundsvagen/operator`). Pushing to
`main` publishes it within a couple of minutes. Most pages are generated from the
JSON files in `_tools/data/` by the Python scripts in `_tools/`. **Edit the data,
not the generated HTML**: a rebuild overwrites hand edits to generated pages.

## Data files (what to update)

| File | What it holds | Shows up on |
|---|---|---|
| `data/guests.json` | Per show (`stockholm-growth-fintech` = The Finance Podcast, `belonging-economy` = The SME Podcast): `guests` (newest first), `stats` (media kit numbers), `dek`, `listen_url`; top-level `stats_date` | Guest ticker on every page, homepage, `/guests/`, both podcast pages, About |
| `data/articles.json` | Published Substack articles: `show` (`sgf`/`be`), `title`, `url`, `date` (YYYY-MM-DD), `dek`, `image` | Homepage Latest Articles, podcast pages, the "Read" strip on every page |
| `data/topics.json` | Topics covered: `title`, `show`, `url` | Homepage and `/guests/` topic index |
| `data/fintech-companies.csv`, `network-companies.csv`, `trending.csv`, `company-research*.csv` | Company Directory | `/trending.html`, `/fintech-company/`, `/fintech-companies/`, `/fintech-awards.html` |

A guest entry:

```json
{
 "name": "Jan Korte",
 "company": "Handelskammer Hamburg",
 "company_url": "https://handelskammer-hamburg.de",
 "episode": "Opportunities for Nordic Fintechs in Hamburg",
 "episode_url": "https://stockholmgrowthfintech.substack.com/p/opportunities-for-nordic-fintechs",
 "date": "2026-12-13",
 "photo": ""
}
```

Rules:

- **Only live episodes and published articles.** No upcoming guests, recordings or
  drafts on the site. A guest goes on the list the day their episode is live.
- **Company = a proper name** ("Handelskammer Hamburg", "Coinmotion"), never a
  domain ("coinmotion.com") or a slug ("Handelskammer-hamburg").
- **`episode_url` = that episode's own Substack post**, not the publication's homepage.
  `episode` = the post's title.
- **`photo`**: only with the guest's permission. Save as `img/guests/<first-last>.webp`,
  square, at least 400×400, face centred; set `"photo": "/img/guests/<first-last>.webp"`.
  The site shows it as a black-and-white circle.
- **Stats**: copy from the Substack subscriber export; keep the label wording
  (`subscribers`, `on a work email`, `organisations`, `readers at N banks`,
  `opened an issue in the last 30 days`) and update `stats_date`.
- Never show a guest count anywhere.

## Build (always in this order, from the repo root)

```
python3 _tools/build_chrome.py        # masthead first, so the builders copy the current one
python3 _tools/build_guest_lists.py   # homepage front, /guests/
python3 _tools/build_database.py      # Company Directory
python3 _tools/build_media.py         # finance-podcast.html, sme-podcast.html
python3 _tools/build_about.py         # about.html
python3 _tools/build_chrome.py        # masthead, guest ticker and "Read" strip on every page
```

## Pages edited by hand (not generated)

These carry their own numbers and copy; update them by hand when the media kit changes:

- `stockholm-growth-fintech-newsletter.html` (Finance Podcast media kit: subscribers,
  banks table, open rates)
- `belonging-economy-podcast.html` (SME Podcast media kit)
- `events.html`, `build-day.html`, `cfo-breakfast.html`, `end-of-year-tech-demo-2026.html`
  (past events; It Happened)
- On alexandrastudio.se (repo `alundsvagen/alexandrastudio`): `fintech-go-to-market.html`
  and `_tools/data/newsletter-stats.json` repeat the subscriber numbers.

## Publishing

Work on a branch, run the build, check that no link is broken, then merge to `main`.
