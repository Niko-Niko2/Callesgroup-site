# Calles Group website

The live site is https://www.callesgroup.com, hosted on GitHub Pages from `main`. Wix (site ID 95f7b2da-02f4-4d86-b63c-1c979194352b) still runs the quote form, invoices and DNS. This repo holds every file, and `main` should always match what is live.

The pages are plain HTML, one stylesheet (`assets/styles.css`) and two small scripts (`assets/site.js` for menus and switches, `assets/tools.js` for the selling tools). There's no framework and nothing builds at runtime. Every page reads fine with JavaScript off.

The redesign was built on the `v2-estimate` branch and went live on 2026-11-13. Work on a branch, preview, then merge into `main`.

## The home page is six sections

Hero (headline, the Text Andrew button with the form button under it, the intro video), "What I do." (three boxes: Website from the lowest package price, paid once; Care plan, monthly with every site; Ads, monthly and optional; `{{services}}` / `t_services()`, each linking to its part of `pricing.html`, plus the payback line), the three-step story (found, trusted, called), the three steps of working together, who Andrew is, and the closing call band. The founding offer is on `pricing.html` and `es.html`, not the English home page. `es.html` keeps the three package boxes, since there is no Spanish pricing page. Nothing on it needs explaining: no forms, sliders or things to tick. The one optional tap is the payback line under the prices.

- **The story** (`{{story}}`, words in `t_story()` in `tools/build.py`): a small phone plays three scenes once when it comes into view: a search with "Your business" in the results, the website opening, and the call. `assets/site.js` sets `data-step` (0 waiting, then 1, 2, 3, three seconds each) and the stylesheet does the rest. Tapping a step shows its scene again. It never loops. With less motion asked for it stands still on the first scene; with scripts off the phone shows the website scene and the three steps read as plain text. The scenes are shapes only: no reviews, ratings or numbers.
- **The payback line** (`{{payback}}`): "What's one job worth to you?" with six amounts to tap. It answers with how many jobs pay for the lowest-priced website (the price comes from `offers.json`; the words are in `t_payback()`). Nothing is picked to start with, so the number is always the visitor's own. It keeps its "Just the math, not a promise" line. The interactive selling tools (sample site, missed-calls calculator, estimate builder) live on `sample.html`, which the home page links to once and which pitch links open (the Spanish twin is `muestra.html`). Before adding a section to the home page, take one away.

## The one rule: prices live in one file

Every price, package, feature, care plan, extra, policy and FAQ answer lives in **`data/offers.json`**. The pages are generated from it by **`tools/build.py`**. Don't edit the `.html` files in the root by hand, because the next build overwrites them.

```
data/offers.json     prices, packages, care plans, extras, policies, FAQs, service area, on/off flags
src/*.html           the words on each page, with {{tokens}} that pull from offers.json (src/es.html and src/muestra.html are the Spanish pages)
partials/*.html      header, footer, page head, closing call-to-action band, before/after slider
tools/build.py       builds all pages + sitemap.xml + site-pages.xml
tools/towns.py       the local copy for each town page
tools/og-image.html  source for og-image.png (the link preview image)
assets/styles.css    all styles; colors are tokens at the top of the file
assets/site.js       menu, switches, accordions, swipe dots
assets/tools.js      the sample site in the phone, the estimate and pitch links
assets/fonts/        the typeface (Montserrat, SIL Open Font License), hosted here
```

Build (needs Python 3, nothing to install):

```
python3 tools/build.py
```

## How the offer is organized

One rule a visitor has to understand: **one price to build the website, one small monthly price to keep it running.** Every website comes with a care plan (the lowest-priced plan), so the site never talks about a website without its monthly cost.

- **Websites** (`packages` in `offers.json`): every package carries the same facts in the same order: `pages`, `timeline`, `rounds` (of changes), then `includes` (what it adds, in plain words) and `buildsOn` (the package below it). The cards on `pricing.html` are stacked on a phone and three across on a desktop, with the list always open. Under each price is what starts it ("$750 to start": half the price, from the payment policy).
- **Care plan** (`carePlans`): one plan is shown up front, the lowest-priced one. The bigger plans sit behind "Need more done each month?" (`careMore`). Each price also shows as a daily price (12 months over 365 days). The $479 plan is named Pro; its key is still `care-growth`, so old `?need=` links keep working. `careNote` / `careNote_es` is the one-sentence version shown under the prices on the home pages.
- **Extras** (logo, Brand Kit, photo shoot): one short list on `pricing.html` (`{{extras}}`), no cards and no buttons. They are added when we talk.
- **When you pay** (`#pay` on `pricing.html`): four stops on a line that draws itself once (we talk, half to start, the rest before launch, the care plan monthly).

**Text first (since 2026-12-07).** Nothing on the site asks people to book a call. Every call to action is `{{textcta}}` (`t_textcta()` in `tools/build.py`):
- **Two choices, every page and every width:** "Text Andrew" (an `sms:` link with a hello already typed: "Hi Andrew, I want a website for my business."; town pages say "my Elgin business", a page can name its trade with `"smsFor"` in its meta, e.g. contractors.html "contracting"; the sample pages type the trade and town picked; Spanish: "Hola Andrew, quiero una página web para mi negocio.") and "Contact form" (`/contact.html#form`). The header button is "Text Andrew" too, one label.
- Under them: "Or text 312-600-0590. I reply in under an hour, 7 AM to 9 PM." (the number is there for computers with no texting app).
- Package, care plan, founding and ads buttons (`pick_btns()`): on a phone (`.tf-m`), "Text Andrew" with the pick typed in ("I'm interested in Growth."); on a computer (`.tf-d`, 760px and up), "Contact form" to `/contact.html?need=growth#form`, which ticks it in the form.
- There is no sticky bottom bar on any page. The words live in `STR` (`book`, `formBtn`, `reply`, `smsBody`, `pickBody`, `adsBody`).
- Stylesheet and script links carry a fingerprint (`/assets/styles.css?v=1a2b3c4d`, `bust()` in `tools/build.py`) so a browser never mixes a new page with an old cached stylesheet. On 2026-12-07 that mix showed "Text Andrew Text 312-600-0590" on one button.
Don't bring back "Book a free call" or "Get a free quote".

**Plain words.** No trade words in anything a visitor reads: say "Your Google Maps listing", not "Google Business Profile setup"; "I write the words", not "copywriting"; "your web address", not "domain" on its own. The copy says "I", not "we" (the privacy policy is the one exception). The tag on the middle package is "Recommended".

**Price framing, honest only.** Three packages with the middle one recommended, what it takes to start, the monthly price as a daily one, and how many jobs pay for a site. No crossed-out prices, countdowns or made-up scarcity; the founding offer is the only discount.

The home pages show each website package as a plain outlined box (`{{pricecards}}`: name, price, what starts it, one line, pages, timeline). The sample pages show the same three boxes as an estimate builder.

## The estimate on the sample pages

The price section on `sample.html` (and `muestra.html`, the Spanish one) is an estimate builder. A visitor taps a website box to pick it and ticks add-ons, and the last box adds it up: one-time total, 50% to start, the care plan as a monthly line (always there, not a tick box), and "Due today $0". Nothing leaves the page. `tools/build.py` (`t_lineitems`) writes the boxes and passes every price and rule to `assets/tools.js` in `data-est`, so the script holds no prices. The rules live in `offers.json`: the Brand Kit's `withWebsite` price and `includesKeys` (it covers the logo), and the photo shoot's `includedIn` (Premium already has it). The build stops if `withWebsite` and the two Brand Kit notes disagree. Growth is picked to start with.

The sample phone has six color sets (Daylight, Ember, Evergreen, Barn red, Harbor, Glacier). Colors are in `assets/styles.css` (`.ps` and `.sw` share them), names in `PALETTES` in `tools/build.py`, and a pitch link picks one with `p=0` to `p=5`.

## How to change a price

1. Open `data/offers.json` and change the number. For example, Growth: find `"key": "growth"` and change `"price": 2000`. A package with `"priceFrom": true` (Premium) shows as "from $3,500" everywhere.
2. If the number is also written out in sentences, search for it and update it too. These are the only places it appears in plain text:
   - `faqs`, `policies`, `founding`, `brandingNote` and `photosNote` in `offers.json`, and their Spanish twins (`es` inside packages, FAQs and `founding`, plus `brandingNote_es`). The "What do I pay each month?" answer has the lowest care plan price written out, in both languages
   - page titles and descriptions at the top of each `src/*.html` file, and the town copy in `tools/towns.py`
   - `tools/og-image.html` ("Websites from $1,500")
   - the intro video shows every package price and the lowest care plan price. It reads them from `offers.json`, but the video file is only made again when you run it: see "The intro video"
   - the founding rate is also the number `founding.price` (it feeds the deposit table), so change both it and the sentence
   Quick check: `grep -rn '\$2,500' src partials tools data`
3. Run `python3 tools/build.py`, look at the page, then commit and publish.

The cards, care plan cards, "from" prices, quote form pre-fill and structured data all update on their own.

## Ads

Ad management (Facebook, Instagram and Google) lives in `adPlans` in `data/offers.json`: the two plans (`monthly`, `setup`, `pitch`, `features`, plus `es`), the heading line `sub`, the ad-budget box `budget`, the fine print `fine` and the home page line `homeLine`, each with a Spanish twin under `adPlans.es`. The ads FAQs are the `"group": "Ads"` entries in `faqs`. `{{ads}}` draws the two cards, budget box and fine print (`#ads` on `pricing.html`, `#anuncios` on `es.html`), `{{adsline}}` the one line under the home prices, `{{adsfaq}}` the Spanish FAQs. Ads buttons text Andrew with the plan typed in (phones) or go to `/contact.html?need=ads#form` (computers), which ticks the form's "Ads" box once that option exists in the Wix form and writes the plans into the message box. Ad prices are not in the intro video or og-image, so changing them needs only a rebuild. The client always pays the ad budget to Facebook or Google directly: never word it otherwise.

## Care plans

Care plans show monthly prices only (no yearly prices, no switch). Each plan's `features` in `offers.json` is a list of `{"t": text, "bold": true, "spotlight": true}`; the spotlight line is highlighted. The words above and below the card are `careHead` and `careFine`. Every website comes with a plan, and the plan keeps the site online (hosting): say it that way, and never name the hosting company on the site. Wix is mentioned only in the "Do I need Wix?" answer.

## Contact and payments

- **Contact** (`contact.html`): the Text Andrew button, then the quote form right under it, then the consent line ("By sending, you agree Andrew can text you about your request. Reply STOP anytime."), then call / text / email. The call-time picker was removed on 2026-12-07; old `#book` and `#details` links still land at the top of the form side, and `/es.html#llamada` lands on the Spanish closing band.
- **Payments**: `policies.payment.methods` lists what Andrew takes today (Zelle, cash) and `policies.payment.soon` is the card-payments line. The same facts are written out in the `pay-how` FAQ answer, in English and Spanish. Online payment is switched off (`"flags": { "paymentsLive": false }`). Once there's a pay button or payment link, set it to `true` and rebuild. `pay-deposit.html` then shows `<div id="wix-payment-mount">` in place of the card / Zelle / check instructions. Put the button or link inside it (edit `t_payment()` in `tools/build.py` if it's a plain link).

## The selling tools on the sample pages

They live on `sample.html` and `muestra.html` (Spanish). Both run in the visitor's browser (`assets/tools.js`). Nothing they type is sent anywhere unless they tap a text or call button.

- **The sample site.** The visitor types their business name, picks a trade and a town, and the phone shows a sample home page with their name on it. The sample never shows invented reviews, photos or credentials: those spots say "Your job photos go here" and "Your Google reviews show here".
- **The estimate** (see above).
- **Pitch links.** Add the owner's details to the sample page address and it opens already filled in, with a hello by name. Old links to the home pages (`/?b=...`, `/es.html?b=...`) still work: they forward to the sample pages. The business name and trade go into the typed text message.

  ```
  https://www.callesgroup.com/sample.html?b=Garcia+Roofing&t=roofing&c=Elgin
  https://www.callesgroup.com/muestra.html?b=Techos+Garc%C3%ADa&t=roofing&c=Elgin
  ```

  `b` business name, `t` trade (roofing hvac plumbing remodeling electrical landscaping painting concrete detailing washing other), `c` town, `p` sample colors (0 to 5, in the order of the buttons).

The three-slider missed-calls calculator was retired on 2026-12-02: Andrew found the loss framing too aggressive. The calm version is the payback line on the home pages.

## The intro video

The home page has a 40-second video in the hero, beside the headline on a desktop and under the call button on a phone (`#watch` in `src/index.html`): the problem, the sample phone, the three steps, the prices and the call to action. The files are `assets/video/intro.mp4` and `assets/video/intro-poster.jpg` (the still shown before it plays). The video loads only when a visitor presses play (`preload="none"`), so it doesn't slow the page. `assets/site.js` adds the play button over the poster; without JavaScript the video's own controls show. It is English only, so it is not on `es.html`.

The video is filmed from a web page, the same way the site is built, so it can be made again in about two minutes:

```
python3 tools/video/gen.py && python3 tools/video/audio.py && python3 tools/video/film.py
```

- `tools/video/gen.py` writes the page it is filmed from. Prices, page counts, timelines, the lowest care plan price, the phone number and the reply time come from `data/offers.json`. The phone sample's styles come from `assets/styles.css`. The words and the motion (`seek()`) are in this file.
- `tools/video/timeline.py` holds every time in the video: when each scene starts and when each thing on screen happens. The picture and the sound both read it, so they stay together. It runs at 120 beats a minute (a beat is half a second, a bar is two), scene changes sit on bar lines, and it is 40 seconds long.
- `tools/video/audio.py` writes the soundtrack: an upbeat track plus a sound for each thing on screen (typing, taps, the "Not found" buzz, the price roll and its ding, the checks). It is made by code, so nothing is licensed from anyone.
- `tools/video/film.py` films each scene, joins them, adds the sound and saves the poster. It needs Python Playwright, Google Chrome and ffmpeg. `film.py preview 3.6,27.5` saves still frames to look at first; `film.py 3 5` films only those scenes again.

**After a price change, run the three commands again and publish the new `intro.mp4`**, or the video will show the old price. The video never shows the founding offer, reviews or any number that isn't in `offers.json`. "Garcia Roofing" is a sample name, the same one used in the pitch link example.

## The Spanish pages

`src/es.html` builds `es.html`, the Spanish home page: the same story, prices and payback line as the English one, plus four FAQs, because there are no Spanish contact or FAQ pages. Its buttons text Andrew; the form button goes to the English form (`/contact.html#form`, labeled "en inglés"). `src/muestra.html` builds `muestra.html`, the Spanish sample page. Spanish prices and policy sentences live in `offers.json` next to the English ones (`es` inside each package, `founding.es`, `brandingNote_es`, `careNote_es`, and `es` inside the FAQs it shows), so a price change is still made in one file. The two home pages point at each other with `hreflang` tags, and so do the two sample pages. Interface words (menu, buttons) for both languages are in `STR` at the top of `tools/build.py`; the story and payback words are in `t_story()` and `t_payback()`.

## The quote form

The form is the existing Wix Form `8b564ebe-a6cc-4e87-8255-c3ebdfde4c20`. `/js/wix/form-renderer.js` (in this repo) renders it, and `contact.html` mounts the form in `<div id="quote">`. Don't rebuild the form here.

Links like `/contact.html?need=growth` pre-tick the form's "What do you need?" boxes (Website, Logo or branding, Care plan, Not sure yet) and write the choice into the message box. The list of keys is built from `offers.json` (`t_needs()` in `tools/build.py`): every package, branding and care plan key, plus `care`, `founding` and `unsure`. If you rename an option in the Wix form, update `t_needs()` to match.

After sending, the visitor goes to `/thank-you.html`.

## How to add a town page

1. In `tools/towns.py`, copy one town entry and rewrite **every** line for the new town: title, description, H1, lead, the two reasons, the business list and 3 FAQs. Google treats pages that just swap the town name as doorway pages, so the copy has to be about that town.
2. In `data/offers.json`, under `serviceArea.towns`, add `"page": "web-design-<slug>.html"` to the town (or add the town).
3. Run `python3 tools/build.py`. The page, footer links, "Also serving nearby" chips, home page chips and both sitemaps all update.

## Google Ads tracking

The Google tag is on every page (`ads_tag()` in `tools/build.py`, `{{adstag}}` in `partials/head.html`). It is set in `data/offers.json`:

```
"ads": { "googleTag": "AW-18609811003", "bookEvent": "AW-18609811003/LaTtCNOPhcQdELvc7KlF", "callEvent": "", "value": 1.0, "currency": "USD" }
```

`googleTag` is the ID from the tag Google Ads hands out. Empty it and rebuild, and no page loads anything from Google. `bookEvent` and `callEvent` come from the event snippet Google Ads shows for a conversion: paste the event name (`conversion_event_...`) or, for an older account, the `AW-123/AbCd` value. `assets/site.js` sends them: `bookEvent` fires on a tap on any "text Andrew" link and once on `thank-you.html` after the quote form is sent (the form leaves a `cgLead` note in the browser, so opening the thank-you page directly counts nothing). `test_tools.py` checks all three: a text tap, a call tap, and the thank-you page. `callEvent` is optional and fires on a tap on the phone number; without it, phone taps count as a booked call. The cookies paragraph in the privacy policy (`t_cookies()`) uses the tracking wording while a tag is set.

## The look: Graphite & Bone

Andrew's graphite background, off-white text, and no brand color: buttons and the things you can tap are bone white (`--accent`). The color on the page comes from the sample site in the phone, plus one signal color (orange for the Recommended tag; the red that marked missed money went away with the old calculator). Everything else stays neutral, with hairlines for lists, one clear outline for every box that holds a price, and plenty of room between sections. If a page starts to feel busy, take something away before adding a color.

All colors are the tokens at the top of `assets/styles.css`: `--bg` (#151515), `--band`, `--surface`, `--field`, `--line`, `--line-2`, `--ink`, `--muted`, `--accent` (#EDEAE6), `--accent-hover`, `--on-accent`. Keep body text at 4.5:1 contrast or better. If the graphite or the accent changes, also update `theme-color` in `partials/head.html`, `favicon.svg` and `tools/og-image.html`.

One typeface, Montserrat, hosted on the site (`assets/fonts/montserrat.woff2`). No script or handwriting faces: everything a visitor types or reads is set in the same plain face. Headings are set as one piece, with no accented last phrase.

The sample site inside the phone has its own colors on purpose, because it stands for the visitor's site. Its four palettes are in `styles.css` under `.ps`.

To redraw the link preview image, open `tools/og-image.html` at 1200 by 630 in a headless browser and save a screenshot as `og-image.png`.

### Pricing boxes

Every box that holds a price shares one outline, set in one place near the end of `assets/styles.css` ("Pricing boxes"): the home page package boxes (`.box`), the package and care plan cards (`.card.pkg`, `.card.plan`) and the package rows on town pages (`.prows`). The outline is 1.5px in a strong neutral (text color mixed into the page color), 2px on ordinary 1x desktop screens, which would otherwise round it down to 1px. The popular package gets the accent color and a second ring. `.lit` is the short moment the outline turns to the accent color after a price finishes rolling (see Animation rules).

## Publishing

The site is hosted on GitHub Pages (deploy from `main`, root folder; custom domain in `CNAME`). DNS stays at Wix: `callesgroup.com` A records point to GitHub Pages and `www` is a CNAME to `niko-niko2.github.io`. Every push to `main` goes live.

1. `python3 tools/build.py`
2. Check it locally: `python3 -m http.server 8765`, then open http://localhost:8765 at phone and desktop widths.
3. Commit and push to `main`. GitHub Pages deploys it in about a minute.

GitHub Pages serves every file in the repo, including `src/`, `partials/`, `tools/`, `data/` and this README (the repo is public anyway). `robots.txt` asks search engines to skip those folders so only the real pages get indexed.

Wix still runs the quote form and invoices. `js/wix/` holds Wix's form scripts, unchanged (`config.js` holds the site's public client ID). Don't edit them.

`sitemap.xml` and `site-pages.xml` are always identical. `site-pages.xml` is the one submitted to Google Search Console. Keep the `google-site-verification` meta tag on the home page (it's in `tools/build.py`).

## Hidden slots

- **Proof / reviews**: `src/index.html` has a `<section id="proof" hidden>`. Add real reviews or client work, remove `hidden`, rebuild.
- Don't add testimonials, ratings, client logos or portfolio items until they're real.

## Animation rules

Three things move on their own, once each, as they come into view (on the home page the third is the story in the small phone; on the sample page it is the sample site). Everything else moves only in answer to the visitor (a switch, an accordion, a button press, the sample changing trade).

1. **Boxes that hold a price rise in.** `site.js` adds `.in` to anything with the class `rv` when it is on screen; the stylesheet gives that a look only for `.card.rv`, `.box.rv` and `.prows.rv`. Text sections do not fade in. If the browser never reports what is on screen, everything is shown after 1.5 seconds, so nothing can stay hidden.
2. **Prices roll like a slot machine.** The first time a price (`.item-p`, `.price`, `.prow-p`, `.total-n`, `.total-s b`) is on screen, each digit spins two full turns and lands back on itself, left to right. The real price never leaves the page: the digits only show other numbers while they are visibly spinning, screen readers are given the real price for that second and a half, and the plain text is put back exactly as it was. When it lands, the box around it gets `.lit` for 0.9 seconds. Changing a calculator number mid-roll simply wins.
3. **The sample site builds itself inside the phone** when the phone comes into view.

All of it uses one easing, `cubic-bezier(.2,.7,.2,1)` (`--ease`), and with "reduce motion" turned on nothing rolls or rises: everything is simply there. Before adding a fourth moving thing, take one away. The first version of this design had too much going on and was hard on the eyes.

## Checking the work

Serve the site on port 8765 (`python3 -m http.server 8765` in this folder), then:

    python3 tools/tests/check.py         # links, anchors, titles, structured data, prices against offers.json
    python3 tools/tests/test_tools.py    # the selling tools on the sample page, the home page, the Spanish page, text-first contact and the Google Ads conversions
    python3 tools/tests/test_motion.py   # pricing boxes, the price roll, reveals, scripts off, reduce motion,
                                         # and sideways scroll at 320, 344, 360, 390, 430, 900 and 1280px

The browser tests need Playwright for Python and Chrome at `/usr/bin/google-chrome`. The Wix quote form cannot load from a test machine, so its network error is ignored.

Test on a true 2x screen (start Chrome with `--force-device-scale-factor=2`). Plain device emulation rounds a 1.5px line down to 1px, which real phones do not do, and that once hid a header that ran 2px off a 390px screen. The wordmark and the two header buttons need 412px at full size, so anything narrower gets the compact header (`max-width:419px` in the stylesheet).
