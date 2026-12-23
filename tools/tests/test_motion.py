#!/usr/bin/env python3
"""Browser tests for the price sheet and the motion (the logo that hauls in the headline, the price roll, the dealt pages, the story, the sample).
Run with the site served on :8765 (python3 -m http.server 8765 in the repo). The parts at the bottom run side by side, about a minute in all;
name one or more to run only those: python3 test_motion.py home widths"""
import json
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from playwright.sync_api import sync_playwright
import util  # noqa: F401  (plain quotes and spaces in every text the tests read)

B = "http://localhost:8765"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = json.load(open(os.path.join(ROOT, "data", "offers.json"), encoding="utf-8"))
money = lambda n: "${:,}".format(n)
PK = [("from " if p.get("priceFrom") else "") + money(p["price"]) for p in D["packages"]]
# the home page shows the three packages, then the care plan and ads by the month
_lo = lambda xs, k: min(x[k] for x in xs)
HOME = PK + ([money(D["founding"]["price"])] if D["founding"]["spotsLeft"] else []) + ["from ${:,} /mo".format(_lo(D["carePlans"], "monthly")), "from ${:,} /mo".format(_lo(D["adPlans"]["plans"], "monthly"))]
norm = lambda xs: [re.sub(r"\s*/mo", " /mo", x) for x in xs]
ok = 0; bad = []
def check(name, cond, detail=""):
    global ok
    if cond: ok += 1
    else: bad.append("%s %s" % (name, detail))
def fresh(c):
    """A page in this context that never leaves this machine."""
    c.route("**/*", lambda r: r.continue_() if r.request.url.startswith((B, "data:")) else r.abort())
    return c.new_page()

TXT = "(sel)=>[...document.querySelectorAll(sel)].map(e=>e.textContent.replace(/\\s+/g,' ').trim())"
WID = "(sel)=>[...document.querySelectorAll(sel)].map(e=>e.getBoundingClientRect().width)"
PRICES = ".item-p,.price"
PAGES = ["index.html", "sample.html", "es.html", "muestra.html", "pricing.html", "care-plans.html", "contact.html", "faq.html", "get-found.html", "contractors.html", "pay-deposit.html", "thank-you.html",
         "privacy-policy.html", "404.html", "web-design-elgin.html", "web-design-bartlett.html", "web-design-st-charles.html"]


def phone(br):
    c = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, has_touch=True)
    pg = fresh(c); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" and "Failed to load resource" not in m.text else None)  # the form's own service is out of reach here
    return pg, errs, lambda: pg.evaluate("document.querySelectorAll('.reel-c').length")


def home(br, br1):
    """The home page on a phone with normal motion, then the sample page, care plans and pricing: every price rolls once and lands as it was."""
    pg, errs, cells = phone(br)
    pg.goto(B + "/index.html", wait_until="load"); pg.wait_for_timeout(500)
    before_t, before_w = pg.evaluate(TXT, "#price .price"), pg.evaluate(WID, "#price .price")
    check("home shows the packages, the founding offer, the care plan and ads", norm(before_t) == HOME, str(before_t))
    check("nothing rolls before the prices are on screen", cells() == 0)
    check("three package cards", pg.locator("#price .pkgs .card").count() == 3)
    check("one little page per page you can have", pg.evaluate("[...document.querySelectorAll('#price .sheets')].map(s=>s.children.length)") == [int(re.search(r"\d+", x["pages"]).group()) for x in D["packages"]])
    check("home keeps it simple: no estimate, calculator or sample phone", pg.locator("#est,#calc,#ps,#price input").count() == 0)
    check("each card opens its place on the pricing page", pg.evaluate("[...document.querySelectorAll('#price .pkgs .card')].map(a=>a.getAttribute('href'))") == ["/pricing.html#p-" + x["key"] for x in D["packages"]])
    pg.evaluate("document.querySelector('#price .pkgs').scrollIntoView()"); pg.wait_for_timeout(560)
    check("the little pages are dealt out", pg.evaluate("[...document.querySelectorAll('#price .sheets i')].some(e=>e.getAnimations().length)"))
    check("prices roll once on screen", cells() >= 4, str(cells()))
    sr = pg.evaluate(TXT, "#price .sr")
    check("screen readers still get the real price while it rolls", len(sr) >= 1 and all(x in " ".join(HOME) for x in sr), str(sr[:3]))
    check("the rolling digits are hidden from screen readers", pg.evaluate("[...document.querySelectorAll('#price .reel-c')].every(c=>c.closest('[aria-hidden=true]'))"))
    mid_w = pg.evaluate(WID, "#price .price")
    check("no width jump while rolling", all(abs(a - b) < 0.6 for a, b in zip(before_w, mid_w)), str([round(a - b, 2) for a, b in zip(before_w, mid_w)]))
    pg.wait_for_timeout(1500)
    check("card lights when the price lands", pg.locator("#price .card.lit").count() >= 1)
    pg.wait_for_timeout(1900)
    after_t, after_w = pg.evaluate(TXT, "#price .price"), pg.evaluate(WID, "#price .price")
    check("prices are exactly as before after the roll", after_t == before_t, str(after_t))
    check("widths are exactly as before after the roll", all(abs(a - b) < 0.05 for a, b in zip(before_w, after_w)))
    check("roll parts are removed", pg.evaluate("document.querySelectorAll('#price .reel-c,#price .sr').length") == 0)
    check("light goes off again", pg.locator("#price .card.lit").count() == 0)
    pg.evaluate("scrollTo(0,0)"); pg.wait_for_timeout(200); pg.evaluate("document.querySelector('#price .pkgs').scrollIntoView()"); pg.wait_for_timeout(400)
    check("rolls only once", cells() == 0)

    # ---------- sample page: the estimate ----------
    pg.goto(B + "/sample.html", wait_until="load"); pg.wait_for_timeout(400)
    check("add-ons and care sit in grouped boxes", pg.locator("#price .box.group").count() == 2 and pg.locator("#price .box.group .item").count() == 4)
    check("the three-slider calculator is gone", pg.locator("#worth,#calc").count() == 0)

    # ---------- care plans: monthly prices only ----------
    pg.goto(B + "/care-plans.html", wait_until="load"); pg.wait_for_timeout(400)
    first = "document.querySelector('.plan .price').textContent.replace(/\\s+/g,'')"
    pg.evaluate("document.querySelector('.plan .price').scrollIntoView({block:'center'})"); pg.wait_for_timeout(400)
    rolling = pg.evaluate("document.querySelectorAll('.plan .reel-c').length")
    check("care plan prices roll", rolling >= 2, str(rolling))
    pg.wait_for_timeout(2600)
    check("monthly price lands", pg.evaluate(first) == money(D["carePlans"][0]["monthly"]) + "/mo", pg.evaluate(first))
    check("no yearly switch", pg.evaluate("document.querySelectorAll('.seg').length") == 0)
    check("no roll parts left on care plans", pg.evaluate("document.querySelectorAll('.reel-c').length") == 0)
    check("plan cards have the strong outline", pg.evaluate("getComputedStyle(document.querySelector('.card.plan')).borderTopWidth") == "1.5px")

    # ---------- packages page: cards are stacked on a phone, each price rolls as it comes into view ----------
    pg.goto(B + "/pricing.html", wait_until="load"); pg.wait_for_timeout(400)
    check("all three package cards are in one column", pg.evaluate("new Set([...document.querySelectorAll('.pkgs .pkg')].map(e=>Math.round(e.getBoundingClientRect().left))).size") == 1 and pg.locator(".row.swipe").count() == 0)
    pg.evaluate("document.querySelector('#p-launch .price').scrollIntoView({block:'center'})"); pg.wait_for_timeout(450)
    check("first package card rolls", pg.evaluate("document.querySelectorAll('#p-launch .reel-c').length") == 4)
    check("a card further down waits", pg.evaluate("document.querySelectorAll('#p-premium .reel-c').length") == 0)
    pg.wait_for_timeout(2400)
    pg.evaluate("document.querySelector('#p-premium .price').scrollIntoView({block:'center'})"); pg.wait_for_timeout(500)
    check("scrolling to a card rolls its price", pg.evaluate("document.querySelectorAll('#p-premium .reel-c').length") == 4)
    pg.wait_for_timeout(2400)
    check("when you pay: stops wait off screen", pg.evaluate("getComputedStyle(document.querySelector('.payline li')).opacity") == "0")
    pg.evaluate("document.querySelector('.payline').scrollIntoView({block:'center'})"); pg.wait_for_timeout(2200)
    check("when you pay: all four stops arrive", pg.evaluate("[...document.querySelectorAll('.payline li')].every(e=>getComputedStyle(e).opacity==='1')"))
    pg.evaluate("const m=document.querySelector('.more-plans'); m.open = true; m.scrollIntoView({block:'center'})"); pg.wait_for_timeout(1200)
    check("opening Need more shows the two bigger plans", pg.evaluate("['care-plus','care-growth'].every(i=>getComputedStyle(document.getElementById(i)).opacity==='1')"))
    check("package prices right after rolling", pg.evaluate(TXT, ".pkg .price")[:3] == PK, str(pg.evaluate(TXT, ".pkg .price")[:3]))
    check("package cards have the strong outline", pg.evaluate("getComputedStyle(document.querySelector('#p-launch')).borderTopWidth") == "1.5px")
    check("recommended card is filled yellow", pg.evaluate("getComputedStyle(document.querySelector('#p-growth')).backgroundColor") == "rgb(255, 198, 41)")

    check("no page errors", not errs, str(errs[:4]))


def every_page(br, pages):
    """Scroll through each page: nothing left behind, no errors, text unchanged."""
    pg, errs, cells = phone(br)
    for page in pages:
        pg.goto(B + "/" + page, wait_until="load"); pg.wait_for_timeout(2700)  # let anything on the first screen finish rolling
        t0 = pg.evaluate(TXT, PRICES)
        check("first-screen rolls finish on " + page, cells() == 0, str(cells()))
        h = pg.evaluate("document.documentElement.scrollHeight")
        y = 0
        while y < h:
            pg.evaluate("scrollTo(0,%d)" % y); pg.wait_for_timeout(120); y += 500
        pg.wait_for_timeout(2900)
        t1 = pg.evaluate(TXT, PRICES)
        check("prices unchanged after scrolling " + page, t0 == t1 and all(re.search(r"\d", t) or t in ("Half", "The rest") for t in t1), str([(a, b) for a, b in zip(t0, t1) if a != b][:3] or [t for t in t1 if not re.search(r"\d", t)]))
        check("nothing left rolling on " + page, cells() == 0, str(cells()))
        check("nothing hidden on " + page, pg.evaluate("[...document.querySelectorAll('.rv')].filter(e=>e.offsetParent&&!e.closest('details:not([open])')&&e.getBoundingClientRect().left<innerWidth-8&&getComputedStyle(e).opacity!=='1').length") == 0)  # plans inside a closed "Need more?" wait for the tap
        check("no sideways scroll on " + page, pg.evaluate("document.documentElement.scrollWidth-document.documentElement.clientWidth") == 0)
        check("no word loses the space beside it on " + page, pg.evaluate("[...document.querySelectorAll('.nb')].filter(e=>/flex|grid/.test(getComputedStyle(e.parentElement).display)&&[...e.parentElement.childNodes].some(n=>n.nodeType===3&&n.nodeValue.trim())).map(e=>e.parentElement.textContent.trim().slice(0,60))") == [])
        check("curly quotes in the text on " + page, pg.evaluate("(()=>{const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n,b=[];while(n=w.nextNode())if(/['\"]/.test(n.nodeValue)&&!n.parentElement.closest('script,style,#quote,noscript'))b.push(n.nodeValue.trim());return b})()") == [])
    check("no page errors on " + pages[0] + " and on", not errs, str(errs[:4]))


def pages_a(br, br1): every_page(br, PAGES[0::2])
def pages_b(br, br1): every_page(br, PAGES[1::2])


def tow(br, br1):
    """The opening of the home pages and the thank-you page, on a clock that only moves when told to."""
    def opening(page, w=390, h=844, **kw):
        c = br1.new_context(viewport={"width": w, "height": h}, **kw); pg = fresh(c); pg.errs = []
        pg.on("pageerror", lambda e: pg.errs.append(str(e))); pg.clock.install(time=0)
        pg.goto(B + "/" + page, wait_until="load"); pg.evaluate("document.fonts.ready.then(()=>1)"); pg.clock.pause_at(pg.evaluate("Date.now()") / 1000 + .02)
        return pg
    lefts = lambda pg: pg.evaluate("[...document.querySelectorAll('.tow-w i')].map(i=>i.getBoundingClientRect().left)")
    seen = lambda pg, sel: pg.evaluate("s=>getComputedStyle(document.querySelector(s)).visibility==='visible'", sel)
    over = lambda pg: pg.locator(".fly").count() == 0 and seen(pg, ".brand-m") and pg.evaluate("[...document.querySelectorAll('.tow-w i')].every(i=>!i.style.transform)")
    for page, w, h in (("index.html", 390, 844), ("index.html", 1280, 800), ("es.html", 390, 844), ("thank-you.html", 390, 844)):
        name = "%s at %dpx" % (page, w); pg = opening(page, w, h); logo = lambda: pg.evaluate("document.querySelector('.tow .fly-m').getBoundingClientRect().toJSON()")
        pg.clock.run_for(200); box = logo()
        check("the tow starts with the logo out of the header, on the yellow, and the word still off the screen: " + name, min(lefts(pg)) >= w - 1 and 0 < box["left"] and box["right"] <= w + 6 and not seen(pg, ".brand-m"), str((min(lefts(pg)), box)))
        pg.clock.run_for(1100); mid = lefts(pg)
        check("then the word is on its way behind it: " + name, logo()["left"] < box["left"] - 60 and mid[0] < w and all(a < b for a, b in zip(mid, mid[1:])), str(mid))
        check("nothing pokes out sideways: " + name, pg.evaluate("document.documentElement.scrollWidth-document.documentElement.clientWidth") == 0)
        pg.clock.run_for(4200); there = lefts(pg)
        check("it ends as the page is written: the word in place, the logo back in the header, nothing left over: " + name, over(pg), pg.evaluate("document.documentElement.className"))
        check("the line under the pulling word shows: " + name, page == "thank-you.html" or seen(pg, ".tow em i"))
        calm = opening(page, w, h, reduced_motion="reduce"); want = lefts(calm)
        check("less motion: there from the start, in the same place: " + name, over(calm) and all(abs(a - b) < .1 for a, b in zip(there, want)), str((there, want)))
        # Both lines fill the column. The numbers behind that (TOW in tools/build.py) come from the typeface, so they are measured against it here.
        off = calm.evaluate("""() => { const c = document.createElement('canvas'), x = c.getContext('2d', {willReadFrequently: true}), h = document.querySelector('.tow h1'), n = v => +h.style.getPropertyValue(v), out = [], F = 250;
            for (const [sel, ink, space, kern] of [['.tow-a', '--a', '--ax', 'normal'], ['.tow-w', '--w', '--wx', 'none']]) {
                const t = document.querySelector(sel).textContent.replace(/\u00a0/g, ' '); c.width = F * 11; c.height = F * 1.4;
                x.font = '800 ' + F + 'px "Big Shoulders"'; x.fontKerning = kern; x.fillText(sel === '.tow-w' ? t.toUpperCase() : t, F, F);
                const d = x.getImageData(0, 0, c.width, c.height).data; let l = 1e9, r = 0;
                for (let i = 3; i < d.length; i += 4) if (d[i] > 127) { const px = (i >> 2) % c.width; if (px < l) l = px; if (px > r) r = px; }
                out.push(Math.abs((r + 1 - l) / F - n(ink)), Math.abs(l / F - 1 - n(space))); }
            return out.map(v => +v.toFixed(3)); }""")
        check("the two lines are as wide as tools/build.py says: " + name, max(off) <= .01, str(off))
        if w > 1000: check("desktop: the buttons are on the first screen", calm.evaluate("document.querySelector('.hero .tf').getBoundingClientRect().bottom") <= h)
        # a tapped letter bumps the others, and they settle where they were
        i = pg.locator(".tow-w i").nth(2).bounding_box(); pg.mouse.click(i["x"] + 4, i["y"] + i["height"] / 2); pg.clock.run_for(100)
        check("a tapped letter moves: " + name, max(abs(a - b) for a, b in zip(lefts(pg), there)) > 2)
        pg.clock.run_for(2500); check("and settles where it was: " + name, over(pg) and lefts(pg) == there, str((lefts(pg), there)))
        check("no page errors in the tow: " + name, not pg.errs, str(pg.errs)); pg.context.close(); calm.context.close()
    for w, h in ((390, 844), (1920, 1080)):  # both show the story's phone on the first screen
        pg = opening("index.html", w, h); step = lambda: pg.locator("#story").get_attribute("data-step")
        pg.wait_for_timeout(300); pg.clock.run_for(1800); pg.wait_for_timeout(300); early = step(), pg.locator(".fly").count()
        pg.clock.run_for(3000); check("one thing at a time: the phone below waits until the tow is over, at %dpx" % w, early == ("0", 2) and step() == "1", str((early, step())))
    pg = opening("index.html"); pg.clock.run_for(1200); pg.set_viewport_size({"width": 844, "height": 390}); pg.clock.run_for(60)
    check("turning the phone halfway through ends it at once", over(pg) and seen(pg, ".tow em i"))
    pg = opening("index.html"); pg.clock.run_for(1200); pg.set_viewport_size({"width": 390, "height": 760}); pg.clock.run_for(60)
    check("a phone's address bar coming or going does not", pg.locator(".fly").count() == 2)
    pg = opening("index.html"); pg.clock.run_for(1500); pg.evaluate("scrollTo(0,120)"); pg.clock.run_for(3500)
    check("scrolling halfway through leaves nothing behind", over(pg) and not pg.errs, str(pg.errs))
    # site.js never arrives: the word comes in by itself and the logo is back
    c = br1.new_context(viewport={"width": 390, "height": 844}); pg = c.new_page(); pg.route("**/*", lambda q: q.abort() if "site.js" in q.request.url or not q.request.url.startswith(B) else q.continue_())
    pg.goto(B + "/index.html", wait_until="load"); at = lambda: pg.evaluate("document.querySelector('.tow-w').getBoundingClientRect().left")
    was, pg_mark = at(), seen(pg, ".brand-m")
    check("the white website scene doesn't flash by while the page loads", pg.evaluate("['.sc-1','.sc-2'].map(s=>getComputedStyle(document.querySelector(s)).opacity).join()") == "1,0")
    pg.wait_for_timeout(5200)
    check("without its script the word slides in by itself", was > 380 and at() < 24 and not pg_mark and seen(pg, ".brand-m"), str((was, at())))


def rest(br, br1):
    """Desktop, the second page of a visit, less motion, scripts off, and a browser that never reports what is on screen."""
    pg, errs, cells = phone(br)
    pg.goto(B + "/es.html", wait_until="load"); pg.wait_for_timeout(300)
    check("Spanish prices intact", pg.evaluate(TXT, "#price .price")[:2] == PK[:2] and "$79" in pg.inner_text("#price .rates"))
    parked = lambda: pg.evaluate("document.documentElement.classList.contains('parked')")
    check("the tow plays on the first home page of a visit, in either language, not on the second", not parked() and pg.goto(B + "/index.html") and parked())
    pg.goto(B + "/muestra.html", wait_until="load"); pg.wait_for_timeout(300)
    check("Spanish sample: care price intact", "desde $79/mes" in " ".join(pg.evaluate(TXT, "#price .item-p")))
    # on the town pages the van drives in by itself, once per visit: on the next one it is already parked, and a reload plays it again
    check("the van drives in on the first town page of a visit", pg.goto(B + "/web-design-elgin.html") and pg.evaluate("document.querySelector('.van').getAnimations().length") == 1)
    check("and stands parked on the second", pg.goto(B + "/web-design-bartlett.html") and pg.evaluate("document.querySelector('.van').getAnimations().length") == 0)
    pg.reload(); check("a reload plays it again", pg.evaluate("document.querySelector('.van').getAnimations().length") == 1)
    check("a town page shows the same three packages as the home page", pg.locator("#price .card.pkg").count() == 3 and pg.locator(".prows").count() == 0)

    # ---------- desktop ----------
    c = br1.new_context(viewport={"width": 1280, "height": 800})
    pg = fresh(c); pg.goto(B + "/sample.html", wait_until="load"); pg.wait_for_timeout(1300)
    check("sample phone is marked in", pg.evaluate("document.querySelector('.phone').classList.contains('in')"))
    check("sample content fully visible after build-in", pg.evaluate("[...document.querySelectorAll('.ps>*')].every(e=>getComputedStyle(e).opacity==='1')"))
    pg.goto(B + "/index.html", wait_until="load"); pg.wait_for_timeout(1300)
    pg.wait_for_timeout(3200)
    # "What's one job worth to you?": one heave per job, up to the flag, and a second tap takes over from the first
    pg.evaluate("document.querySelector('#payback').scrollIntoView({block:'center',behavior:'instant'})"); lit = lambda: pg.locator("#payback .marks .on").count()
    pg.click("#pbJobs button:nth-child(2)"); pg.wait_for_timeout(700)
    check("payback: the price tag is on its way, the flag not yet yellow", pg.locator("#payback .marks g").count() == 3 and lit() < 3 and pg.locator("#payback .paid").count() == 0)
    pg.wait_for_timeout(2700); check("payback: three heaves for three jobs, then the flag", lit() == 3 and pg.locator("#payback .paid").count() == 1, str(lit()))
    pg.click("#pbJobs button:nth-child(1)"); pg.wait_for_timeout(600); pg.click("#pbJobs button:nth-child(4)"); pg.wait_for_timeout(3600)
    check("payback: a new tap starts over", lit() == 1 and pg.locator("#payback .marks g").count() == 1 and pg.locator("#payback .paid").count() == 1, str(lit()))
    check("story waits until it is on screen", pg.get_attribute("#story", "data-step") == "0")
    pg.evaluate("document.querySelector('#why').scrollIntoView()"); pg.wait_for_timeout(1000)
    check("story starts on the search scene", pg.get_attribute("#story", "data-step") == "1" and pg.locator(".story.play").count() == 1)
    pg.wait_for_timeout(6600)
    check("story plays through once and rests on the call", pg.get_attribute("#story", "data-step") == "3")
    pg.wait_for_timeout(3600)
    check("story does not loop", pg.get_attribute("#story", "data-step") == "3")
    pg.fill("#tryBiz", "Garcia Roofing"); check("typing a name leaves the scene alone", pg.get_attribute("#story", "data-step") == "3")
    pg.keyboard.press("Enter"); pg.wait_for_timeout(200)
    check("Enter plays the story again with the name in it", pg.get_attribute("#story", "data-step") == "1" and pg.locator(".story.play").count() == 1 and pg.inner_text(".sc-row.you b") == "Garcia Roofing")
    pg.evaluate("scrollTo(0,0)"); pg.wait_for_timeout(300)
    tops = pg.evaluate("[...document.querySelectorAll('#price .pkgs .price')].map(e=>Math.round(e.getBoundingClientRect().top))")
    check("desktop: three prices on one line", len(set(tops)) == 1, str(tops))
    check("desktop no sideways scroll", pg.evaluate("document.documentElement.scrollWidth-document.documentElement.clientWidth") == 0)
    check("ordinary desktop screens get a 2px outline", pg.evaluate("getComputedStyle(document.querySelector('#price .card')).borderTopWidth") == "2px")
    c.close()

    # ---------- reduced motion: nothing moves, everything is there ----------
    c = br.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
    pg = fresh(c); pg.goto(B + "/index.html", wait_until="load"); pg.wait_for_timeout(300)
    check("reduced motion: cards, headline and thread visible at once", pg.evaluate("[...document.querySelectorAll('.card.rv,.tow-w,.thread li,.sheets i')].every(b=>getComputedStyle(b).opacity==='1')"))
    pg.evaluate("document.querySelector('#price').scrollIntoView()"); pg.wait_for_timeout(450)
    check("reduced motion: prices do not roll", pg.evaluate("document.querySelectorAll('.reel-c').length") == 0)
    check("reduced motion: prices shown", norm(pg.evaluate(TXT, "#price .price")) == HOME)
    pg.goto(B + "/sample.html", wait_until="load"); pg.wait_for_timeout(300)
    check("reduced motion: sample visible at once", pg.locator(".ps>*").count() > 3 and pg.evaluate("[...document.querySelectorAll('.ps>*')].every(e=>getComputedStyle(e).opacity==='1')"))
    c.close()

    # ---------- scripts off ----------
    c = br.new_context(viewport={"width": 390, "height": 844}, java_script_enabled=False)
    pg = fresh(c); pg.goto(B + "/index.html", wait_until="load")
    check("scripts off: cards and prices visible", pg.is_visible("#price .card") and pg.inner_text("#price .card >> nth=0 >> .price") == HOME[0])
    check("scripts off: the text button, the whole headline and the video link show, the name field does not", pg.is_visible(".hero .btn-primary") and 0 <= pg.locator(".tow-w").bounding_box()["x"] < 24 and pg.is_visible("#watch") and not pg.is_visible("#tryForm"))
    pg.goto(B + "/sample.html", wait_until="load")
    check("scripts off: sample visible", pg.is_visible("#psName"))
    pg.goto(B + "/pricing.html", wait_until="load")
    check("scripts off: package cards visible", pg.is_visible("#p-launch .price"))
    c.close()

    # ---------- a browser that never reports what is on screen: everything still shows ----------
    c = br.new_context(viewport={"width": 390, "height": 844})
    c.add_init_script("window.IntersectionObserver=function(){this.observe=function(){};this.unobserve=function(){};this.disconnect=function(){}};")
    pg = fresh(c); pg.goto(B + "/pricing.html", wait_until="load"); pg.wait_for_timeout(2700)
    check("safety net shows the boxes", pg.evaluate("[...document.querySelectorAll('.card.rv')].every(b=>getComputedStyle(b).opacity==='1')"))
    c.close()


def widths(br, br1):
    """No sideways scroll on any page, at eleven widths, on a true 2x screen."""
    c = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, has_touch=True, reduced_motion="reduce")
    pg = fresh(c); over = {}; margins = {}
    for page in PAGES:
        pg.goto(B + "/" + page, wait_until="load"); pg.wait_for_timeout(100)
        for w in (280, 320, 344, 360, 375, 390, 430, 768, 940, 1100, 1280, 1920):
            pg.set_viewport_size({"width": w, "height": 844}); pg.wait_for_timeout(40)
            o = pg.evaluate("document.documentElement.scrollWidth-document.documentElement.clientWidth")
            over.setdefault(w, []); margins.setdefault(w, [])
            if o: over[w].append("%s:%d" % (page, o))
            if w <= 430: margins[w].append((pg.evaluate("innerWidth-document.querySelector('.hdr-m,.hdr-cta').getBoundingClientRect().right"), page))
    for w in over:
        check("no sideways scroll at %dpx" % w, not over[w], str(over[w]))
        if margins[w]: check("header buttons keep a margin at %dpx" % w, min(margins[w])[0] >= 13.5, str(min(margins[w])))


PARTS = {"tow": tow, "home": home, "pages_a": pages_a, "pages_b": pages_b, "rest": rest, "widths": widths}


def run(name):
    with sync_playwright() as p:
        # A true 2x screen, like a phone. (Plain emulation rounds a 1.5px outline down to 1px, which real phones do not.)
        br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--force-device-scale-factor=2"])
        br1 = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])  # an ordinary 1x desktop screen
        try: PARTS[name](br, br1)
        except Exception as e: bad.append("%s stopped: %s" % (name, str(e)[:300]))
        br.close(); br1.close()
    return ok, bad


if __name__ == "__main__":
    names = [n for n in sys.argv[1:] if n in PARTS] or list(PARTS)
    with ProcessPoolExecutor(len(names)) as ex: results = list(ex.map(run, names))
    print("passed", sum(r[0] for r in results), "failed", sum(len(r[1]) for r in results))
    for r in results:
        for b in r[1]: print("  FAIL", b)
    sys.exit(1 if any(r[1] for r in results) else 0)
