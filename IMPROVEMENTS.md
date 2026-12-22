# Improvements

## Backlog

- 2026-12-03, contact.html: add an option named exactly "Ads" to the Wix quote form's "What do you need?" field (Wix dashboard, Forms). `?need=ads` already ticks it once it exists; until then the ad plans go into the message box.


- 2026-12-02, privacy-policy.html: still says "we" (left alone on purpose, it is a legal page).

- 2026-11-15, pricing.html: add the 50% deposit links under Launch ($750) and Growth ($1,000) once the payment links exist.
- 2026-11-15, es.html: the care plans page has no Spanish version; the Spanish page only shows "desde $79/mes".

- 2026-12-01, index.html: `VideoObject` structured data for the intro video, once it has been live a while.
- 2026-12-01, es.html: a Spanish cut of the intro video.

## Done

- 2026-12-22, home (EN + ES), package cards, sitewide color and headings: redesign. Home went from six sections to four. The hero is now a van and a phone that take the visitor's own business name, which also goes into the typed text message and the sample page. The three packages are on the home page as cards with one little page per page you get; the recommended one is filled yellow. The steps, the about section and the closing band became one text thread. The video moved from the hero to a button. Yellow for the main button and Big Shoulders for headings on every page. Fixed: reply time promised twice in the closing band, two gray sections in a row, the payback box sitting alone at half width, "Pricing" written twice at the top of the pricing page, the first payment step out of line, Care Plans / Get Found capitals. Why: Niko asked for a full redesign with less to read, better package cards and motion.

- 2026-12-07: Intro video, version 3. Slow, one idea per screen, narrator voice, new code-made music (dark minor key into a warm build with rising notes). Text-first ending (Text Andrew 312-600-0590, under an hour, 7 AM to 9 PM), contractors first, no prices, no roofer ("someone needs what you do"). Phones now get a vertical cut. Source rewritten in `tools/video/`. Why: the old one said Book a free call and 24 hours, and Niko wanted it slower with new music.

- 2026-12-07, sitewide (EN + ES): text first. Main button on phones is "Text Andrew" (sms with a typed hello, matching the town or trade); on computers the number is set big ("Text 312-600-0590"); the quote form is the second option everywhere and sits right under it on the contact page, with the consent line. Call-time picker and the contractors sticky bar removed; every "Book a free call" line replaced. Intro video and og-image re-made with the new button. Google Ads conversions on text taps, call taps and the thank-you page are tested. Why: Andrew's call, people text faster than they book.
- 2026-12-07, contractors.html: text-first on phones (Text Andrew button with pre-filled text, sticky bar Call + Text Andrew), consent line under form. Why: contractors on phones text faster than they fill forms (Andrew's call).
- 2026-12-07, sitewide: reply promise changed from "within 24 hours" to "in under an hour, 7 AM to 9 PM" (offers.json replyTime, EN + ES, town meta). Why: speed to lead.

- 2026-12-06, pricing, es, sample pages, FAQ, care plans, South Elgin: founding offer is now in return for a case study (no Google review) and shows its end (3 clients or Jan 31, 2027) next to the spots counter; ownership line is Andrew's exact words ("Your domain is in your name. I host the site while you're on a care plan. Leave anytime with your files."); "For a website, that's your only monthly bill." Why: Andrew's 2026-12-05 audit.

- 2026-12-04, all pages: tune-up. Town pages and Get Found now use plain words ("your Google Maps listing", "web address", "I write all the words") instead of Google Business Profile, SEO, domain, copywriting and retainer; Get Found's closing line says "I" not "we". The video poster (the biggest thing on the home page's first screen) went from 72 KB to 37 KB. Unused styles from the old calculator, swipe row and Wix box are gone, pixel-checked on every page. Removed leftover files from the abandoned Cloudflare setup and the color picker (palette-preview.html, wrangler.jsonc, .assetsignore, tools/looks.py). robots.txt now keeps the source folders out of Google. The video play button reads its full label to screen readers. Why: Niko asked for a re-audit for speed and looks; the site already scored 98 to 100 on speed, so this is cleanup, not a redesign.

- 2026-12-03: Clarity pass with Ads in the mix (Niko asked for 9/10 "easy to understand"). Home: new headline and lede that say all three things I do; "What it costs" became "What I do." with three boxes (Website paid once, Care plan monthly with every site, Ads monthly and optional) and moved above the story; founding stamp off the home page. Pricing: nav and breadcrumb say "Pricing", new lede, Step 1 / Step 2 / Optional / Optional labels, "When you pay for your website." moved next to the website steps, Ads after it. es.html headline and lede match. No prices changed, no bundles. Why: a visitor couldn't tell from the home page that ads exist, and the pricing page mixed one-time, monthly and optional costs without saying which was which.

- 2026-12-03: Ads service added. Pricing page: new Ads section after the care plan (Ads Starter $349/mo + $500 setup, Ads Growth $599/mo + $750 setup, ad-budget box, 3-month fine print) and a jump menu (Websites, Care plan, Ads, Extras); new meta description. Home and es.html: one Ads line under the prices. FAQ: six ads answers in a new Ads group. es.html: the same section in Spanish with the six FAQs. `?need=ads` on the contact page. Copy says "I" and buttons say "Book a free call" (site rules). Why: Niko now sells ad management.

- 2026-12-03, all pages: the Book appointment conversion from Google Ads now fires on a sent quote form (thank-you page), a tap on a "text Andrew" link and a tap on the phone number. Why: so Google Ads can tell which clicks turn into booked calls.

- 2026-12-03, all pages: swapped the Google tag from GTM-M6HKN6GG to the AW-18609811003 gtag.js one, because Google Ads said the tag was missing and asked for this exact one. One tag per page, so the old one came out.

- 2026-12-02, all pages: added the Google tag Andrew sent from Google Ads, and changed the privacy policy cookies paragraph to say so. Why: Google Ads needs it to count booked calls.

- 2026-12-02, contractors.html: ad landing page for the Google Search campaign. No menu, animated story phone in the hero, booking picker and quote form on the page, call bar on phones, noindex. Why: ad clicks need one page with one job, book a free call.

- 2026-12-02: Plain-words pricing published, fixing every point of the 2026-12-01 audit (site scored 7 of 10 for ease of understanding). Every page with a price now says a care plan comes with every website, from $79 a month (Andrew's rule), plus a new "What do I pay each month?" answer. One main button name everywhere (Book a free call). Package, extras and care plan words rewritten without trade words. Website cards stacked on phones, founding offer below them, extras as one list, one care plan up front with Plus and Pro behind "Need more done each month?" (the $479 plan renamed from Growth to Pro, Andrew's pick), an animated "When you pay" line, "$750 to start" under each price and the care plan's daily price. Tag is "Recommended". Wix line moved to the FAQ only. Copy says "I". The loss calculator is gone everywhere; `es.html` mirrors the simple home page and `muestra.html` is the Spanish sample page. Why: Andrew said the packages and care plans were too much to follow, even for him.

- 2026-12-02: Intro video, version 2. Faster (120 bpm instead of 100) with an upbeat soundtrack, a sound for every on-screen moment, and more motion (words slam in, tap ripples, the "Not found" shake, a line drawing through the three steps, checks popping, a progress bar). Same words, prices and length. All times now live in `tools/video/timeline.py`. Why: Andrew found the first soundtrack dull and wanted more stimulation.

- 2026-12-01: Home page simplified and published. Cut from eleven phone screens to about six: hero with one Book a free call button and the intro video, an animated three-step story (people find you, they trust you, they call you), three plain price boxes, a one-tap payback line ("What's one job worth to you?"), the three steps, about, and the call band. The sample site, missed-calls calculator and estimate builder moved to `sample.html`; old `/?b=` pitch links forward there. Why: Andrew said the home page was too hard to understand, and chose showing what a website does over loss-framed (FOMO) calculator options, which he found too aggressive.

- 2026-12-01: Intro video added to the home page under the hero ("The 40-second version."), with its source in `tools/video/` so it can be re-rendered from `offers.json`. Why: Andrew asked for a video for the site; it tells the whole pitch in 40 seconds without pushing the call button down. Loads only on play.

- 2026-11-15: Intro pricing published. Growth $2,000, Premium from $3,500, care plans $79 / $159 / $479 with hosting included, monthly prices only. Removed yearly prices, the first-month-half-off line and the "you pay Wix" wording. Why: Niko's intro pricing and new care plan page.
