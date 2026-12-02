# Improvements

## Backlog

### Audit 2026-12-01: how easy the site is to understand (waiting for Andrew to pick)
Measured: every English page reads at grade 2 to 6, so sentence length is fine. What loses people is ideas and choices.
- care-plans.html, faq.html, pricing.html: the site never says what a client pays each month WITHOUT a care plan. "Hosting is included in every plan" and "no extra website bill" leave it open. Needs Andrew's answer, then one plain sentence on pricing and care plans.
- all pages: one action has six names (Book a free call, Get a free quote x9 on pricing, Text Andrew, Have Andrew call me, Send your details, Text Andrew this time). Use one main button everywhere.
- pricing.html: trade words in the package lists (Template-based mobile design, Basic SEO, SEO setup, Copy polish, Full copywriting, 3 concepts, Full file pack, One-page brand guide, Rounds of changes). Rewrite in the Get Found page's plain voice.
- care-plans.html + pricing.html: a care plan ($479/mo) and a website package ($2,000) are both called Growth.
- pricing.html, care-plans.html: on a phone two of three cards hide behind a swipe; the home page stacks all three. Founding offer shows before the normal prices.
- care-plans.html: the Wix line ($24 to $46 a month on top) sits right under "No extra website bill". Move it to the FAQ only.
- contact.html: "Book a call" picks a day and time but only opens a text message. A real booking link (business.booking.url, e.g. a Google Calendar appointment schedule) would make it one tap.
- site-wide: "I" on the home page, "we" on pricing, care plans and town pages.
- es.html, sample.html: both still carry the old three-slider loss calculator.

- 2026-12-01, es.html: still the long version (sample, calculator, estimate, booking). The English home page went live simplified on 2026-12-01; give this the same cut when Andrew asks.

- 2026-11-15, pricing.html: add the 50% deposit links under Launch ($750) and Growth ($1,000) once the payment links exist.
- 2026-11-15, es.html: the care plans page has no Spanish version; the Spanish page only shows "desde $79/mes".

- 2026-12-01, index.html: a vertical (9:16) cut of the intro video for phones and for Facebook/Instagram. The wide video's text gets small on a phone.
- 2026-12-01, index.html: `VideoObject` structured data for the intro video, once it has been live a while.
- 2026-12-01, es.html: a Spanish cut of the intro video.

## Done

- 2026-12-02: Intro video, version 2. Faster (120 bpm instead of 100) with an upbeat soundtrack, a sound for every on-screen moment, and more motion (words slam in, tap ripples, the "Not found" shake, a line drawing through the three steps, checks popping, a progress bar). Same words, prices and length. All times now live in `tools/video/timeline.py`. Why: Andrew found the first soundtrack dull and wanted more stimulation.

- 2026-12-01: Home page simplified and published. Cut from eleven phone screens to about six: hero with one Book a free call button and the intro video, an animated three-step story (people find you, they trust you, they call you), three plain price boxes, a one-tap payback line ("What's one job worth to you?"), the three steps, about, and the call band. The sample site, missed-calls calculator and estimate builder moved to `sample.html`; old `/?b=` pitch links forward there. Why: Andrew said the home page was too hard to understand, and chose showing what a website does over loss-framed (FOMO) calculator options, which he found too aggressive.

- 2026-12-01: Intro video added to the home page under the hero ("The 40-second version."), with its source in `tools/video/` so it can be re-rendered from `offers.json`. Why: Andrew asked for a video for the site; it tells the whole pitch in 40 seconds without pushing the call button down. Loads only on play.

- 2026-11-15: Intro pricing published. Growth $2,000, Premium from $3,500, care plans $79 / $159 / $479 with hosting included, monthly prices only. Removed yearly prices, the first-month-half-off line and the "you pay Wix" wording. Why: Niko's intro pricing and new care plan page.
