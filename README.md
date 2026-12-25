# Calles Group website

The live site is https://www.callesgroup.com, hosted on GitHub Pages from `main`. Wix (site ID 95f7b2da-02f4-4d86-b63c-1c979194352b) still runs the quote form, invoices and DNS. This repo holds every file, and `main` should always match what is live.

The pages are plain HTML, one stylesheet (`assets/styles.css`) and three small scripts (`assets/site.js` for menus and switches, `assets/tools.js` for the selling tools, `assets/text.js` for the box "Text Andrew" opens on a computer). There's no framework and nothing builds at runtime. Every page reads fine with JavaScript off.

The redesign was built on the `v2-estimate` branch and went live on 2026-11-13. The yellow openings, the van and the bone price sheets came with the `home-redesign` branch in December 2026. Work on a branch, preview, then merge into `main`.

## How every page is put together

Same four parts, same order, so a visitor learns the site once:

1. **A yellow opening**, on every page. Four kinds:
   - the tow (`tow_hero()` in `tools/build.py`): the home pages and the thank-you page. One short line over one giant word that the logo hauls in.
   - the van (`van_hero()`): town pages and contractors. The page-not-found page shows the van alone.
   - one object, half on the yellow and half on the road (`.stage`): the search phone on Get found, the text thread on Care plans, the sample phone, the form on Contact.
   - words only (`.open`): Pricing, FAQ, Pay deposit, Privacy.
2. **The road**, the graphite strip right under it. It holds the one thing to do or know on that page: the two contact buttons, the name box, the jump links, one plain line.
3. **What the page is about.** Every price sits on a bone sheet (`class="paper"`, `paper alt` for a second one). Everything else sits on graphite.
4. **One closing section** (`{{cta title | text}}`, `partials/cta.html`): a question, the visitor's own text already typed, the two buttons. The home pages end with the text thread instead.

### The home page is four sections

1. **The tow** (`{{hero}}`): "Make your website pull its WEIGHT." The logo hauls the last word in, then hops back to its place in the header. On the road under it: one short line and the two contact buttons. Nothing else.
2. **The story** (`{{story}}`): found, trusted, called, on a small phone, plus the intro video button. "What's your business called?" sits under the phone. It puts the visitor's own name on the phones (everything marked `data-biz`), on the vans, in the typed text of every Text Andrew button (`data-hello` shows it), and on the sample page. It stays in their browser (`sessionStorage`, `cg`) and follows them to every page. Nothing is sent. On a van a name stays on one line while its letters are big; a longer one goes on two and breaks at a natural place ("Garcia & Sons / Heating and Cooling").
3. **Prices** (`{{packs}}` on a bone sheet): the three packages, each a link to its card on `pricing.html`, then the care plan and ads as two monthly rows, then "What's one job worth to you?".
4. **Text us** (`{{thread}}`): who we are and how it goes, told as text bubbles, ending with the visitor's text already typed and the two contact buttons.

`es.html` is the same page in Spanish, plus the Google listing, add-ons, ads and FAQs, since there is no Spanish pricing page. Before adding a section to the home page, take one away.

- **The story** (words in `story_words()`): a small phone plays three scenes once when it comes into view: a search with "Your business" in the results, the website opening, and the call. `assets/site.js` sets `data-step` (0 waiting, then 1, 2, 3, three seconds each) and the stylesheet does the rest. Tapping a step shows its scene again, and typing a business name plays the story once more with that name in it. It never loops. With less motion asked for it stands still on the first scene; with scripts off the phone shows the website scene and the three steps read as plain text. The scenes are shapes only: no reviews, ratings or numbers.
- **The tow** (`TOW` and `tow_hero()` in `tools/build.py`, `hauler()` and the block under it in `assets/site.js`). The page holds only the finished headline, so with no script, or with less motion asked for, it simply stands there. Both lines are exactly as wide as the column: `TOW` says how wide each one is in the typeface, so new words need new numbers, and `test_motion.py` fails when a line stops short or runs over. The letters are linked like train cars. The rope pulls the first one, each pulls the next, and the ground holds them back. It is over in under four seconds and plays once a visit. If the story's phone is on the first screen too, it waits until the tow is done (`afterTow()`). The logo turns from graphite to bone right on the edge of the header, the rope becomes the line under "pull", and a tapped letter bumps the others.
- **What's one job worth** (`{{payback}}`, words and drawing in `t_payback()`): six amounts to tap. It answers with how many jobs pay for the recommended website (Local; Starter at $500 would make every answer 1 job, and it also needs a care plan), and the same logo hauls that price as a tag to the "Paid for" flag, one heave per job (`hauler()` again). Nothing is picked to start with, so the number is always the visitor's own. It keeps its "Just the math, not a promise" line. The bigger tools (sample site, estimate) live on `sample.html` and `muestra.html`.

## The one rule: prices live in one file

Every price, package, feature, care plan, extra, policy and FAQ answer lives in **`data/offers.json`**. The pages are generated from it by **`tools/build.py`**. Don't edit the `.html` files in the root by hand, because the next build overwrites them.

```
data/offers.json     prices, packages, care plans, extras, policies, FAQs, service area, on/off flags
src/*.html           the words on each page, with {{tokens}} that pull from offers.json (src/es.html and src/muestra.html are the Spanish pages)
partials/*.html      page head, header, footer (plus a no-menu pair for the ad landing page), closing section, the form card, the text box for computers, the logo mark
tools/build.py       builds all pages + sitemap.xml + site-pages.xml
tools/towns.py       the local copy for each town page
tools/og-image.html  source for og-image.png (the link preview image)
assets/styles.css    all styles; colors are tokens at the top of the file
assets/site.js       menu, accordions, motion, the visitor's business name, the video box, Google Ads conversions
assets/tools.js      the sample site in the phone, the estimate and pitch links
assets/text.js       "Text Andrew" on a computer: the box and the code in it (loaded only when a mouse points at a text link)
assets/fonts/        the typefaces (Big Shoulders and Montserrat, SIL Open Font License), hosted here
```

Build (needs Python 3, nothing to install):

```
python3 tools/build.py
```

`typo()` in the build sets the type on the finished page: curly quotes, phone numbers and hyphenated words that never split across two lines, and no "I" or "a" left alone at the end of a line. Write plain quotes in `src/` and `offers.json`. In a flex row (a menu link, a question) wrap the whole text in one `<span>`, or the space next to such a word is lost; `test_motion.py` checks for that.

`404.html` is the page GitHub Pages shows for a wrong address. It is built from `src/404.html` and kept out of the sitemap.

## How the offer is organized

One rule a visitor has to understand: **one price to build the website, one small monthly price to keep it running.** Every website comes with a care plan (the lowest-priced plan), so the site never talks about a website without its monthly cost.

- **Websites** (`packages` in `offers.json`): every package carries the same facts in the same order: `pages`, `timeline`, `rounds` (of changes), then `includes` (what it adds, in plain words) and `buildsOn` (the package below it). The cards on `pricing.html` are stacked on a phone and three across on a desktop, with the list always open. Under each price is what starts it ("$750 to start": half the price, from the payment policy).
- **Care plan** (`carePlans`): one plan is shown up front, the lowest-priced one. The bigger plans sit behind "Need more done each month?" (`careMore`). Each price also shows as a daily price (12 months over 365 days). The $479 plan is named Pro; its key is still `care-growth`, so old `?need=` links keep working.
- **Google listing** (`gbp`): setup $600 once, management $249/mo, rescue $400 once, as `rate()` rows in `#google` on `pricing.html` and `es.html` (`{{gbp}}`, `{{gbp title}}`, `{{gbp sub}}`). The rescue line says Google makes the final call: keep that, never promise a listing back.
- **Add-ons** (`addons`): Spanish version, rush, words, extra page and the rest, `rate()` rows under the extras (`{{addons}}`). `"plus": true` shows the price as "+$200".
- **Extras** (logo, Brand Kit, photo shoot): three rows on `pricing.html` (`{{extras}}`), no cards and no buttons. They are added when we talk. Care plan, ads, extras and deposits all use the same row, `rate()`: what it is, one line about it, the price on the right.
- **When you pay** (`#pay` on `pricing.html`): four stops on a line that draws itself once (we talk, half to start, the rest before launch, the care plan monthly).

**Text first (since 2026-12-07).** Nothing on the site asks people to book a call. Every call to action is `{{textcta}}` (`t_textcta()` in `tools/build.py`):
- **Two choices, every page and every width:** "Text Andrew" (an `sms:` link with a hello already typed: "Hi Andrew, I want a website for my business."; town pages say "my Elgin business", a page can name its trade with `"smsFor"` in its meta, e.g. contractors.html "contracting"; the sample pages type the trade and town picked; a page about something else sets its own words with `"hello"`: the FAQ says "I have a question.", the deposit and thank-you pages have theirs; Spanish: "Hola Andrew, quiero una página web para mi negocio.") and "Contact form" (`/contact.html#form`). The header button is "Text Andrew" too, one label.
- Under them: "Or text 312-600-0590. We reply in under an hour, 7 AM to 9 PM." (the number is there for anyone who would rather type it).
- **On a computer, "Text Andrew" opens a box** with a code to scan, because a text link does nothing on most computers that aren't a Mac. The phone's camera reads the code and opens a text to Andrew with the same words already typed, business name and all. The box also shows those words, the number with a "Copy number" button, and on a Mac "Open Messages". `assets/site.js` catches the click only for a mouse or trackpad (`hover:hover` and `pointer:fine`), so phones and tablets still go straight to their texting app. The words are in `partials/textbox.html` and `STR`. The code is drawn in the browser by `assets/text.js`; no outside service sees anything. Keep its corners square and its light background: code readers need both.
- Under the closing question the same words show as a yellow text bubble ("Your text, already typed", `draft()`), so people see what they would send.
- Package, care plan and ads buttons (`pick_btns()`): on a phone (`.tf-m`), "Text Andrew" with the pick typed in ("I'm interested in Local."); on a computer (`.tf-d`, 760px and up), "Contact form" to `/contact.html?need=growth#form`, which ticks it in the form.
- There is no sticky bottom bar on any page. The words live in `STR` (`book`, `formBtn`, `reply`, `smsBody`, `pickBody`, `adsBody`).
- Stylesheet and script links carry a fingerprint (`/assets/styles.css?v=1a2b3c4d`, `bust()` in `tools/build.py`) so a browser never mixes a new page with an old cached stylesheet. On 2026-12-07 that mix showed "Text Andrew Text 312-600-0590" on one button.
Don't bring back "Book a free call" or "Get a free quote".

**Plain words.** No trade words in anything a visitor reads: say "Your Google Maps listing", not "Google Business Profile setup"; "We write the words", not "copywriting"; "your web address", not "domain" on its own. The copy says "we", not "I" (Andrew, 2026-12-22), in Spanish too. Andrew is named where it helps to know who answers: the "Text Andrew" buttons, the closing section, the town pages. The visitor's own typed text keeps its "I" ("Hi Andrew, I want..."). Never "our team": Andrew does the work. The tag on the middle package is "Recommended".

**Price framing, honest only.** Three packages with the middle one recommended, what it takes to start, the monthly price as a daily one, and how many jobs pay for a site. No crossed-out prices, countdowns or made-up scarcity; there are no discounts (the founding offer ended 2026-12-25).

Every package card, on every page, says the same things in the same order (`pkg_face()`): a row of little pages, one for each page the package can have (3, 6, 10, read from `pages` in `offers.json`), the name, the price, what starts it, one line about it, then pages and weeks. The recommended card is filled yellow. The sample pages show the same cards as an estimate builder.

## The estimate on the sample pages

The price section on `sample.html` (and `muestra.html`, the Spanish one) is an estimate builder. A visitor taps a website box to pick it and ticks add-ons, and the last box adds it up: one-time total, 50% to start, the care plan as a monthly line (always there, not a tick box), and "Due today $0". Nothing leaves the page. `tools/build.py` (`t_lineitems`) writes the boxes and passes every price and rule to `assets/tools.js` in `data-est`, so the script holds no prices. The rules live in `offers.json`: the Brand Kit's `withWebsite` price and `includesKeys` (it covers the logo), and the photo shoot's `includedIn` (Premium already has it). The build stops if `withWebsite` and the two Brand Kit notes disagree. Growth is picked to start with.

The sample phone has six color sets (Daylight, Ember, Evergreen, Barn red, Harbor, Glacier). Colors are in `assets/styles.css` (`.ps` and `.sw` share them), names in `PALETTES` in `tools/build.py`, and a pitch link picks one with `p=0` to `p=5`.

## How to change a price

1. Open `data/offers.json` and change the number. For example, Local: find `"key": "growth"` and change `"price": 1500` (the keys stayed launch, growth, premium when the names changed to Starter, Local, Premium on 2026-12-25, so old `?need=` links keep working). A package with `"priceFrom": true` (Premium) shows as "from $3,000" everywhere. One with `"upfront": true` (Starter) says "Paid upfront" instead of "$250 to start", in the deposit table and in the estimate too.
2. If the number is also written out in sentences, search for it and update it too. These are the only places it appears in plain text:
   - `faqs` (incl. "Why is Starter only $500?" and the timelines in "How long does a website take?"), `policies`, `brandingNote`, `photosNote`, `customBand`, `gbp` and `addons` in `offers.json`, and their Spanish twins (`es` inside packages, FAQs, `gbp` and `addons`, plus `brandingNote_es`). The "What do I pay each month?" answer has the lowest care plan price written out, in both languages
   - page titles and descriptions at the top of each `src/*.html` file, and the town copy in `tools/towns.py`
   Quick check: `grep -rn '\$2,500' src partials tools data`
3. Run `python3 tools/build.py`, look at the page, then commit and publish.

The cards, care plan cards, "from" prices, quote form pre-fill and structured data all update on their own.

## Ads

Ad management (Facebook, Instagram and Google) lives in `adPlans` in `data/offers.json`: the two plans (`monthly`, `setup`, `pitch`, `features`, plus `es`), the heading line `sub`, the ad-budget box `budget`, and the fine print `fine`, each with a Spanish twin under `adPlans.es`. The ads FAQs are the `"group": "Ads"` entries in `faqs`. `{{ads}}` draws the two cards and, in the third column, how the ad budget works (`#ads` on `pricing.html`, `#anuncios` on `es.html`), `{{adsfaq}}` the Spanish FAQs. Ads buttons text Andrew with the plan typed in (phones) or go to `/contact.html?need=ads#form` (computers), which ticks the form's "Ads" box and writes the plans into the message box. Ad prices are not in the intro video or og-image, so changing them needs only a rebuild. The client always pays the ad budget to Facebook or Google directly: never word it otherwise.

## Care plans

Care plans show monthly prices only (no yearly prices, no switch). Each plan's `features` in `offers.json` is a list of `{"t": text, "bold": true, "spotlight": true}`; the spotlight line is highlighted. The words above the card are `careHead`. Every website comes with a plan, and the plan keeps the site online (hosting): say it that way, and never name the hosting company on the site. Wix is mentioned only in the "Do I need Wix?" answer.

## Contact and payments

- **Contact** (`contact.html`): the Text Andrew button, then the quote form right under it (`partials/quote-card.html`, shared with `contractors.html`), then the consent line ("By sending, you agree Andrew can text you about your request. Reply STOP anytime."), then call / text / email. The call-time picker was removed on 2026-12-07; old `#book` and `#details` links still land at the top of the form side, and `/es.html#llamada` lands on the Spanish closing band.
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

The three-slider missed-calls calculator was retired on 2026-12-02: Andrew found the loss framing too aggressive. The calm version is "What's one job worth to you?" on the home pages.

## The intro video

The home page has a 41-second video behind the "Watch the video" button in the story section (`{{watch}}`; it opens in a box over the page): someone needs what you do, can't find you, calls the next guy; a site builds piece by piece; now they find you and call; you see it first; your web address is in your name; Andrew's based in Elgin; Text Andrew 312-600-0590, reply in under an hour, 7 AM to 9 PM. No prices, so a price change never needs a new video. A narrator (third person: "Andrew builds...", never "I'm Andrew") reads it; the on-screen words match what he says.

Two cuts: `assets/video/home-wide.mp4` (16:9, computers) and `home-tall.mp4` (9:16, phones under 760px). `assets/site.js` picks one and builds the box when the button is tapped, so the video costs nothing until then; without JavaScript the button is a plain link to the file. The two poster `.jpg` files show in the box while the video loads. `thumb.jpg` is the small picture on the button. English only, not on `es.html`.

Source is in `tools/video/`: `video.html` (the picture, a `seek(t)` timeline, `?fmt=wide|tall`), `timeline.js` (every time, shared by picture and sound, plus where each narrator line starts), `sound.py` + `synth.py` (the music and sound effects, made by code so nothing is licensed), `vo/*.wav` (narrator lines; `vo_split.py take.mp3` cuts a new one-take recording into them), `render.js` (Playwright frame capture; `render.js out.png thumb` draws the picture on the button). The picture uses the site's colors, typeface, van and phone, so if the look changes, change `video.html` too. Make it again with `bash tools/video/build.sh` (needs node + playwright, python3 + numpy + scipy, ffmpeg; about 4 minutes).

## The Spanish pages

`src/es.html` builds `es.html`, the Spanish home page: the same story, prices and job picker as the English one, plus four FAQs, because there are no Spanish contact or FAQ pages. Its buttons text Andrew; the form button goes to the English form (`/contact.html#form`, labeled "en inglés"). `src/muestra.html` builds `muestra.html`, the Spanish sample page. Spanish prices and policy sentences live in `offers.json` next to the English ones (`es` inside each package, `founding.es`, `brandingNote_es`, and `es` inside the FAQs it shows), so a price change is still made in one file. The two home pages point at each other with `hreflang` tags, and so do the two sample pages. Interface words (menu, buttons) for both languages are in `STR` at the top of `tools/build.py`; the story and payback words are in `story_words()` and `t_payback()`.

## The quote form

The form is the existing Wix Form `8b564ebe-a6cc-4e87-8255-c3ebdfde4c20`. `/js/wix/form-renderer.js` (in this repo) renders it, and `contact.html` mounts the form in `<div id="quote">`. Don't rebuild the form here.

Links like `/contact.html?need=growth` pre-tick the form's "What do you need?" boxes (Website, Logo or branding, Care plan, Not sure yet) and write the choice into the message box. The list of keys is built from `offers.json` (`t_needs()` in `tools/build.py`): every package, branding and care plan key, plus `care`, `founding` and `unsure`. If you rename an option in the Wix form, update `t_needs()` to match.

After sending, the visitor goes to `/thank-you.html`.

The card keeps its space while the form loads, so nothing on the page jumps. If the form isn't there after 12 seconds, or Wix reports an error, the card says so and gives the phone number and email (`cgFormDown` in `partials/quote-form.html`).

## How to add a town page

1. In `tools/towns.py`, copy one town entry and rewrite **every** line for the new town: title, description, H1, lead, the two reasons, the business list and 3 FAQs. Google treats pages that just swap the town name as doorway pages, so the copy has to be about that town.
2. In `data/offers.json`, under `serviceArea.towns`, add `"page": "web-design-<slug>.html"` to the town (or add the town).
3. Run `python3 tools/build.py`. The page, footer links, links to the towns nearby and both sitemaps all update.

## Google Ads tracking

The Google tag is on every page (`ads_tag()` in `tools/build.py`, `{{adstag}}` in `partials/head.html`). It is set in `data/offers.json`:

```
"ads": { "googleTag": "AW-18609811003", "bookEvent": "AW-18609811003/LaTtCNOPhcQdELvc7KlF", "callEvent": "", "value": 1.0, "currency": "USD" }
```

`googleTag` is the ID from the tag Google Ads hands out. Empty it and rebuild, and no page loads anything from Google. `bookEvent` and `callEvent` come from the event snippet Google Ads shows for a conversion: paste the event name (`conversion_event_...`) or, for an older account, the `AW-123/AbCd` value. `assets/site.js` sends them: `bookEvent` fires on a tap on any "text Andrew" link and once on `thank-you.html` after the quote form is sent (the form leaves a `cgLead` note in the browser, so opening the thank-you page directly counts nothing). `test_tools.py` checks all three: a text tap, a call tap, and the thank-you page. `callEvent` is optional and fires on a tap on the phone number; without it, phone taps count as a booked call. The cookies paragraph in the privacy policy (`t_cookies()`) uses the tracking wording while a tag is set.

## The look: Graphite, Bone and Hi-vis

Andrew's graphite is the ground, bone is the sheet prices sit on, and one work-zone yellow (`--hi`, #FFC629) is the only brand color. Yellow means one of three things: the button to tap, the recommended package, or the top of a page. If a page starts to feel busy, take something away before adding a color.

All colors are the tokens at the top of `assets/styles.css`. `--cta` is the main button (yellow on graphite; graphite on yellow and on paper). The top of that file has a table of contents. `class="paper"` on a section turns it into a bone sheet: it redefines the same tokens, so cards, lists and buttons inside turn over by themselves. Keep body text at 4.5:1 contrast or better. If the graphite changes, also update `theme-color` in `partials/head.html`, `favicon.svg`, `apple-touch-icon.png` (the mark on graphite, 180 by 180) and `tools/og-image.html`.

Two typefaces, both hosted here (SIL Open Font License): **Big Shoulders** (drawn for Chicago; one weight, 9 KB, Latin with Spanish accents) for headings, prices and the lettering on the van, and **Montserrat** for everything else.

The sample site inside the phone, and the van and its phone on the town pages, have their own colors on purpose, because they stand for the visitor's business.

To redraw the link preview image, build, serve the site on port 8765, open http://localhost:8765/tools/og-image.html at 1200 by 630 in a headless browser and save a screenshot as `og-image.png`. It reads the headline and the logo from the home page, so it always matches. It shows no price.

### Boxes

Every box is drawn like the van: one solid ink outline, 1.5px, or 2px on ordinary 1x desktop screens, which would otherwise round it down to 1px (`.card,.box,.offer` in `assets/styles.css`, part 7). The founding offer (ended 2026-12-25, removed from the site and offers.json) was the only dashed one; `.offer` is unused now. The recommended package is filled yellow (`.pkg.pop`). Boxes are 14px round, buttons and fields 10px, and only tags and chips are pills.

## Publishing

The site is hosted on GitHub Pages (deploy from `main`, root folder; custom domain in `CNAME`). DNS stays at Wix: `callesgroup.com` A records point to GitHub Pages and `www` is a CNAME to `niko-niko2.github.io`. Every push to `main` goes live.

1. `python3 tools/build.py`
2. Check it locally: `python3 -m http.server 8765`, then open http://localhost:8765 at phone and desktop widths.
3. Commit and push to `main`. GitHub Pages deploys it in about a minute.

GitHub Pages serves every file in the repo, including `src/`, `partials/`, `tools/`, `data/` and this README (the repo is public anyway). `robots.txt` asks search engines to skip those folders so only the real pages get indexed.

`llms.txt` (root) is a plain-text summary of the business for AI tools (ChatGPT, Perplexity, Google AI). `tools/build.py` writes it from `data/offers.json` on every build, so never hand-edit it. It is not in the sitemap on purpose (sitemaps are for pages).

Wix still runs the quote form and invoices. `js/wix/` holds Wix's form scripts, unchanged (`config.js` holds the site's public client ID). Don't edit them.

`sitemap.xml` and `site-pages.xml` are always identical. `site-pages.xml` is the one submitted to Google Search Console. Keep the `google-site-verification` meta tag on the home page (it's in `tools/build.py`).

## Hidden slots

- **Proof / reviews**: `src/index.html` has a `<section id="proof" hidden>`. Add real reviews or client work, remove `hidden`, rebuild.
- Don't add testimonials, ratings, client logos or portfolio items until they're real.

## Animation rules

These things move on their own, once each and never in a loop: the logo tows the word in on the home page and hops back into the header (once a visit; also on the thank-you page), the van drives in and its phone follows on the town and contractor pages (once a visit), the story plays, the little pages are dealt onto each package card while its price rolls, the payment line draws, text bubbles arrive, and the sample site builds itself in its phone. Everything else moves only in answer to the visitor: a question opening, a button press, the van dipping as a name is typed, the story playing again with that name, a letter bumping its neighbors when it is tapped, the price tag hauled to the flag, the pages and the logo leaning under the pointer.

1. **Things wait until they are on screen.** `site.js` adds `.in` to anything with the class `rv`; part 13 of the stylesheet decides what that looks like. Boxes and blocks of text do not fade or slide in. If the browser never reports what is on screen, everything is shown after 1.5 seconds, so nothing can stay hidden.
2. **Prices roll like a slot machine.** The first time a price (`.price`, `.item-p`, `.est-n`) is on screen, each digit spins two full turns and lands back on itself, left to right. The real price never leaves the page: the digits only show other numbers while they are visibly spinning, screen readers are given the real price for that second and a half, and the plain text is put back exactly as it was. When it lands, the box around it gets `.lit` for 0.9 seconds.

All of it uses one easing, `cubic-bezier(.2,.7,.2,1)` (`--ease`), and with "reduce motion" turned on nothing moves: everything is simply there. Before adding another moving thing, take one away. The first version of this design had too much going on and was hard on the eyes.

## Checking the work

Serve the site on port 8765 (`python3 -m http.server 8765` in this folder), then:

    python3 tools/tests/check.py         # links, anchors, titles, structured data, prices against offers.json
    python3 tools/tests/test_tools.py    # home, sample and Spanish pages, menu, typed names, text-first contact, Google Ads conversions
    python3 tools/tests/test_motion.py   # price sheets, the price roll, everything that moves, scripts off, less motion,
                                         # and sideways scroll at twelve widths, 280 to 1920px

`test_tools.py` also reads the code in the "Text Andrew" box on every page, the way a phone would. That needs `pip install zxing-cpp pillow`; without it the test says so and skips only the reading.

`test_motion.py` runs its parts side by side (about a minute). Name one to run only that: `python3 tools/tests/test_motion.py widths`. The parts are tow, home, pages_a, pages_b, rest and widths.

The browser tests need Playwright for Python and Chrome at `/usr/bin/google-chrome`. `util.py` gives them a stand-in for the Wix form, so the real form is never loaded and nothing can be sent.

Test on a true 2x screen too (start Chrome with `--force-device-scale-factor=2`). Plain device emulation rounds a 1.5px line down to 1px, which real phones do not do, and that once hid a header that ran 2px off a 390px screen. The wordmark and the two header buttons need about 470px at full size, so narrower phones get a compact header in three steps (479, 389 and 359px, part 4 of the stylesheet).
