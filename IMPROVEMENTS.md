# Improvements

## Backlog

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
