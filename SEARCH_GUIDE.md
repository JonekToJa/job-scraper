# Search guide — sites, filters & best results

How to drive the scraper for your search. **Key idea:** the scrapers don't have their own
filters — each one just walks the pages of whatever results URL you put in
[`config.json`](config.json). So "available filters" means two layers:

1. **Each job board's own URL parameters** — set by running the search *on the site* and copying
   the URL.
2. **App-level filters** in `config.json` + the web UI — applied to everything after scraping.

Your target (what the bundled `config.json` is tuned for): **PM / project management, UX,
customer care, management & general desk roles + some entry-level**, **junior/mid**, **remote or
Poznań**.

---

## The 10 supported sites

Routing is by domain (`utils/map_url_to_scraper.py`).

| Site | Type | Needs Chrome? | Gets all pages? | Honors `max_offer_duration_days`? | For your search |
|---|---|---|---|---|---|
| **pracuj.pl** | General, PL's biggest | ✅ Selenium | ✅ | ❌ — use the site's "last 3 days" URL | ⭐ best |
| **indeed** (pl.indeed.com) | General aggregator | ✅ Selenium | ✅ | ✅ (+ `fromage`) | ⭐ best |
| **jooble** (pl.jooble.org) | General aggregator | ❌ requests | ⚠️ **one page only** | ✅ (+ `date`) | ⭐ good — set `p=` high |
| **OLX** (olx.pl) | General classifieds | ❌ requests (API) | ✅ | ✅ | ⭐ good — lots of entry-level, fiddly setup |
| **nofluffjobs** | IT board w/ Business/PM/UX | ✅ Selenium | ✅ | ❌ — use `sort=newest` | ➖ only its PM/UX/biz categories |
| **theprotocol.it** | IT board w/ business roles | ❌ requests | ✅ | ❌ | ➖ secondary |
| **useme.com** | Freelance project gigs | ❌ requests | ✅ | ✅ | ➖ only if open to freelance |
| **justjoin.it** | Pure IT/dev | ✅ Selenium | ✅ | ✅ | ❌ skip |
| **it.pracuj.pl** | Pure IT/dev | ✅ Selenium | ✅ | ❌ | ❌ skip |
| **bulldogjob.pl** | Pure IT/dev | ✅ requests | ✅ | ❌ | ❌ skip |

Gotchas that bite:
- **Chrome:** Selenium sites need `brew install --cask google-chrome`. Your two best boards
  (pracuj.pl, indeed) need it; jooble + OLX don't.
- **jooble reads only the first page** → load lots at once with a high `p=` (e.g. `p=10000`).
- **theprotocol** appends `&pageNumber=` to your URL, so the URL must already contain a `?`
  (add `?sort=date`) or pagination breaks.

---

## The parameters, by layer

### 1. Per-site URL parameters
- **pracuj.pl** — path segments: `poznan;wp` (city), `;kw` (keyword), a work-mode segment for
  remote, and `ostatnich 3 dni;p,3` (last 3 days). `?rd=30` = radius km. *No date-filter support
  in code → you must use the "last 3 days" segment for freshness.*
- **indeed** — `q=` (keywords), `l=` (location, e.g. `Pozna%C5%84`), `radius=`, `fromage=3` (max
  age days), `sort=date`.
- **jooble** — `ukw=` (keywords), `rgns=` (region), `date=3` (max age), **`p=10000`** (load many).
- **OLX** — use the **API** URL, not the page URL. DevTools → Network → reload olx.pl/praca with
  your filters set → copy the `https://www.olx.pl/api/v1/offers/?offset=...` request. Params:
  `category_id=4` (jobs), `city_id`/`region_id`, `distance=`, `query=`, `sort_by=created_at:desc`.
- **nofluffjobs** — `/pl/<category>?criteria=seniority%3Dtrainee,junior&sort=newest`.
- **theprotocol** — `/filtry/<filters>` + **`?sort=date`**.
- **useme** — `/pl/jobs/category/<name>,<id>/`.

### 2. App-level filters — `config.json` (apply to every site)
- **`keywords_to_pass`** — case-insensitive substring match on the **title**; any hit → the offer
  is skipped and never saved. Bundled value `["programista","developer","deweloper"]` strips
  software-dev noise from the general boards.
- **`max_offer_duration_days`** — only honored by **indeed, jooble, OLX, useme, justjoin.it**.
  For the others, freshness must come from the site's own URL filter.
- **`tag`** — a label per URL; becomes the tag filter in the UI.
- **`export_type`** — keep `"db"` for the tracker UI. **`url`** — only for Google Sheets mode.

### 3. Web UI filters (`make serve`)
- **Status tabs** (New → … → Offer, plus Rejected/Blacklisted/Expired) with live counts.
- **Search box** — title substring. **Tag dropdown** — exact match.
- See [RUN_ON_MAC.md](RUN_ON_MAC.md#the-application-tracker) for the full tracker workflow.

---

## How to get the best results

1. **Lean on the general boards** (pracuj.pl + indeed; then jooble + OLX). Skip justjoin.it /
   it.pracuj.pl / bulldogjob — dev-only noise.
2. **Install Chrome** so pracuj.pl + indeed work. Without it you still get jooble + OLX.
3. **Two angles per need: remote AND Poznań** — they're separate searches on each board. Tag them
   `Remote` vs `Poznań`.
4. **One URL per role keyword** (`product manager`, `UX`, `obsługa klienta`, `manager`…), each
   tagged `PM`/`UX`/`CC` so the tag dropdown becomes a shortlist-by-role.
5. **Freshness:** keep `max_offer_duration_days: 3` for indeed/jooble/OLX; bake "last 3 days" into
   pracuj.pl URLs. Re-run `make scrape` daily — dedup is automatic, so you only see new postings,
   and dead listings get marked **Expired** on each run.
6. **De-noise** with `keywords_to_pass` (already set to drop dev titles). Control seniority via each
   site's own junior/mid filter rather than keywords, so you don't accidentally cut "Senior Manager"
   roles you want.
7. **Daily loop:** `make scrape` → `make serve` → triage by tag/status, ticking jobs as you go.

> The bundled `config.json` is a starting point — site URL schemes drift, so refine each entry by
> running the search on the site and pasting the resulting URL. The author's original IT/Python
> config is preserved in `config.example.json`.
