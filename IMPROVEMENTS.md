# Improvements

## Backlog

- 2026-12-01, index.html: STAGED on branch `simplify-home`, waiting for Andrew's OK. Home page cut to five sections (hero with the video, three prices, three steps, about, call band). Added a three-step animated story (found, trusted, called) between the hero and the prices, and a one-tap payback line under the prices; Andrew turned down the loss-framed calculator options as too aggressive. Sample site, calculator and estimate builder moved to a new `sample.html`; old `/?b=` pitch links forward there. Why: Andrew said the home page was too hard to understand, mainly the calculator and sample site.
- 2026-12-01, es.html: still the long version (sample, calculator, estimate, booking). Give it the same five-section cut if the English one goes live.

- 2026-11-15, pricing.html: add the 50% deposit links under Launch ($750) and Growth ($1,000) once the payment links exist.
- 2026-11-15, es.html: the care plans page has no Spanish version; the Spanish page only shows "desde $79/mes".

- 2026-12-01, index.html: a vertical (9:16) cut of the intro video for phones and for Facebook/Instagram. The wide video's text gets small on a phone.
- 2026-12-01, index.html: `VideoObject` structured data for the intro video, once it has been live a while.
- 2026-12-01, es.html: a Spanish cut of the intro video.

## Done

- 2026-12-01: Intro video added to the home page under the hero ("The 40-second version."), with its source in `tools/video/` so it can be re-rendered from `offers.json`. Why: Andrew asked for a video for the site; it tells the whole pitch in 40 seconds without pushing the call button down. Loads only on play.

- 2026-11-15: Intro pricing published. Growth $2,000, Premium from $3,500, care plans $79 / $159 / $479 with hosting included, monthly prices only. Removed yearly prices, the first-month-half-off line and the "you pay Wix" wording. Why: Niko's intro pricing and new care plan page.
