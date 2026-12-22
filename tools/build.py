#!/usr/bin/env python3
"""Builds every page of callesgroup.com.

  python3 tools/build.py

Inputs
  data/offers.json   every price, package, plan, extra, policy and FAQ (the one source of truth)
  partials/*.html    head, header, footer and the closing call-to-action band
  src/*.html         the copy for each page, with {{tokens}} that pull from offers.json
  tools/towns.py     the local copy for each town page

Output: finished .html files in the repo root, plus sitemap.xml and site-pages.xml.

Each src file starts with a meta comment:
  <!--meta {"title": "...", "description": "...", "nav": "home", "index": true, "schema": ["business"]} -->

Tokens look like {{name}} or {{name arg arg}}. See TOKENS at the bottom of this file.
"""
import datetime
import hashlib
import html
import json
import os
import re
import sys
from urllib.parse import quote as urlquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
D = json.load(open(os.path.join(ROOT, "data", "offers.json"), encoding="utf-8"))
B = D["business"]
BASE = B["siteUrl"]
FLAGS = D["flags"]
esc = html.escape
LANG = "en"  # the language of the page being built; build_src sets it from the page's meta

# Every interface word that changes with the language. Page copy lives in src/*.html.
STR = {
    "en": {"skip": "Skip to content", "ogalt": "A little website in work boots pulls a van loaded with cash. Make your website pull its weight.", "navLabel": "Main", "close": "Close", "menu": "Menu", "home": "/", "homeName": "Home",
           "book": "Text Andrew", "bookShort": "Text Andrew", "typed": "Your text, already typed",
           "formBtn": "Contact form", "formHref": "/contact.html#form", "reply": "Or text %s. We reply in under an hour, 7 AM to 9 PM.",
           "smsBody": "Hi Andrew, I want a website for my %sbusiness.", "pickBody": "Hi Andrew, I want a website for my business. I'm interested in %s.",
           "adsBody": "Hi Andrew, I want ads for my business. I'm interested in %s.",
           "langHref": "/es.html", "langOther": "es", "langName": "Español", "callText": "Call or text",
           "pagesLabel": "Pages", "contactLabel": "Contact", "areaLabel": "Web design near you", "privacy": "Privacy policy",
           "popular": "Recommended", "spots": "%d of %d spots left. Ends at 3 clients or %s, whichever comes first.", "due": "Due today",
           "start": "%s to start", "startFrom": "Half to start", "normally": "normally %s", "perDay": "About %s a day", "rounds": "%d rounds of changes",
           "from": "from", "mo": "/mo",
           "care": ("Care plan", "Keeps your site online and up to date. Cancel anytime."),
           "logo": "3 designs to choose from, 2 rounds of changes and all the files.",
           "photos": "We come to you. Up to 1 hour and 25 edited photos.",
           "groups": ("Add-ons", "Monthly care"), "pages": "%s pages",
           "est": {"optional": "Optional", "included": "With every website",
                   "incl": "What's included", "plus": "Everything in %s, plus:", "title": "Your estimate",
                   "total": "One-time total", "start": "To start", "monthly": "Monthly care", "bar": "Your estimate",
                   "fine": "This is an estimate, not a quote. You get your exact price in writing before any work starts.",
                   "text": "Text Andrew this estimate", "kit": "%s.", "alone": "%s on its own.", "withSite": "With a website",
                   "carePlans": "How the care plan works",
                   "site": "%s website", "inKit": "In the Brand Kit", "inPremium": "In Premium", "founding": "Founding client rate: %s for %s.",
                   "sms": "Hi Andrew%s. My estimate from your site: %s. One-time total %s%s. I want a website for my business.",
                   "smsMe": ", it's %s", "smsCare": ", plus the monthly care plan"}},
    "es": {"skip": "Ir al contenido", "ogalt": "Un sitio web con botas de trabajo jala una camioneta cargada de dinero.", "navLabel": "Principal", "close": "Cerrar", "menu": "Menú", "home": "/es.html", "homeName": "Inicio",
           "book": "Mándele un texto a Andrew", "bookShort": "Mensaje", "typed": "Su mensaje, ya escrito",
           "formBtn": "Formulario (en inglés)", "formHref": "/contact.html#form", "reply": "O escriba al %s. Le respondemos en menos de una hora, de 7 AM a 9 PM, en español.",
           "smsBody": "Hola Andrew, quiero una página web para mi negocio%s.", "pickBody": "Hola Andrew, quiero una página web para mi negocio. Me interesa %s.",
           "adsBody": "Hola Andrew, quiero anuncios para mi negocio. Me interesa %s.",
           "langHref": "/", "langOther": "en", "langName": "English", "callText": "Llame o escriba al",
           "pagesLabel": "Páginas", "contactLabel": "Contacto", "areaLabel": "Zonas (en inglés)", "tagline": "Con base en Elgin, IL. Servimos a todo Chicagoland.", "privacy": "Política de privacidad (en inglés)",
           "popular": "Recomendado", "spots": "Quedan %d de %d lugares. Termina con 3 clientes o el %s, lo que pase primero.", "due": "A pagar hoy",
           "start": "%s para empezar", "startFrom": "La mitad para empezar", "normally": "normalmente %s", "perDay": "Como %s al día", "rounds": "%d rondas de cambios",
           "from": "desde", "mo": "/mes",
           "care": ("Plan de mantenimiento", "Mantiene su sitio en línea y al día. Cancele cuando quiera."),
           "logo": "3 propuestas, 2 rondas de cambios y todos los archivos.",
           "photos": "Vamos a su negocio. Hasta 1 hora y 25 fotos editadas.",
           "groups": ("Extras", "Mantenimiento mensual"), "pages": "%s páginas",
           "est": {"optional": "Opcional", "included": "Con cada sitio web",
                   "incl": "Qué incluye", "plus": "Todo lo de %s, más:", "title": "Su estimado",
                   "total": "Total de un solo pago", "start": "Para empezar", "monthly": "Mantenimiento mensual", "bar": "Su estimado",
                   "fine": "Es un estimado, no una cotización. Su precio exacto se lo damos por escrito antes de empezar.",
                   "text": "Mandarle este estimado a Andrew", "kit": "%s.", "alone": "%s por separado.", "withSite": "Con un sitio web",
                   "carePlans": "Cómo funciona el plan (en inglés)",
                   "site": "Sitio web %s", "inKit": "En el Brand Kit", "inPremium": "En Premium", "founding": "Precio de cliente fundador: %s por %s.",
                   "sms": "Hola Andrew%s. Mi estimado de su sitio: %s. Total de un solo pago %s%s. Quiero una página web para mi negocio.",
                   "smsMe": ", soy de %s", "smsCare": ", más el plan de mantenimiento mensual"}},
}


def part(name):
    return open(os.path.join(ROOT, "partials", name + ".html"), encoding="utf-8").read()


def fill(t, values):
    return re.sub(r"\{\{(\w+)\}\}", lambda m: str(values.get(m.group(1), m.group(0))), t)


def money(n):
    return "${:,}".format(n)


def pmoney(x):
    """A package price as shown: "$1,500", or "from $3,500" for a package priced by quote (priceFrom)."""
    return ("%s %s" % (STR[LANG]["from"], money(x["price"]))) if x.get("priceFrom") else money(x["price"])


def start_text(p):
    """What starts a package, as shown: "$750 to start" (half the price, from the payment policy). A package priced by quote says "Half to start"."""
    L = STR[LANG]
    return L["startFrom"] if p.get("priceFrom") else L["start"] % money(p["price"] // 2)


def per_day(monthly):
    """A monthly price as a daily one: $79 a month is about $2.60 a day (12 months over 365 days, to the nearest dime)."""
    return "$%.2f" % (round(monthly * 12 / 365 * 10) / 10)


def care_low():
    return min(D["carePlans"], key=lambda c: c["monthly"])


def find(lst, key):
    for x in lst:
        if x["key"] == key:
            return x
    raise KeyError(key)


COMMON = {"phone": B["phoneDisplay"], "phoneHref": B["phoneHref"], "email": B["email"],
          "replyTime": B["replyTime"], "tagline": B["tagline"], "base": BASE, "smsHref": B["smsHref"]}

# ---------- text-first contact ----------
# Two choices on every page: "Text Andrew" opens the visitor's messages app with a hello already typed, "Contact form" is the second way in.
# On package, plan and ads cards, phones get the text button and computers get the form (760px, .tf-m / .tf-d in assets/styles.css).
PAGE_FOR = ""  # what the page is about, for the typed hello: "contracting", "Elgin". Set from a page's "smsFor" meta, and per town.
HELLO = ""     # a page about something else types its own words after "Hi Andrew, ": a page's "hello" meta (FAQ, pay deposit, thank you).
CRUMB = ""     # the page's own name in the "Home / Pricing" line at the top. Set from a page's "crumb" meta.


def sms_href(body):
    """sms: link with a typed message. "?&body=" works on both iPhone and Android."""
    return B["smsHref"] + "?&body=" + urlquote(body, safe="")


def page_hello(website=False):
    """The text message this page types for the visitor. website=True asks for the usual one on a page that has its own."""
    if HELLO and not website:
        return "Hi Andrew, " + HELLO
    return STR[LANG]["smsBody"] % ("" if LANG == "es" or not PAGE_FOR else PAGE_FOR + " ")


def page_sms(website=False):
    return sms_href(page_hello(website))


def t_textcta(where="page"):
    """The main call to action, two choices only: "Text Andrew" and "Contact form". The line under them gives the number
    (for computers with no texting app) and the reply promise. {{textcta here}} leaves out the form button
    (the form sits right beside it), {{textcta lp}} points it at the form on the same page."""
    L = STR[LANG]
    form = "" if where == "here" else '<a class="btn btn-ghost" href="%s">%s</a>' % ("#form" if where == "lp" else L["formHref"], esc(L["formBtn"]))
    return ('<div class="tf"><a class="btn btn-primary" href="%s">%s</a>%s</div><p class="small muted tf-reply">%s</p>'
            % (esc(page_sms()), esc(L["book"]), form, esc(L["reply"] % B["phoneDisplay"])))


def draft():
    """The visitor's own first text, already typed. Once they have given their business name on any page, assets/site.js adds it (data-hello)."""
    return '<div class="draft"><span>%s</span><p data-hello>%s</p></div>' % (esc(STR[LANG]["typed"]), esc(page_hello()))


def pick_btns(key, name, cls="primary", body="pickBody"):
    """Package, care plan and ads buttons. Phones: text Andrew with the pick already typed.
    Computers: "Contact form", with the pick ticked in the form (a text link does nothing on most computers)."""
    L = STR[LANG]
    h = esc(sms_href(L[body] % name))
    if LANG == "es":
        return '<a class="btn btn-%s" href="%s">%s</a>' % (cls, h, esc(L["book"]))
    return ('<a class="btn btn-%s tf-m" href="%s">%s</a><a class="btn btn-%s tf-d" href="/contact.html?need=%s#form">%s</a>'
            % (cls, h, esc(L["book"]), cls, key, esc(L["formBtn"])))


NAV = [("home", "/", "Home"), ("pricing", "/pricing.html", "Pricing"),
       ("care", "/care-plans.html", "Care plans"), ("faq", "/faq.html", "FAQ"), ("found", "/get-found.html", "Get found")]
NAV_ES = [("home", "/es.html", "Inicio"), ("pricing", "/pricing.html", "Paquetes (en inglés)")]


# ---------- shared pieces ----------

def chev():
    return '<svg class="chev" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>'


def tick_list(items):
    return '<ul class="ticks">' + "".join("<li>%s</li>" % esc(i) for i in items) + "</ul>"


def accordion(items, cls=""):
    """items: list of (id, question, answer_html). Works with JS off (all open)."""
    out = ['<div class="acc %s">' % cls]
    for i, q, a in items:
        out.append(
            '<div class="acc-item"><h3><button type="button" class="acc-btn" aria-expanded="false" aria-controls="a-%s" id="q-%s"><span>%s</span>%s</button></h3>'
            '<div class="acc-body" id="a-%s" role="region" aria-labelledby="q-%s"><div><div class="acc-in">%s</div></div></div></div>'
            % (i, i, esc(q), chev(), i, i, a))
    out.append("</div>")
    return "".join(out)


def faq_items(ids=None, group=None):
    fs = D["faqs"]
    if ids:
        fs = [next(f for f in fs if f["id"] == i) for i in ids]
    if group:
        fs = [f for f in fs if f["group"] == group]
    return fs


# ---------- tokens ----------

def t_price(key):
    for x in D["packages"] + D["branding"] + [D["photos"]]:
        if x["key"] == key:
            return pmoney(x)
    p = find(D["carePlans"], key)
    return money(p["monthly"])


def t_from(what):
    if what == "websites":
        return money(min(p["price"] for p in D["packages"]))
    if what == "branding":
        return money(min(p["price"] for p in D["branding"]))
    if what == "care":
        return money(min(p["monthly"] for p in D["carePlans"]))
    raise KeyError(what)


def t_faq(*ids):
    return accordion([(f["id"], f["q"], "<p>%s</p>" % esc(f["a"])) for f in faq_items(ids=ids)])


def t_cta(title, text):
    """The closing section of every inside page: a question, one line, the visitor's text already typed, the two buttons."""
    return fill(part("cta"), dict(COMMON, cta_title=title, cta_text=text, draft=draft(), textcta=t_textcta()))


def t_crumbs():
    """The way back at the top of an inside page. The page's own name comes from "crumb" in its meta."""
    L = STR[LANG]
    return crumbs([(L["homeName"], L["home"]), (CRUMB, None)])


def spots_text():
    f = D["founding"]
    y, m, d = (int(x) for x in f["ends"].split("-"))
    if datetime.date(y, m, d) < datetime.date.today():
        print("WARNING: the founding offer ended %s. Set founding.spotsLeft to 0 or change founding.ends." % f["ends"])
    months = (["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
              if LANG == "en" else ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"])
    when = "%s %d, %d" % (months[m - 1], d, y) if LANG == "en" else "%d de %s de %d" % (d, months[m - 1], y)
    return STR[LANG]["spots"] % (f["spotsLeft"], f["spotsTotal"], when)


def sentence(items):
    """["Logo", "Color palette", "Fonts"] -> "logo, color palette and fonts" (Spanish joins with "y")."""
    low = [items[0]] + [x[0].lower() + x[1:] for x in items[1:]]
    return ", ".join(low[:-1]) + (" y " if LANG == "es" else " and ") + low[-1] if len(low) > 1 else low[0]


def est_parts():
    """Everything the estimate on the home page can add up, straight from offers.json."""
    es = LANG == "es"
    logo, kit, ph = find(D["branding"], "logo"), find(D["branding"], "brand-kit"), D["photos"]
    # The bundle price is written out in the note under the branding cards. Fail loudly if the two ever disagree.
    assert money(kit["withWebsite"]) in D["brandingNote"] and money(kit["withWebsite"]) in D["brandingNote_es"], "Brand Kit bundle price differs from brandingNote"
    return logo, kit, ph, es


def t_lineitems():
    """Sample pages: the estimate. The same three package cards, here to tap: the one picked turns yellow. Add-ons tick on and off,
    the care plan is always there, and the sheet beside them adds it all up. Prices and words come from offers.json.
    With scripts off it still reads as a price list, with the recommended package's total shown."""
    L, E = STR[LANG], STR[LANG]["est"]
    logo, kit, ph, es = est_parts()
    addons, care = L["groups"]
    pop = next(p for p in D["packages"] if p.get("popular"))
    picks = "".join(
        '<div class="card pkg pk rv%s" data-k="%s"><label><input class="pk-in" type="radio" name="est-site" value="%s"%s>%s</label>'
        '<details class="more"><summary>%s</summary><div>%s</div></details></div>'
        % (" on" if p is pop else "", p["key"], p["key"], " checked" if p is pop else "", pkg_face(p, pick=True), esc(E["incl"]), pkg_list(p))
        for p in D["packages"])
    rows = [("logo", logo["name"], money(logo["price"]), "", esc(L["logo"])),
            ("brand-kit", kit["name"], money(kit["withWebsite"]), esc(E["withSite"]),
             esc(E["kit"] % sentence(kit["es"]["features"] if es else kit["features"])) + " " + esc(E["alone"] % money(kit["price"]))),
            ("photo-shoot", "Sesión de fotos" if es else ph["name"], money(ph["price"]), "", esc(L["photos"]))]
    subs = "".join(
        '<label class="item" data-k="%s"><input class="pk-in" type="checkbox" value="%s"><i class="mark sq" aria-hidden="true"></i><span class="item-n">%s%s</span>'
        '<span class="item-p">%s</span><span class="item-d">%s</span></label>' % (k, k, esc(n), "<small>%s</small>" % when if when else "", pr, d)
        for k, n, pr, when, d in rows)
    carerow = ('<div class="item" data-k="care"><span class="item-n">%s</span><span class="item-p">%s</span><span class="item-d">%s <a href="/care-plans.html">%s</a></span></div>'
               % (esc(L["care"][0]), monthly(care_low()["monthly"]), esc(L["care"][1]), esc(E["carePlans"])))
    pay = D["policies"]["payment"]
    data = {
        "sites": [{"k": p["key"], "n": p["name"], "p": p["price"]} for p in D["packages"]],
        "adds": [{"k": "logo", "n": logo["name"], "p": logo["price"]},
                 {"k": "brand-kit", "n": kit["name"], "p": kit["withWebsite"], "covers": kit["includesKeys"]},
                 {"k": "photo-shoot", "n": "Sesión de fotos" if es else ph["name"], "p": ph["price"], "inside": ph["includedIn"]}],
        "founding": {"k": "launch", "p": D["founding"]["price"], "left": D["founding"]["spotsLeft"]},
        "pay": [pay["es"]["deposit"] if es else pay["deposit"], pay["es"]["over2500"] if es else pay["over2500"]],
        "t": {k: E[k] for k in ("site", "inKit", "inPremium", "founding", "sms", "smsMe", "smsCare")},
        "spots": spots_text(),
    }
    summary = (
        '<h3>%s</h3><ul class="sum-lines" id="estLines"><li><span>%s</span><b>%s</b></li></ul>'
        '<p class="sum-row sum-total"><span>%s</span><b class="est-n" id="estTotal">%s</b></p>'
        '<p class="sum-row"><span>%s</span><b id="estDep">%s</b></p>'
        '<p class="sum-row" id="estCare"><span>%s</span><b>%s</b></p>'
        '<p class="sum-row"><span>%s</span><b>$0</b></p>'
        '<p class="fine" id="estPay">%s</p><p class="fine">%s</p>'
        '<div class="btns"><a class="btn btn-primary btn-wrap" id="estText" href="%s">%s</a><a class="btn btn-ghost" href="%s">%s</a></div>'
        % (esc(E["title"]), esc(E["site"] % pop["name"]), money(pop["price"]), esc(E["total"]), money(pop["price"]), esc(E["start"]), money(pop["price"] // 2),
           esc(E["monthly"]), monthly(care_low()["monthly"]), esc(L["due"]), esc((pay["es"] if es else pay)["over2500" if pop["price"] > 2500 else "deposit"]), esc(E["fine"]),
           esc(page_sms()), esc(E["text"]), L["formHref"], esc(L["formBtn"])))
    group = lambda title, note, inner: '<h3 class="grp-h">%s <span>%s</span></h3><div class="box group">%s</div>' % (esc(title), esc(note), inner)
    return ('<div class="est" id="est" data-est="%s"><div class="est-main"><div class="pkgs" style="--rows:7">%s</div>%s%s</div>'
            '<div class="est-side"><div class="box sum" id="estSum">%s</div></div>'
            '<div class="est-stick"><a class="est-bar" id="estBar" href="#estSum" hidden><span>%s</span><b id="estBarN">%s</b></a></div></div>'
            % (esc(json.dumps(data, ensure_ascii=False), quote=True), picks, group(addons, E["optional"], subs), group(care, E["included"], carerow), summary,
               esc(E["bar"]), money(pop["price"])))


# The visitor's van, with their name and their town on the side. The wheels hang below the drawing's box so they stand on the road under it.
VAN_ART = (
    '<g class="van-body"><g class="van-rack"><path d="M330 56V34M560 56V34M790 56V34"/><path d="M300 34H850M300 20H850M340 20v14M390 20v14M440 20v14M490 20v14M540 20v14M590 20v14M640 20v14M690 20v14M740 20v14M790 20v14"/></g>%s'
    '<path class="van-side" d="M40 318 34 262Q34 234 62 224L150 192 236 74Q250 54 280 54H848Q872 54 872 78V316Q872 326 862 326H52Q42 326 40 318Z"/>'
    '<path class="van-stripe" d="M35 270 34 262Q34 250 40 242L872 242V272H35Z"/>'
    '<path class="van-dark" d="M32 296H872V316Q872 330 860 330H50Q34 330 33 314Z"/>'
    '<path class="van-glass" d="M178 190 249 92Q255 84 266 84H326V190Z"/><path class="van-line" d="M262 84V190M340 78V296"/>'
    '<path class="van-dark" d="M300 206h26v7h-26zM186 168q-16 0-16 14v12q0 8 9 8h11z"/><path class="van-lamp" d="M40 240 46 232Q56 226 74 224L66 246H38Z"/><path class="van-tail" d="M862 150h10v56h-10z"/>'
    '<text class="van-name" id="vanName" x="606" y="168" text-anchor="middle">%s</text><text class="van-sub" x="606" y="220" text-anchor="middle">%s</text></g>'
    '<g class="wheel" style="transform-origin:180px 324px"><circle class="tire" cx="180" cy="324" r="50"/><circle class="rim" cx="180" cy="324" r="29"/><path class="spokes" d="M180 300v48M156 324h48M163 307l34 34M197 307l-34 34"/></g>'
    '<g class="wheel" style="transform-origin:690px 324px"><circle class="tire" cx="690" cy="324" r="50"/><circle class="rim" cx="690" cy="324" r="29"/><path class="spokes" d="M690 300v48M666 324h48M673 307l34 34M707 307l-34 34"/></g>')


def van(you, place):
    return '<svg class="van" viewBox="0 0 900 352" aria-hidden="true">%s</svg>' % (VAN_ART % ("", you, esc(place)))


# ---------- the website that pulls its weight ----------
# The Calles Group logo as a little website in work boots, roped to a load. assets/site.js (puller) walks it; the numbers below are
# the standing pose it ends in, so with no script, or with motion turned off, the drawing is simply already there.
# Everything is drawn walking to the left on a road at y = 318.
BOOT = '<path class="boot-l" d="M-14-20H17V8Q17 14 10 14H-36Q-43 14-43 7Q-43-3-32-5L-14-10Z"/><path class="boot-s" d="M-43 14H17"/>'
MARK_CG = re.search(r'<path transform="translate\(17\.44 46\.74\)" d="([^"]+)"', open(os.path.join(ROOT, "partials", "mark.html"), encoding="utf-8").read()).group(1)
SITE = ('<rect class="win-b" x="-107.5" y="-184.3" width="215" height="184.3" rx="34"/><path class="win-l" d="M-104-133H104"/>'
        '<g class="win-f"><circle cx="-70.6" cy="-158.6" r="8.8"/><circle cx="-43.8" cy="-158.6" r="8.8"/><circle cx="-16.9" cy="-158.6" r="8.8"/>'
        '<path transform="translate(-55.9 -43.9) scale(3.839)" d="%s"/></g><rect class="belt" x="-113.5" y="-30.4" width="227" height="18.4" rx="6"/>' % MARK_CG)
# Bundles of cash, four then three then two, on the van's roof rack: x, y and a slight tilt.
CASH = [(328, -20, 0), (457, -20, 0), (586, -20, 0), (715, -20, 0), (392, -73, -1.5), (521, -73, 1), (650, -73, -1), (456, -126, -3), (586, -126, 2)]


def rig(haul, hook, box, cls=""):
    """The website and whatever it is roped to. hook is where the rope is tied to the load."""
    rope = "M261.4 188.6Q%g %g %d %d" % (round((261.4 + hook[0]) / 2, 1), round((188.6 + hook[1]) / 2 + 20, 1), hook[0], hook[1])
    return ('<svg class="rig%s" viewBox="%s" data-hook="%s %s" aria-hidden="true"><g class="rig-g"><g class="haul">%s</g><path class="rope" d="%s"/><path class="rope rope-i" d="%s"/>'
            '<path class="leg" d="M148.9 230L96.4 259L120 312"/><g class="boot" transform="translate(120 315)">%s</g>'
            '<path class="leg" d="M164.4 226.4L184.9 282.8L235 312"/><g class="boot" transform="translate(235 315)">%s</g>'
            '<g class="win" transform="translate(158 234) rotate(-13)">%s</g>'
            '<path class="sweat" d="M0-9Q7 0 7 5A7 7 0 0 1-7 5Q-7 0 0-9Z"/><path class="sweat" d="M0-9Q7 0 7 5A7 7 0 0 1-7 5Q-7 0 0-9Z"/></g></svg>'
            % (cls, box, hook[0], hook[1], haul, rope, rope, BOOT, BOOT, SITE))


def van_rig(you, place):
    """The home page: the website pulling the visitor's own van, with the money on the roof."""
    cash = ('<g class="load"><defs><g id="cash"><rect class="cash" width="124" height="54" rx="6"/><path class="cash-w" d="M42 0H82V54H42Z"/><text class="cash-s" x="62" y="43.5" text-anchor="middle">$</text></g></defs>%s</g>'
            % "".join('<use href="#cash" transform="translate(%d %d)%s"/>' % (x, y, " rotate(%s 62 27)" % r if r else "") for x, y, r in CASH))
    return rig('<g transform="translate(306 78) scale(.68)">%s</g>' % (VAN_ART % (cash, you, esc(place))), (329, 282), "0 0 900 318")


# The line under "pull" ("jale"). It is tied to the leg of the p (the j), hangs loose like the rope, then snaps tight with it.
TAUT = '<em class="must">%s<svg viewBox="0 0 100 20" preserveAspectRatio="none" aria-hidden="true"><path d="M8 5Q53 25 98 5"/></svg></em>'


def van_hero(h1, text, place="Elgin, IL", crumb="", cta="page", cls="", pull=False):
    """The opening with the visitor's van: a yellow lot, a road, and their business name on the van. The field on the road letters the van and
    carries the name through the rest of the site (assets/site.js, [data-biz] and #tryBiz). On the home pages (pull=True) the website pulls
    the van in, with the money on its roof. On the town and contractor pages the van drives in and a phone beside it wears the name too."""
    T = {"l": "¿Cómo se llama su negocio?", "ph": "Escriba el nombre", "n": "Es solo una muestra. No se envía nada.", "go": "Ver la muestra completa", "href": "/muestra.html",
         "head": "Trabajo de calidad, bien hecho.", "photo": "Sus fotos van aquí", "call": "Llamar", "rev": "Sus reseñas de Google van aquí"} if LANG == "es" else \
        {"l": "What's your business called?", "ph": "Type it and watch", "n": "Just a preview. Nothing is sent.", "go": "See the full sample site", "href": "/sample.html",
         "head": "Quality work, done right.", "photo": "Your job photos go here", "call": "Call now", "rev": "Your Google reviews go here"}
    you = story_words()["you"]
    # The ad landing page keeps every click on the page, so it leaves out the link to the sample site.
    go = "" if cta == "lp" else '<a href="%s" id="tryGo" hidden>%s</a>' % (T["href"], T["go"])
    phone = "" if pull else (
        '<div class="hp" aria-hidden="true"><div class="hp-in"><p class="hp-bar"><b data-biz>%s</b><i></i></p><p class="hp-h">%s</p><p class="hp-call">%s</p><p class="hp-photo">%s</p><p class="hp-li"></p><p class="hp-li s"></p><p class="hp-rev">%s</p></div></div>'
        % (you, T["head"], T["call"], T["photo"], T["rev"]))
    return ('<section class="hero lot%s" id="top"><div class="wrap lot-top">%s<h1%s>%s</h1><div class="hero-copy"><p class="lede">%s</p>%s</div>'
            '<div class="lot-van">%s</div></div>'
            '<div class="road"><div class="wrap"><form class="plate" id="tryForm" action="%s" hidden><label for="tryBiz">%s</label>'
            '<input id="tryBiz" type="text" maxlength="40" autocomplete="organization" autocapitalize="words" spellcheck="false" enterkeyhint="done" placeholder="%s">'
            '<p class="plate-n"><span>%s</span>%s</p></form>%s</div></div></section>'
            % (" lot-pull" if pull else "", crumb, cls and ' class="%s"' % cls, h1, text, t_textcta(cta), van_rig(you, place) if pull else van(you, place),
               T["href"], T["l"], T["ph"], T["n"], go, phone))


def lines(a, b):
    """A headline in two lines on a computer, free to wrap on a phone."""
    return "<span>%s</span> <span>%s</span>" % (esc(a), esc(b))


def t_hero(kind="home"):
    """{{hero}} is the opening of the home pages, {{hero lp}} the one on the ad landing page for contractors. Town pages build theirs in build_towns()."""
    if kind == "lp":
        return van_hero(lines("Get a website that", "makes your phone ring."),
                        "People search for a contractor near them. If they can't find you, they call someone else. Fix that fast.",
                        crumb='<p class="crumbs">Websites for contractors</p>', cta="lp")
    # Three lines on a phone, two on a computer: .m breaks only on phones, .d only from there up.
    if LANG == "es":
        return van_hero('Haga que su <br class="m">sitio web <br class="d">%s <br class="m">parejo.' % TAUT % "jale",
                        "Hacemos sitios que sí jalan.<br>Precios fijos desde %s." % t_from("websites"), cls="say", pull=True)
    return van_hero('Make your <br class="m">website <br class="d">%s <br class="m">its weight.' % TAUT % "pull",
                    "We build websites that do.<br>Flat prices from %s." % t_from("websites"), cls="say", pull=True)


def el(tag, cls, inner, attrs=""):
    return '<%s class="%s"%s>%s</%s>' % (tag, cls, attrs, inner, tag)


def t_van(how=""):
    """The van on its own (the page-not-found page), or {{van pull}}, with the website pulling it (the thank-you page)."""
    return (van_rig if how == "pull" else van)(story_words()["you"], "Elgin, IL")


FROM = '<small class="from">%s</small> '  # the small word in front of a price that starts somewhere


def page_count(p):
    return int(re.search(r"\d+", p["pages"]).group())


def sheets(p, tag="div"):
    """One little page per page the package can have (3, 5, 8), so the sizes compare at a glance."""
    return el(tag, "sheets", "".join('<i style="--i:%d"></i>' % i for i in range(page_count(p))), ' aria-hidden="true"')


def pkg_face(p, rounds=False, pick=False):
    """What every package card says, in the same order on every page: the little pages, the name, the price, what starts it,
    one line about it, then the facts. pick=True is the version you tap on the sample pages (all inline, so it can sit in a label)."""
    L, es = STR[LANG], LANG == "es"
    w = p["es"] if es else p
    pages = re.sub(r"\s*\(.*?\)", "", w["pages"])  # the note about bigger sites is the line under the cards on the pricing page
    facts = [L["pages"] % pages, w["timeline"][0].upper() + w["timeline"][1:]] + ([L["rounds"] % p["rounds"]] if rounds else [])
    t = lambda tag: "span" if pick else tag
    return ((el("span", "tag", L["popular"]) if p.get("popular") else "") + sheets(p, t("div")) +
            el(t("h3"), "pkg-n", ('<i class="mark" aria-hidden="true"></i>' if pick else "") + esc(p["name"])) +
            el(t("div"), "price", (FROM % L["from"] if p.get("priceFrom") else "") + money(p["price"])) +
            el(t("p"), "pkg-start", esc(start_text(p))) + el(t("p"), "muted pitch", esc(w["pitch"])) +
            el(t("p"), "item-s", "".join("<i>%s</i>" % esc(f) for f in facts)))


def pkg_list(p):
    """The checklist of a package: what it adds to the one below it."""
    plus = '<p class="plus">%s</p>' % esc(STR[LANG]["est"]["plus"] % p["buildsOn"]) if p.get("buildsOn") else ""
    return plus + tick_list((p["es"] if LANG == "es" else p)["includes"])


def t_packcards():
    """The three packages as cards. On the English pages each one opens its full list on the pricing page."""
    out = []
    for p in D["packages"]:
        cls = "card pkg mini rv%s" % (" pop" if p.get("popular") else "")
        out.append(el("article", cls, pkg_face(p)) if LANG == "es" else
                   '<a class="%s" href="/pricing.html#p-%s">%s<span class="pkg-more">See what\'s included</span></a>' % (cls, p["key"], pkg_face(p)))
    return '<div class="pkgs" style="--rows:%d">%s</div>' % (6 if LANG == "es" else 7, "".join(out))


def rate(name, text, price, when="", key=""):
    """One line of the price sheet: what it is, a short line about it, the price. Care plans, ads, extras and deposits all read the same way.
    text and price arrive as HTML."""
    return ('<div class="rate"%s><div class="rate-n"><h3>%s</h3>%s</div><p class="rate-d muted">%s</p><p class="price">%s</p></div>'
            % (' id="%s"' % key if key else "", esc(name), '<p class="rate-w">%s</p>' % esc(when) if when else "", text, price))


def monthly(price):
    L = STR[LANG]
    return FROM % L["from"] + "%s<small>%s</small>" % (money(price), L["mo"])


def t_packs():
    """Home pages: the three website packages, then what is monthly, on one sheet."""
    ads = min(D["adPlans"]["plans"], key=lambda x: x["monthly"])
    T = [("Plan de mantenimiento", "Con cada sitio web", "Lo mantenemos en línea, arreglamos lo que falle y hacemos sus cambios. Cancele cuando quiera."),
         ("Anuncios", "Opcional", 'Facebook, Instagram y Google, para gente cerca de usted. <a href="#anuncios">Ver anuncios</a>')] if LANG == "es" else \
        [("Care plan", "With every website", 'We keep it online, fix anything broken and make your changes. Cancel anytime. <a href="/pricing.html#care">See care plans</a>'),
         ("Ads", "Optional", 'Facebook, Instagram and Google ads, shown to people nearby. <a href="/pricing.html#ads">See ads</a>')]
    rows = "".join(rate(n, d, monthly(pr), w) for (n, w, d), pr in zip(T, (care_low()["monthly"], ads["monthly"])))
    return t_packcards() + '<div class="rates">%s</div>' % rows


def t_thread(kind="home"):
    """The close of the home pages: how it goes, told as the text thread it is, ending with the visitor's own first text already typed.
    {{thread lp}} is the middle of the ad landing page: the same thread with no buttons, because the form comes right after it."""
    es, lp = LANG == "es", kind == "lp"
    T = {"h": "Mándenos un texto. De lo pesado nos encargamos.", "p": "Somos Calles Group, de Elgin. Usted trata con Andrew desde el primer mensaje hasta el día del lanzamiento, y todo se puede hacer en español.",
         "s": [("Cuéntenos de su negocio.", "Le mandamos un plan y un precio fijo por escrito."), ("Diseñamos y construimos su sitio.", "Usted lo ve primero. Nada se publica hasta que usted lo apruebe."),
               ("Su sitio se publica.", "Su dominio queda a su nombre. Nosotros lo mantenemos mientras tenga su plan.")], "x": ""} if es else \
        {"h": "You work with Andrew, not a call center." if lp else "Text us. We'll do the heavy lifting.",
         "p": "We're Calles Group, based in Elgin. Andrew picks up the phone, builds your site and is here after it launches." if lp else
              "We're Calles Group, based in Elgin. You work with Andrew from the first text to launch day. No call center, no handoffs.",
         "s": [("Tell us about your business.", "We send you a plan and a flat price in writing."), ("We design and build your site.", "You see it first. Nothing goes live until you approve it."),
               ("Your site goes live.", "Your domain is in your name. Leave anytime with your files.")],
         "x": '<p class="talk-es">Hablamos español.%s</p>' % ("" if lp else ' <a href="/es.html" lang="es" hreflang="es">Ver en español</a>')}
    steps = "".join('<li style="--i:%d"><b>%s</b> %s</li>' % (i, esc(a), esc(b)) for i, (a, b) in enumerate(T["s"]))
    return ('<section class="sec talk" id="talk" aria-labelledby="talk-h"><div class="wrap"><div class="talk-me"><h2 id="talk-h">%s</h2><p class="muted">%s</p>%s</div>'
            '<div class="talk-main"><ol class="thread rv">%s</ol>%s</div>%s</div></section>'
            % (esc(T["h"]), esc(T["p"]), T["x"], steps, "" if lp else draft(), "" if lp else '<div class="talk-do">%s</div>' % t_textcta()))


def t_watch():
    """The intro video as a small button. It opens in a box over the page (assets/site.js); without scripts it is a plain link to the file."""
    return ('<a class="watch" id="watch" href="/assets/video/home-wide.mp4" data-tall="/assets/video/home-tall.mp4"><span class="watch-p"><img src="/assets/video/thumb.jpg" width="152" height="86" alt="" loading="lazy"></span>'
            '<span class="watch-t"><b>Watch the video</b> 41 seconds, with sound</span></a>')


def story_words():
    return {"h": "Así jala parejo.", "q": "pintor cerca de mí", "you": "Su negocio", "call": "Llamar", "now": "Llamar ahora", "calling": "Llamando",
         "s": [("La gente lo encuentra", "Hecho para aparecer cuando alguien de su zona busca su oficio."),
               ("Confían en usted", "Su trabajo, sus servicios y sus reseñas en un solo lugar, limpio y claro."),
               ("Le llaman", "Un toque para llamarle o escribirle, desde el celular.")]} if LANG == "es" else \
        {"h": "How it pulls its weight.", "q": "painter near me", "you": "Your business", "call": "Call", "now": "Call now", "calling": "Calling",
         "s": [("People find you", "Built to show up when someone nearby searches for your trade."),
               ("They trust you", "Your work, your services and your reviews in one clean place."),
               ("They call you", "One tap to call or text, right from their phone.")]}


def story_phone(T):
    """The small phone that plays search, site, call (assets/site.js sets data-step on the .story around it)."""
    row = '<div class="sc-row"><span></span><i>%s</i></div>' % T["call"]
    return ('<div class="story-phone" aria-hidden="true">'
            '<div class="sc sc-1"><div class="sc-search"><svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg><span class="sc-type">%s</span></div>'
            '<div class="sc-row you"><b data-biz>%s</b><i>%s</i></div>%s</div>'
            '<div class="sc sc-2"><div class="sc-bar"><b data-biz>%s</b><span></span></div><div class="sc-h"></div><div class="sc-h s"></div>'
            '<div class="sc-tiles"><i></i><i></i><i></i></div><div class="sc-li"></div><div class="sc-li s"></div><div class="sc-cta">%s</div></div>'
            '<div class="sc sc-3"><div class="sc-ring"><svg viewBox="0 0 24 24"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1 11.4 11.4 0 0 0 .57 3.6 1 1 0 0 1-.25 1z"/></svg></div>'
            '<p class="sc-calling">%s</p><p class="sc-who" data-biz>%s</p></div>'
            '</div>' % (T["q"], T["you"], T["call"], row * 4, T["you"], T["now"], T["calling"], T["you"]))


def story_steps(T):
    return '<ol class="story-steps">%s</ol>' % "".join(
        '<li data-s="%d"><h3>%s</h3><p class="muted">%s</p></li>' % (i + 1, esc(a), esc(c)) for i, (a, c) in enumerate(T["s"]))


def t_story(kind="home"):
    """The three-step story. A small phone plays search, site, call once (assets/site.js); the three lines beside it say the same in words."""
    T = story_words()
    if kind == "lp":
        T.update(h="A good website does three things.", q="roofer near me")
    return ('<section class="sec" id="why" aria-labelledby="why-h"><div class="wrap story" id="story" data-step="2"><h2 id="why-h">%s</h2>%s'
            '<div class="story-side">%s%s</div></div></section>'
            % (esc(T["h"]), story_phone(T), story_steps(T), t_watch() if kind == "home" and LANG == "en" else ""))


def t_searchphone():
    """Get found: the same phone, standing on its first scene: someone searches, and your business is there."""
    return '<div class="story solo" id="story" data-step="1">%s</div>' % story_phone(dict(story_words(), q="roofer near me"))


def t_quoteform():
    """The scripts that mount Wix's quote form in <div id="quote">. Shared by contact.html and the ad landing page."""
    return part("quote-form").replace("{{needs}}", t_needs())


def t_payback():
    """Home pages: "What's one job worth to you?" One tap answers with how many jobs pay for the lowest-priced website, and the little
    website pulls that price down the road as a weight: one pull per job. assets/site.js adds the amounts, does the dividing and walks it;
    the price and every word arrive here, from offers.json. The scene is the home page's rig turned around, so it walks the way you read."""
    T = {"q": "¿Cuánto le deja un trabajo?", "wait": "Toque uno y vea cuántos trabajos hacen falta para pagarlo.", "tpl": "Un sitio de %p se paga solo con %n.",
         "one": "trabajo", "many": "trabajos", "paid": "Pagado", "fine": "Son solo cuentas, no una promesa."} if LANG == "es" else \
        {"q": "What’s one job worth to you?", "wait": "Tap one and watch how many jobs it takes.", "tpl": "A %p website pulls its weight in %n.",
         "one": "job", "many": "jobs", "paid": "Paid for", "fine": "Just the math, not a promise."}
    iron = ('<g transform="translate(305 0)"><path class="iron-r" d="M64 190V174Q64 146 94 146T124 174V190"/><path class="iron" d="M34 184H154Q168 184 170 197L187 317Q189 332 174 332H14Q-1 332 1 317L18 197Q20 184 34 184Z"/>'
            '<text class="iron-t" transform="translate(94 280) scale(-1 1)" text-anchor="middle">%s</text></g>' % t_from("websites"))
    scene = rig(iron, (314, 292), "0 18 1106 382", " rig-r")
    scene = scene.replace('<g class="rig-g">', '<path class="ground" d="M4 332H1102"/><g class="marks"></g><g class="flag"><path class="flag-p" d="M568 332V54"/><path class="flag-c" d="M568 56H788L766 93 788 130H568Z"/>'
                          '<text x="668" y="112" text-anchor="middle">%s</text></g><g class="rig-g" transform="translate(1086 0) scale(-1 1)">' % T["paid"])
    return ('<div class="payback" id="payback" data-price="%s" data-tpl="%s" data-one="%s" data-many="%s" hidden><p class="payback-q" id="pbQ">%s</p>'
            '<div class="chips-row" id="pbJobs" role="group" aria-labelledby="pbQ"></div><div class="track">%s</div><p class="payback-a" id="pbA" aria-live="polite">%s</p><p class="fine">%s</p></div>'
            % (t_from("websites"), esc(T["tpl"], quote=True), T["one"], T["many"], T["q"], scene, T["wait"], T["fine"]))


# The sample site's color sets. The colors themselves are in assets/styles.css (.ps and .sw share them);
# these are only the names, in the same order. tools.js accepts p=0..5 on a pitch link.
PALETTES = [("Daylight", "Luz de día"), ("Ember", "Brasa"), ("Evergreen", "Siempre verde"), ("Barn red", "Rojo granero"), ("Harbor", "Puerto"), ("Glacier", "Glaciar")]


def t_swatches():
    es = LANG == "es"
    names = [n[1] if es else n[0] for n in PALETTES]
    btns = "".join('<button type="button" class="sw" data-pal="%d" aria-pressed="%s" aria-label="%s" data-name="%s"></button>'
                   % (i, "true" if i == 0 else "false", esc(n), esc(n)) for i, n in enumerate(names))
    return ('<div class="swatches" role="group" aria-label="%s"><span class="sw-l">%s <b id="swName">%s</b></span><div class="sw-row">%s</div></div>'
            % ("Colores de muestra" if es else "Sample colors", "Colores:" if es else "Colors:", esc(names[0]), btns))


def t_faqes(*ids):
    return accordion([(f["id"], f["es"]["q"], "<p>%s</p>" % esc(f["es"]["a"])) for f in faq_items(ids=ids)])


def t_packages():
    """Pricing page: the same three cards with one more fact, the full checklist and a button."""
    return '<div class="pkgs full" style="--rows:8">%s</div>' % "".join(
        '<article class="card pkg rv%s" id="p-%s">%s<div class="pkg-list">%s</div>%s</article>'
        % (" pop" if p.get("popular") else "", p["key"], pkg_face(p, rounds=True), pkg_list(p), pick_btns(p["key"], p["name"])) for p in D["packages"])


def t_offer(button=""):
    """The founding client offer, as a coupon. {{offer button}} adds the contact button (pricing page).
    It is gone from every page once founding.spotsLeft is 0."""
    f, L = D["founding"], STR[LANG]
    if f["spotsLeft"] < 1:
        return ""
    w = f["es"] if LANG == "es" else f
    launch = find(D["packages"], "launch")
    return ('<div class="offer"><div class="offer-p"><p>%s</p><p class="price">%s</p><p>%s</p></div>'
            '<div class="offer-t"><h3>%s</h3><p>%s</p><p class="muted">%s</p></div>%s</div>'
            % (esc(launch["name"]), money(f["price"]), esc(L["normally"] % money(launch["price"])), esc(w["title"]), esc(w["terms"]), esc(spots_text()),
               pick_btns(f["key"], "the founding client offer", "ghost") if button else ""))


def t_extras():
    """Logo, Brand Kit and photo shoot as three lines of the price sheet. No buttons: they are added when we talk."""
    logo, kit, ph, es = est_parts()
    L, E = STR[LANG], STR[LANG]["est"]
    return '<div class="rates">%s</div>' % "".join((
        rate(logo["name"], esc(L["logo"]), money(logo["price"]), key=logo["key"]),
        rate(kit["name"], esc(E["kit"] % sentence(kit["features"])) + " " + esc(E["alone"] % money(kit["price"])), money(kit["withWebsite"]),
             E["withSite"], kit["key"]),
        rate(ph["name"], esc(L["photos"]) + " " + esc(D["photosNote"]), money(ph["price"]), key=ph["key"])))


def care_card(c, main=False, button=True):
    lis = "".join('<li%s>%s</li>' % (' class="spot"' if f.get("spotlight") else "",
                                      ("<b>%s</b>" if f.get("bold") else "%s") % esc(f["t"])) for f in c["features"])
    # Only the plan that comes with every site shows its price by the day.
    day = '<p class="pkg-start">%s</p>' % esc(STR[LANG]["perDay"] % per_day(c["monthly"])) if main else ""
    return ('<article class="card plan%s" id="%s"><div class="plan-a"><h3>%s</h3><p class="price">%s<small>/mo</small></p>%s</div><ul class="ticks">%s</ul>%s</article>'
            % (" plan-main" if main else "", c["key"], esc(c["name"]), money(c["monthly"]), day, lis,
               pick_btns(c["key"], "the %s care plan" % c["name"], "primary" if main else "ghost") if button else ""))


def t_msgs():
    """Care plans: a phone showing how a change gets made. It is an example of the kind of text a client sends, so it names no one and promises no time."""
    return ('<div class="msgs" aria-hidden="true"><p class="msgs-top">Andrew</p>'
            '<p class="me" style="--i:0">New hours starting Monday: 7 to 5.</p><p style="--i:1">Got it. They\'re on your site.</p>'
            '<p class="me pics" style="--i:2"><i></i><i></i><i></i></p><p class="me" style="--i:3">Can you add these photos too?</p><p style="--i:4">Added. Take a look.</p></div>')


def t_care(where="page"):
    """The care plan. One plan up front (the lowest-priced one, which comes with every website); the bigger plans wait behind
    "Need more done each month?". {{care}} is the care plans page; {{care pricing}} is the shorter one on the pricing page, with no buttons."""
    plans = sorted(D["carePlans"], key=lambda c: c["monthly"])
    page = where == "page"
    more = "".join(care_card(c, button=page) for c in plans[1:])
    return ('<div class="care1">%s<details class="more-plans"><summary>%s</summary><div class="more-grid">%s</div></details></div>'
            % (care_card(plans[0], main=True, button=page), esc(D["careMore"]), more))


def t_ads():
    """Ads: two cards like the website packages, then how the ad budget works in the third column, where a third package would be.
    Words and prices are in adPlans in offers.json (English, and Spanish under es)."""
    A, es = D["adPlans"], LANG == "es"
    W, L = A["es"] if es else A, STR[LANG]
    cards = "".join(
        '<article class="card pkg" id="%s"><h3 class="pkg-n">%s</h3><p class="price">%s<small>%s</small></p><p class="muted pitch">%s</p><div class="pkg-list">%s</div>%s</article>'
        % (p["key"], esc(p["name"]), money(p["monthly"]), L["mo"], esc((p["es"] if es else p)["pitch"]), tick_list((p["es"] if es else p)["features"]),
           pick_btns("ads", p["name"], body="adsBody")) for p in A["plans"])
    first, rest = W["budget"].split(". ", 1)
    return ('<div class="pkgs full ads" style="--rows:5">%s<div class="ad-note"><h3>%s.</h3><p>%s</p><p class="muted">%s</p></div></div>'
            % (cards, esc(first), esc(rest), esc(W["fine"])))


def t_adsfaq():
    """Spanish page: the ads FAQs."""
    return t_faqes(*[f["id"] for f in D["faqs"] if f["group"] == "Ads"])


def t_faqgroup(*words):
    return accordion([(f["id"], f["q"], "<p>%s</p>" % esc(f["a"])) for f in faq_items(group=" ".join(words))])


def t_needs():
    """The ?need= keys the contact page understands, built from offers.json.
    checks = which "What do you need?" boxes to tick on the quote form; note = line written into the message box."""
    n = {"unsure": {"checks": ["Not sure yet"], "label": "", "note": ""},
         "care": {"checks": ["Care plan"], "label": "a care plan", "note": ""},
         "founding": {"checks": ["Website"], "label": "the founding client offer (Launch for $1,200)",
                      "note": "I'm interested in the founding client offer (Launch for $1,200)."}}
    for p in D["packages"]:
        lab = "the %s website (%s)" % (p["name"], pmoney(p))
        n[p["key"]] = {"checks": ["Website"], "label": lab, "note": "I'm interested in %s." % lab}
    for b in D["branding"]:
        lab = "the %s (%s)" % (b["name"], money(b["price"]))
        n[b["key"]] = {"checks": ["Logo or branding"], "label": lab, "note": "I'm interested in %s." % lab}
    ph = D["photos"]
    lab = "the %s (%s)" % (ph["name"].lower(), money(ph["price"]))
    n[ph["key"]] = {"checks": [], "label": lab, "note": "I'm interested in %s." % lab}
    for c in D["carePlans"]:
        lab = "the %s care plan (%s/mo)" % (c["name"], money(c["monthly"]))
        n[c["key"]] = {"checks": ["Care plan"], "label": lab, "note": "I'm interested in %s." % lab}
    # "Ads" ticks once that option exists in the Wix form; until then the note in the message box carries it.
    ads = " or ".join("%s (%s/mo)" % (p["name"], money(p["monthly"])) for p in D["adPlans"]["plans"])
    n["ads"] = {"checks": ["Ads"], "label": "ads", "note": "I'm interested in ads: %s." % ads}
    for p in D["adPlans"]["plans"]:
        lab = "%s (%s/mo)" % (p["name"], money(p["monthly"]))
        n[p["key"]] = {"checks": ["Ads"], "label": lab, "note": "I'm interested in %s." % lab}
    return json.dumps(n, ensure_ascii=False)


def contact_ways():
    """Contact page: the number and the email as plain links, for anyone who would rather not text or fill in a form."""
    return ('<ul class="ways"><li><span>Call</span><a href="%s">%s</a></li><li><span>Email</span><a href="mailto:%s">%s</a></li></ul>'
            % (B["phoneHref"], B["phoneDisplay"], B["email"], B["email"]))


def t_payment():
    pay = D["policies"]["payment"]
    if FLAGS["paymentsLive"]:
        # Paste the pay button or payment link inside this mount.
        return '<div class="card mount" id="wix-payment-mount"></div>'
    how = " or ".join(m.lower() if i else m for i, m in enumerate(pay["methods"]))
    return ('<h2 class="h3">How to pay today</h2><p><b>%s.</b> Call or text <a href="%s">%s</a> and we\'ll give you the details.</p><p class="small muted">%s %s</p>'
            % (esc(how), B["phoneHref"], B["phoneDisplay"], esc(pay["soon"]), esc(pay["invoiceDue"])))


def t_deposits():
    """Pay your deposit page: the 50% that starts each package, worked out from offers.json."""
    f, L = D["founding"], STR[LANG]
    rows = [rate(find(D["packages"], "launch")["name"], esc("Half of %s." % money(f["price"])), money(f["price"] // 2), "Founding client rate")] if f.get("spotsLeft") else []
    for p in D["packages"]:
        q = p.get("priceFrom")
        rows.append(rate(p["name"], "Half of your quoted price." if q else "Half of %s." % money(p["price"]),
                         (FROM % L["from"] if q else "") + money(p["price"] // 2)))
    return '<div class="rates">%s</div>' % "".join(rows)


def t_policy(*path):
    v = D["policies"]
    for k in path:
        v = v[k]
    return esc(v)


def faq_groups():
    """[(anchor, name)] in the order they appear in offers.json."""
    return [(re.sub(r"[^a-z]+", "-", n.lower()), n) for n in dict.fromkeys(f["group"] for f in D["faqs"])]


def t_jump(kind):
    """The strip of road under an opening: links to the parts of a long page. {{jump pricing}}, {{jump faq}}."""
    links = [("packages", "Websites"), ("care", "Care plan"), ("ads", "Ads"), ("branding", "Extras")] if kind == "pricing" else faq_groups()
    return '<nav class="jump" aria-label="On this page"><div class="wrap">%s</div></nav>' % "".join('<a href="#%s">%s</a>' % (h, esc(n)) for h, n in links)


def t_faqall():
    return "".join('<section class="split faq-group" id="%s" aria-labelledby="h-%s"><h2 id="h-%s">%s</h2>%s</section>'
                   % (gid, gid, gid, esc(g), t_faqgroup(*g.split())) for gid, g in faq_groups())


# ---------- Google Ads ----------
# Off until data/offers.json has "ads": {"googleTag": "..."}. With no tag, no page loads anything from Google.
# googleTag is the ID from the tag Google Ads hands out: "GTM-..." (the newer kind, set up on Google's side,
# so it gets no config line) or "AW-..." / "G-..." (the older kind, which does).
# bookEvent is what to send for a booked call (a text to Andrew, or the quote form sent). callEvent is optional:
# a tap on the phone number; without it, phone taps count as a booked call. Each is copied from the event snippet
# in Google Ads: either an event name ("conversion_event_...") or an older "AW-123/AbCd" send_to value.
# assets/site.js sends the events; they reach it through window.CG_ADS.

def ads_tag():
    A = D.get("ads", {})
    tag = A.get("googleTag", "")
    if not tag:
        return ""
    send = {k: A[k + "Event"] for k in ("book", "call") if A.get(k + "Event")}
    # The value and currency Google Ads puts in its event snippet (its default worth of one conversion).
    if A.get("value") is not None and A.get("currency"):
        send["value"], send["currency"] = A["value"], A["currency"]
    gtm = tag.startswith("GTM-")
    return ('<script async src="https://www.googletagmanager.com/%s?id=%s"></script>\n'
            '<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}'
            'gtag("js",new Date());%swindow.CG_ADS=%s</script>\n'
            % ("gtm.js" if gtm else "gtag/js", tag, "" if gtm else 'gtag("config","%s");' % tag, json.dumps(send, separators=(",", ":"))))


def t_cookies():
    """Privacy policy: the cookies paragraph. It changes the day the Google tag is switched on."""
    if D.get("ads", {}).get("googleTag"):
        return ("We use a Google Ads tag to count how many people text, call or send a quote request after clicking one of our ads. "
                "Google may set cookies to do that. We don't use them to build a profile of you, and we don't sell your information. "
                "Our hosting provider and Wix (for the quote form) may also use strictly necessary cookies to keep the site secure and the form working. "
                "You can block or delete cookies in your browser settings.")
    return ("Our site doesn't set tracking or advertising cookies. Our hosting provider and Wix (for the quote form) may use strictly necessary cookies "
            "to keep the site secure and the form working. You can block or delete cookies in your browser settings.")


TOKENS = {
    # shared
    "crumbs": t_crumbs,      # "Home / Pricing", the way back at the top of an inside page
    "textcta": t_textcta,    # the main call to action: Text Andrew, Contact form, the number and the reply promise
    "jump": t_jump,          # {{jump pricing}}: the strip of road with links to the parts of a long page
    "phone": lambda: '<a href="%s">%s</a>' % (B["phoneHref"], B["phoneDisplay"]),
    "reply": lambda: B["replyTime"],
    "email": lambda: '<a href="mailto:%s">%s</a>' % (B["email"], B["email"]),
    "sms": lambda kind="": esc(page_sms(kind == "website")),  # sms: link with this page's typed hello; {{sms website}} is always the usual one
    # openings, story and close
    "hero": t_hero,          # {{hero}}, {{hero lp}}: the van, the field and the phone
    "van": t_van,            # the van on its own
    "story": t_story,        # {{story}}, {{story lp}}: search, site, call, in a small phone
    "searchphone": t_searchphone,  # get found: the same phone on its search scene
    "msgs": t_msgs,          # care plans: a phone showing how a change gets made
    "thread": t_thread,      # {{thread}}, {{thread lp}}: how it goes, as a text thread
    # prices, all from offers.json
    "price": t_price,        # {{price growth}} -> $2,000
    "from": t_from,          # {{from websites}} -> $1,500
    "packs": t_packs,        # home: the three packages, then the monthly rows
    "packages": t_packages,  # pricing: the three packages in full
    "offer": t_offer,        # {{offer}}, {{offer button}}: the founding client offer
    "payback": t_payback,    # home: how many jobs pay for a website
    "care": t_care,          # {{care}}, {{care pricing}}: one plan up front, the bigger ones behind a tap
    "carehead": lambda k: esc(D["careHead"][k]),  # {{carehead title}}
    "ads": t_ads,            # the two ads cards and how the budget works
    "adsub": lambda: esc((D["adPlans"]["es"] if LANG == "es" else D["adPlans"])["sub"]),
    "extras": t_extras,      # logo, Brand Kit and photo shoot
    "custom": lambda: esc(D["customBand"]),
    "lineitems": t_lineitems,  # sample pages: the estimate
    "deposits": t_deposits,  # pay your deposit: the amount per package
    "payment": t_payment,    # pay your deposit: how to pay, or the pay button once flags.paymentsLive is true
    "policy": t_policy,      # {{policy payment deposit}}
    # questions
    "faq": t_faq,            # {{faq own-site time-how}}
    "faqes": t_faqes,        # the same in Spanish
    "faqall": t_faqall,      # every FAQ, grouped
    "adsfaq": t_adsfaq,      # Spanish page: the ads FAQs
    # sample site, contact form, privacy
    "swatches": t_swatches,  # the sample site's color buttons
    "quotecard": lambda: fill(part("quote-card"), COMMON),  # the card the Wix quote form sits in
    "quoteform": t_quoteform,  # the Wix quote form scripts
    "ways": contact_ways,    # the number and the email as plain links
    "cookies": t_cookies,    # privacy policy: the cookies paragraph
}


def expand(body):
    def rep(m):
        parts = m.group(1).split()
        fn = TOKENS.get(parts[0])
        if not fn:
            raise SystemExit("Unknown token {{%s}}" % m.group(1))
        return fn(*parts[1:])
    body = re.sub(r"\{\{([a-z][\w -]*?)\}\}", rep, body)
    # {{cta Title | Text}} runs last: its arguments contain spaces, HTML and other tokens.
    return re.sub(r"\{\{cta (.+?) \| (.+?)\}\}", lambda m: t_cta(m.group(1), m.group(2)), body, flags=re.S)


# ---------- structured data ----------

def schema_business():
    return {
        "@context": "https://schema.org", "@type": "ProfessionalService", "@id": BASE + "/#business",
        "name": B["name"], "url": BASE + "/", "telephone": "+1-312-600-0590", "email": B["email"],
        "image": BASE + "/og-image.png",
        "founder": {"@type": "Person", "name": B["owner"]},
        "address": {"@type": "PostalAddress", "addressLocality": B["city"], "addressRegion": B["state"], "addressCountry": "US"},
        "areaServed": [{"@type": "City", "name": t["name"] + ", IL"} for t in D["serviceArea"]["towns"]],
        "description": "Website design and branding for local businesses in Elgin, the Fox Valley, the northwest suburbs and Chicago.",
        "knowsLanguage": ["en", "es"],
    }


def schema_faq(fs):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in fs]}


def schema_crumbs(trail):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u} for i, (n, u) in enumerate(trail)]}


def jsonld(objs):
    return "".join('<script type="application/ld+json">%s</script>\n' % json.dumps(o, ensure_ascii=False, separators=(",", ":")) for o in objs)


# ---------- page assembly ----------

def render(slug, meta, body, schemas=()):
    lang = meta.get("lang", "en")
    L = STR[lang]
    url = BASE + ("/" if slug == "index" else "/%s.html" % slug)
    nav = NAV_ES if lang == "es" else NAV
    links = lambda items: "".join('<a href="%s"%s>%s</a>' % (h, ' lang="%s"' % l if l else "", n) for h, n, l in items)
    navlinks = "".join('<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if meta.get("nav") == k else "", n) for k, h, n in nav)
    foot = links([(h, n, "") for k, h, n in nav] + ([("/muestra.html", "Vea una muestra", ""), ("/", "English", "en")] if lang == "es" else
                                                      [("/sample.html", "See a sample site", ""), ("/es.html", "Español", "es")]))
    sms = esc(page_sms())
    footc = links([(sms, L["book"], ""), (L["formHref"], L["formBtn"], "")] + ([] if lang == "es" else [("/pay-deposit.html", "Pay your deposit", "")]))
    towns = "".join('<a href="/%s">Web design %s</a>' % (t["page"], esc(t["name"])) for t in D["serviceArea"]["towns"] if t.get("page"))
    # The English home page and the Spanish page point at each other for search engines.
    alt = ('<link rel="alternate" hreflang="en" href="%s/">\n<link rel="alternate" hreflang="es" href="%s/es.html">\n'
           '<link rel="alternate" hreflang="x-default" href="%s/">\n' % (BASE, BASE, BASE)) if slug in ("index", "es") else \
          ('<link rel="alternate" hreflang="en" href="%s/sample.html">\n<link rel="alternate" hreflang="es" href="%s/muestra.html">\n' % (BASE, BASE)) if slug in ("sample", "muestra") else ""
    head = fill(part("head"), dict(COMMON, lang=lang, skip=L["skip"], ogalt=esc(L["ogalt"]), alternates=alt,
        title=esc(meta["title"]), description=esc(meta["description"]), url=url,
        robots="index, follow" if meta.get("index", True) else "noindex, follow",
        verify='<meta name="google-site-verification" content="ADdwPb9axnmWCbzpY3gyaaUnq09scu5mJBVPGQg933g">\n' if slug == "index" else "",
        adstag=ads_tag(), jsonld=jsonld(schemas), seen="cgPull" if slug in ("index", "es") else "cgSent" if slug == "thank-you" else "cgVan"))
    # Ad landing pages ("bare": true) get a header and footer with no menu, so every click stays on the page.
    bare = "-bare" if meta.get("bare") else ""
    shared = {**COMMON, **L, "mark": part("mark").strip(), "textHref": sms}
    out = head + typo(fill(part("header" + bare), {**shared, "navlinks": navlinks}) + body.strip() + "\n" +
        fill(part("footer" + bare), {**shared, "footlinks": foot, "footcontact": footc, "townlinks": towns, "year": datetime.date.today().year, "scripts": meta.get("scripts", "")}))
    open(os.path.join(ROOT, slug + ".html"), "w", encoding="utf-8").write(bust(out))
    return url if meta.get("index", True) else None


def typo(page):
    """Typography for the finished page: curly quotes and apostrophes, phone numbers, hours and hyphenated words that never break across two lines,
    and one-letter words ("I", "a", Spanish "y", "o") that never get left behind at the end of a line.
    Only the words between tags are touched, never a tag, a comment or a script. Text messages keep plain apostrophes, because they live in links.
    The no-break words sit in their own <span>, so in a flex row (a menu link, a question) wrap the whole text in a <span> or its spaces are lost."""
    out = []
    for bit in re.split(r"(<!--[\s\S]*?-->|<script\b[\s\S]*?</script>|<title>[^<]*</title>|<[^>]*>)", page):
        if not bit.startswith("<"):
            bit = bit.replace("&#x27;", "'").replace("&quot;", '"').replace("'", "\u2019")
            bit = re.sub(r'(^|[\s(])"', "\\1\u201c", bit).replace('"', "\u201d")
            bit = re.sub(r"(\d{3}-\d{3}-\d{4}|\d+ AM (?:to|a) \d+ PM)", r'<span class="nb">\1</span>', bit)
            bit = re.sub(r"(?<![\w\u2019])([IAaYyOoEeUu]) (?=[\w$\u00bf])", "\\1\u00a0", bit)
            bit = re.sub(r"(?<![\w/@.-])(\w+(?:-[A-Za-z]+)+)(?![\w/@-])", r'<span class="nb">\1</span>', bit)
        out.append(bit)
    return "".join(out)


def bust(page):
    """Add a short fingerprint to the stylesheet and script links (/assets/styles.css?v=1a2b3c4d), so a visitor's browser
    never mixes a new page with an old cached stylesheet. It changes only when the file does."""
    for f in ("styles.css", "site.js", "tools.js"):
        h = hashlib.md5(open(os.path.join(ROOT, "assets", f), "rb").read()).hexdigest()[:8]
        page = page.replace('"/assets/%s"' % f, '"/assets/%s?v=%s"' % (f, h))
    return page


def build_src():
    urls = []
    for fn in sorted(os.listdir(os.path.join(ROOT, "src"))):
        if not fn.endswith(".html"):
            continue
        slug = fn[:-5]
        raw = open(os.path.join(ROOT, "src", fn), encoding="utf-8").read()
        m = re.match(r"\s*<!--meta (.+?)-->", raw, re.S)
        meta = json.loads(m.group(1))
        global LANG, PAGE_FOR, HELLO, CRUMB
        LANG, PAGE_FOR, HELLO, CRUMB = meta.get("lang", "en"), meta.get("smsFor", ""), meta.get("hello", ""), meta.get("crumb", "")
        body = expand(raw[m.end():])
        schemas = []
        for s in meta.get("schema", []):
            if s == "business":
                schemas.append(schema_business())
            elif s.startswith("faq:"):
                fs = faq_items(group=s[4:]) if s[4:] != "all" else D["faqs"]
                schemas.append(schema_faq([(f["q"], f["a"]) for f in fs]))
        if CRUMB and meta.get("index", True):
            L = STR[LANG]
            schemas.append(schema_crumbs([(L["homeName"], L["home"]), (CRUMB, "/%s.html" % slug)]))
        u = render(slug, meta, body, schemas)
        LANG, PAGE_FOR, HELLO, CRUMB = "en", "", "", ""
        if u:
            urls.append(u)
        print("built", slug + ".html")
    return urls


def crumbs(trail):
    parts = ['<a href="%s">%s</a>' % (u, esc(n)) for n, u in trail[:-1]] + ["<span>%s</span>" % esc(trail[-1][0])]
    return '<nav class="crumbs" aria-label="Breadcrumb">' + " / ".join(parts) + "</nav>"


OLD_PAGES = ["launch-bundle", "growth-bundle", "premium-bundle"]


def build_redirects():
    """Bundles are retired. Their old URLs forward to the pricing page so old links don't break."""
    for slug in OLD_PAGES:
        open(os.path.join(ROOT, slug + ".html"), "w", encoding="utf-8").write(
            '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><title>Website Packages | Calles Group</title>'
            '<meta name="robots" content="noindex, follow"><link rel="canonical" href="%s/pricing.html">'
            '<meta http-equiv="refresh" content="0; url=/pricing.html"></head>'
            '<body><p><a href="/pricing.html">See website packages and prices</a></p></body></html>\n' % BASE)
        print("built", slug + ".html (redirect)")


def build_towns():
    from towns import TOWNS
    urls = []
    linked = [t for t in D["serviceArea"]["towns"] if t.get("page")]
    global PAGE_FOR
    for t in TOWNS:
        PAGE_FOR = t["name"]
        name, page = esc(t["name"]), "web-design-%s.html" % t["slug"]
        url = BASE + "/" + page
        trail = [("Home", "/"), ("Web design " + t["name"], "/" + page)]
        faq = accordion([("%s-%d" % (t["slug"], i), q, "<p>%s</p>" % esc(a)) for i, (q, a) in enumerate(t["faq"])])
        others = ['<a href="/%s">%s</a>' % (o["page"], esc(o["name"])) for o in linked if o["page"] != page]
        body = (
            van_hero(lines("Web design", t["h1"].replace("Web design ", "")), esc(t["lead"]), "%s, IL" % t["name"], crumbs(trail), cls="open-lines") +
            '<section class="sec" aria-labelledby="why-h"><div class="wrap duo"><div class="prose"><h2 id="why-h">%s</h2>%s</div><div><h3>Who we build for in %s</h3><ul class="plain">%s</ul></div></div></section>'
            % (esc(t["why_h"]), "".join("<p>%s</p>" % esc(w) for w in t["why"]), name, "".join("<li>%s</li>" % esc(w) for w in t["who"])) +
            '<section class="sec paper" id="price" aria-labelledby="price-h"><div class="wrap"><div class="sec-head"><h2 id="price-h">Website packages for %s businesses.</h2><p class="muted">Flat prices, the same in %s as everywhere else. Half to start, the rest before it goes live.</p></div>'
            '%s<p class="note-line">Every website comes with a care plan, from %s a month. <a href="/pricing.html#care">See care plans</a></p></div></section>'
            % (name, name, t_packcards(), t_from("care")) +
            '<section class="sec" aria-labelledby="faq-h"><div class="wrap split"><div class="split-h"><h2 id="faq-h">Questions from %s business owners.</h2><p><a href="/faq.html">More answers in the FAQ</a></p></div><div>%s'
            '<p class="note-line">We also build for businesses in %s. %s</p></div></div></section>'
            % (name, faq, ", ".join(others[:-1]) + " and " + others[-1], esc(D["serviceArea"]["note"])) +
            t_cta("Let's get your %s business more calls." % name, "Tell us about your business and we'll take it from there."))
        service = {"@context": "https://schema.org", "@type": "Service", "serviceType": "Web design", "name": t["h1"], "url": url,
                   "description": t["desc"], "provider": {"@id": BASE + "/#business", "@type": "ProfessionalService", "name": B["name"],
                   "telephone": "+1-312-600-0590", "url": BASE + "/"},
                   "areaServed": {"@type": "City", "name": t["name"] + ", IL"},
                   "offers": {"@type": "AggregateOffer", "priceCurrency": "USD", "lowPrice": str(min(p["price"] for p in D["packages"])),
                              "offerCount": str(len(D["packages"]))}}
        meta = {"title": t["title"], "description": t["desc"], "nav": ""}
        urls.append(render(page[:-5], meta, body, [service, schema_crumbs(trail), schema_faq(t["faq"])]))
        PAGE_FOR = ""
        print("built", page)
    return urls


def sitemap(urls):
    today = datetime.date.today().isoformat()
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
        "".join("  <url><loc>%s</loc><lastmod>%s</lastmod></url>\n" % (u, today) for u in urls) + "</urlset>\n"
    for f in ("sitemap.xml", "site-pages.xml"):
        open(os.path.join(ROOT, f), "w", encoding="utf-8").write(xml)


def llms_txt():
    """llms.txt: plain-text summary for AI tools (llmstxt.org). Built from offers.json so prices never drift."""
    pk = D["packages"]
    lines = ["# %s" % B["name"], "",
             "> Web design, branding, care plans and Facebook/Instagram/Google ads for local businesses. "
             "Run by %s, based in %s, %s. Serving the Fox Valley, the northwest suburbs and Chicago. "
             "English and Spanish." % (B["owner"], B["city"], B["state"]), "",
             "\"We\" means Calles Group, run by Andrew Calles.", "",
             "Flat prices, shown before any work starts. Every website comes with a monthly care plan "
             "(hosting included). No lead or results guarantees.", "",
             "## Contact", "",
             "- Text or call Andrew at %s. We reply %s." % (B["phoneDisplay"], B["replyTime"]),
             "- Email: %s" % B["email"],
             "- Contact form: %s/contact.html#form" % BASE, "",
             "## Websites", ""]
    for p in pk:
        lines.append("- %s: %s%s. %s Pages: %s. Timeline: %s." % (
            p["name"], "from " if p.get("priceFrom") else "", money(p["price"]), p["pitch"], p["pages"], p["timeline"]))
    f = D["founding"]
    lines += ["- %s: %s Offer ends %s or when spots run out." % (f["title"], f["text"], f["ends"]), "",
              "## Care plans (monthly, cancel anytime, hosting included)", ""]
    for c in D["carePlans"]:
        lines.append("- %s: %s/mo. %s." % (c["name"], money(c["monthly"]), "; ".join(x["t"] for x in c["features"])))
    lines += ["", "## Ads", ""]
    for a in D["adPlans"]["plans"]:
        lines.append("- %s: %s/mo + %s one-time setup. %s" % (a["name"], money(a["monthly"]), money(a["setup"]), a["pitch"]))
    lines += ["- " + D["adPlans"]["budget"], "- " + D["adPlans"]["fine"], "", "## Branding and photos", ""]
    for b in D["branding"]:
        lines.append("- %s: %s%s." % (b["name"], money(b["price"]),
                     " (%s with a website)" % money(b["withWebsite"]) if b.get("withWebsite") else ""))
    ph = D["photos"]
    lines += ["- %s: %s. %s. %s" % (ph["name"], money(ph["price"]), "; ".join(ph["features"]), D["photosNote"]), "",
              "## Payment and ownership", "",
              "- " + D["policies"]["payment"]["deposit"], "- " + D["policies"]["payment"]["over2500"],
              "- Payment by %s." % " or ".join(D["policies"]["payment"]["methods"]).replace("Cash", "cash")]
    lines += ["- " + o for o in D["policies"]["ownership"]]
    towns = D["serviceArea"]["towns"]
    lines += ["", "## Service area", "",
              "%s. %s" % (", ".join(t["name"] for t in towns), D["serviceArea"]["note"]), ""]
    lines += ["- [Web design in %s, IL](%s/%s)" % (t["name"], BASE, t["page"]) for t in towns if t.get("page")]
    lines += ["", "## Key pages", "",
              "- [Home](%s/)" % BASE,
              "- [Prices](%s/pricing.html): websites, branding, care plans and ads" % BASE,
              "- [Care plans](%s/care-plans.html)" % BASE,
              "- [Get found on Google](%s/get-found.html): local SEO and Google Business Profile" % BASE,
              "- [FAQ](%s/faq.html)" % BASE,
              "- [Contact](%s/contact.html)" % BASE,
              "- [En español](%s/es.html)" % BASE, ""]
    open(os.path.join(ROOT, "llms.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    build_redirects()
    urls = build_src() + build_towns()
    sitemap(sorted(urls, key=lambda u: (u != BASE + "/", u)))
    print("sitemap.xml and site-pages.xml:", len(urls), "pages")
    llms_txt()
    print("built llms.txt")
