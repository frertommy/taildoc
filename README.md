# taildoc

docs.tail.trade (Vercel project `taildoc`). Merging to `main` puts it live.

## Editing

- Hand-written pages live in **`source.html`**: every `<div class="page" id="...">` is one page. Edit there only.
- Then run `python3 build_pages.py`. It writes everything that is served: `index.html`, `pages/*.html` (one page per
  address, with only that page's content), `pages/*.md` (the same pages as Markdown for AI readers), `sitemap.xml`,
  `search.json`, `llms.txt`, `llms-full.txt` and `vercel.json`. Never edit those by hand.
- Link to another page with `<a href="#" data-page="the-id">`; the build turns it into a real link and fails on a bad id.

## Articles (Learn)

Add `data-kind="article" data-published="YYYY-MM-DD"` to the page div and add its id to `LEARN_ORDER` in
`build_pages.py`. Start with the answer in the first two sentences. Numbers written as `{{WINS}}`, `{{LOSS_MED}}` and so
on are filled in from `reports/season.json`, so they stay current.

## Matchday reports

`python3 matchday.py` reads the public results feed and writes one `reports/<monday>.json` per finished week plus
`reports/season.json`. `build_pages.py` turns them into `/matchday` pages. The `matchday` GitHub Action runs both every
day and commits when something changed. Clubs that are being wound down are listed in `NOT_OPEN` in `matchday.py`:
keep it in step with the Markets page.

`clubs.json` maps each club's ticker to its page on tail.trade (`/analytics/<id>`), so report tables link to it. Add a
line when a club is listed.
