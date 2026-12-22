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
    "en": {"skip": "Skip to content", "navLabel": "Main", "close": "Close", "menu": "Menu", "home": "/",
           "book": "Text Andrew", "bookShort": "Text Andrew", "textNum": "Text %s", "textWord": "Text",
           "formBtn": "Contact form", "formHref": "/contact.html#form", "reply": "Or text %s. I reply in under an hour, 7 AM to 9 PM.",
           "smsBody": "Hi Andrew, I want a website for my %sbusiness.", "pickBody": "Hi Andrew, I want a website for my business. I'm interested in %s.",
           "ask": "Contact form", "adsBody": "Hi Andrew, I want ads for my business. I'm interested in %s.",
           "langHref": "/es.html", "langOther": "es", "langName": "Español", "callText": "Call or text",
           "pagesLabel": "Pages", "areaLabel": "Web design near you", "privacy": "Privacy policy",
           "textBtn": "Text Andrew", "ctaFine": "Rather talk? Call %s.",
           "popular": "Recommended", "spots": "%d of %d spots left. Ends at 3 clients or %s, whichever comes first.", "due": "Due today",
           "start": "%s to start", "startFrom": "from %s to start", "perDay": "About %s a day", "rounds": "%d rounds of changes",
           "from": "from", "mo": "/mo",
           "care": ("Care plan", "Comes with every website. Keeps your site online and up to date. Cancel anytime."),
           "logo": "3 designs to choose from, 2 rounds of changes and all the files.",
           "photos": "I come to you. Up to 1 hour and 25 edited photos.",
           "groups": ("Websites", "Add-ons", "Monthly care"), "pages": "%s pages",
           "est": {"hint": "Tap a website and any extras. Your total adds up as you go.", "pick": "Pick one", "optional": "Optional", "included": "With every site",
                   "incl": "What's included", "plus": "Everything in %s, plus:", "title": "Your estimate",
                   "total": "One-time total", "start": "To start (50% deposit)", "monthly": "Monthly care", "bar": "Your estimate",
                   "fine": "This is an estimate, not a quote. You get your exact price in writing before any work starts.",
                   "text": "Text Andrew this estimate", "kit": "Includes: %s.", "alone": "%s on its own.", "withSite": "with a website",
                   "carePlans": "How the care plan works", "compare": "Compare the packages side by side",
                   "site": "%s website", "inKit": "In the Brand Kit", "inPremium": "In Premium", "founding": "Founding client rate: %s for %s.",
                   "sms": "Hi Andrew%s. My estimate from your site: %s. One-time total %s%s. I want a website for my business.",
                   "smsMe": ", it's %s", "smsCare": ", plus the monthly care plan"}},
    "es": {"skip": "Ir al contenido", "navLabel": "Principal", "close": "Cerrar", "menu": "Menú", "home": "/es.html",
           "book": "Mándele un texto a Andrew", "bookShort": "Mensaje", "textNum": "Mándele un texto al %s", "textWord": "Mándele un texto al",
           "formBtn": "Formulario (en inglés)", "formHref": "/contact.html#form", "reply": "O escriba al %s. Le respondo en menos de una hora, de 7 AM a 9 PM, en español.",
           "smsBody": "Hola Andrew, quiero una página web para mi negocio%s.", "pickBody": "Hola Andrew, quiero una página web para mi negocio. Me interesa %s.",
           "ask": "Mándele un texto a Andrew", "adsBody": "Hola Andrew, quiero anuncios para mi negocio. Me interesa %s.",
           "langHref": "/", "langOther": "en", "langName": "English", "callText": "Llame o escriba al",
           "pagesLabel": "Páginas", "areaLabel": "Zonas de servicio (en inglés)", "tagline": "Con base en Elgin, IL. Servimos a todo Chicagoland.", "privacy": "Política de privacidad (en inglés)",
           "textBtn": "Mándele un texto a Andrew", "ctaFine": "¿Prefiere hablar? Llame al %s.",
           "popular": "Recomendado", "spots": "Quedan %d de %d lugares. Termina con 3 clientes o el %s, lo que pase primero.", "due": "A pagar hoy",
           "start": "%s para empezar", "startFrom": "desde %s para empezar", "perDay": "Como %s al día", "rounds": "%d rondas de cambios",
           "from": "desde", "mo": "/mes",
           "care": ("Plan de mantenimiento", "Incluido con todo sitio. Lo mantiene en línea y al día. Cancele cuando quiera."),
           "logo": "3 propuestas, 2 rondas de cambios y todos los archivos.",
           "photos": "Voy a su negocio. Hasta 1 hora y 25 fotos editadas.",
           "groups": ("Sitios web", "Extras", "Mantenimiento mensual"), "pages": "%s páginas",
           "est": {"hint": "Toque un sitio web y los extras que quiera. Su total se suma solo.", "pick": "Elija uno", "optional": "Opcional", "included": "Con todo sitio",
                   "incl": "Qué incluye", "plus": "Todo lo de %s, más:", "title": "Su estimado",
                   "total": "Total de un solo pago", "start": "Para empezar (depósito del 50%)", "monthly": "Mantenimiento mensual", "bar": "Su estimado",
                   "fine": "Es un estimado, no una cotización. Su precio exacto se lo doy por escrito antes de empezar.",
                   "text": "Mandarle este estimado a Andrew", "kit": "Incluye: %s.", "alone": "%s por separado.", "withSite": "con un sitio web",
                   "carePlans": "Cómo funciona el plan (en inglés)", "compare": "",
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
    """The deposit that starts a package, as shown: "$750 to start" (half the price, from the payment policy)."""
    L = STR[LANG]
    return (L["startFrom"] if p.get("priceFrom") else L["start"]) % money(p["price"] // 2)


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
# The main button on every page is "Text Andrew": it opens the visitor's messages app with a hello already typed.
# On a computer the phone number itself is the main thing, big, with the quote form as the second way in.
# Phones and computers are told apart by width (760px, same as .tf-m / .tf-d in assets/styles.css).
PAGE_FOR = ""  # what the page is about, for the typed hello: "roofing", "Elgin". Set from a page's "smsFor" meta, and per town.


def sms_href(body):
    """sms: link with a typed message. "?&body=" works on both iPhone and Android."""
    return B["smsHref"] + "?&body=" + urlquote(body, safe="")


def page_sms():
    L = STR[LANG]
    if LANG == "es":
        return sms_href(L["smsBody"] % "")
    return sms_href(L["smsBody"] % ((PAGE_FOR + " ") if PAGE_FOR else ""))


def t_textcta(where="page"):
    """The main call to action, two choices only: "Text Andrew" and "Contact form". The line under them gives the number
    (for computers with no texting app) and the reply promise. {{textcta here}} leaves out the form button
    (the form sits right under it), {{textcta lp}} points it at the form on the same page."""
    L = STR[LANG]
    h = esc(page_sms())
    form = "" if where == "here" else '<a class="btn btn-ghost" href="%s">%s</a>' % ("#form" if where == "lp" else L["formHref"], esc(L["formBtn"]))
    return ('<div class="tf"><a class="btn btn-primary" href="%s">%s</a>%s</div><p class="small muted tf-reply">%s</p>'
            % (h, esc(L["book"]), form, esc((L["reply"] % B["phoneDisplay"]).split(". ")[0] + "." if where in ("here", "once") else L["reply"] % B["phoneDisplay"])))


def pick_btns(key, name, cls="primary", body="pickBody"):
    """Package, care plan and ads buttons. Phones: text Andrew with the pick already typed.
    Computers: "Contact form", with the pick ticked in the form (a text link does nothing on most computers)."""
    L = STR[LANG]
    h = esc(sms_href(L[body] % name))
    if LANG == "es":
        return '<a class="btn btn-%s" href="%s">%s</a>' % (cls, h, esc(L["book"]))
    return ('<a class="btn btn-%s tf-m" href="%s">%s</a><a class="btn btn-%s tf-d" href="/contact.html?need=%s#form">%s</a>'
            % (cls, h, esc(L["book"]), cls, key, esc(L["ask"])))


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
            '<div class="acc-item"><h3><button type="button" class="acc-btn" aria-expanded="false" aria-controls="a-%s" id="q-%s">%s%s</button></h3>'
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


def swipe_dots(n):
    """Dots under a swipe row. Rendered in the HTML so nothing shifts when JS starts."""
    return '<div class="dots" aria-hidden="true">' + "<i></i>" * n + '</div>'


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


def t_towns():
    chips = []
    for t in D["serviceArea"]["towns"]:
        if t.get("page"):
            chips.append('<a class="chip" href="/%s">%s</a>' % (t["page"], esc(t["name"])))
        else:
            chips.append('<span class="chip">%s</span>' % esc(t["name"]))
    return '<div class="chips">' + "".join(chips) + "</div>"


def t_cta(title, text):
    L = STR[LANG]
    fine = L["ctaFine"] % ('<a href="%s">%s</a>' % (B["phoneHref"], B["phoneDisplay"]))
    return fill(part("cta"), dict(COMMON, cta_title=title, cta_text=text, textcta=t_textcta("once" if B["replyTime"] in text else "page"), ctaFine=fine))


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
    """Home page prices as an estimate builder. Each website package is a box you tap to pick (nothing leaves the page),
    add-ons and monthly care tick on and off, and the box at the bottom adds it up. Prices and words come from offers.json.
    With scripts off it still reads as a price list, with the popular package's total shown."""
    L, E = STR[LANG], STR[LANG]["est"]
    logo, kit, ph, es = est_parts()
    web, addons, care = L["groups"]
    pop = next(p for p in D["packages"] if p.get("popular"))
    boxes = []
    for p in D["packages"]:
        pitch, pages, time, inc = (p["es"]["pitch"], p["es"]["pages"], p["es"]["timeline"], p["es"]["includes"]) if es \
            else (p["pitch"], p["pages"], p["timeline"].capitalize(), p["includes"])
        on = p is pop
        tag = '<span class="tag">%s</span>' % L["popular"] if p.get("popular") else ""
        plus = '<p class="plus">%s</p>' % esc(E["plus"] % p["buildsOn"]) if p.get("buildsOn") else ""
        boxes.append(
            '<div class="box pk rv%s%s" data-k="%s"><label class="item"><input class="pk-in" type="radio" name="est-site" value="%s"%s>'
            '<span class="item-n"><i class="mark" aria-hidden="true"></i>%s%s</span><span class="item-p">%s</span><span class="item-d">%s</span>'
            '<span class="item-s"><i>%s</i><i>%s</i></span></label>'
            '<details class="more"><summary>%s</summary>%s%s</details></div>'
            % (" pop" if p.get("popular") else "", " on" if on else "", p["key"], p["key"], " checked" if on else "",
               esc(p["name"]), tag, pmoney(p), esc(pitch), esc(L["pages"] % pages), esc(time), esc(E["incl"]), plus, tick_list(inc)))
    kit_feats = kit["es"]["features"] if es else kit["features"]
    rows = [("logo", logo["name"], money(logo["price"]), "", esc(L["logo"])),
            ("brand-kit", kit["name"], money(kit["withWebsite"]), "<small>%s</small>" % esc(E["withSite"]),
             esc(E["kit"] % sentence(kit_feats)) + " " + esc(E["alone"] % money(kit["price"]))),
            ("photo-shoot", "Sesión de fotos" if es else ph["name"], money(ph["price"]), "", esc(L["photos"]))]
    subs = "".join(
        '<label class="item sub" data-k="%s"><input class="pk-in" type="checkbox" value="%s"><span class="item-n"><i class="mark sq" aria-hidden="true"></i>%s</span>'
        '<span class="item-p">%s%s</span><span class="item-d">%s</span></label>' % (k, k, esc(n), pr, (" " + small) if small else "", d)
        for k, n, pr, small, d in rows)
    carerow = ('<div class="item sub" data-k="care"><span class="item-n">%s</span>'
               '<span class="item-p"><small>%s</small> %s<small>%s</small></span><span class="item-d">%s <a href="/care-plans.html">%s</a></span></div>'
               % (esc(L["care"][0]), L["from"], t_from("care"), L["mo"], esc(L["care"][1]), esc(E["carePlans"])))
    pay = D["policies"]["payment"]
    data = {
        "sites": [{"k": p["key"], "n": p["name"], "p": p["price"]} for p in D["packages"]],
        "adds": [{"k": "logo", "n": logo["name"], "p": logo["price"]},
                 {"k": "brand-kit", "n": kit["name"], "p": kit["withWebsite"], "covers": kit["includesKeys"]},
                 {"k": "photo-shoot", "n": "Sesión de fotos" if es else ph["name"], "p": ph["price"], "inside": ph["includedIn"]}],
        "care": {"from": min(c["monthly"] for c in D["carePlans"])},
        "founding": {"k": "launch", "p": D["founding"]["price"], "left": D["founding"]["spotsLeft"]},
        "pay": [pay["es"]["deposit"] if es else pay["deposit"], pay["es"]["over2500"] if es else pay["over2500"]],
        "t": {k: E[k] for k in ("site", "inKit", "inPremium", "founding", "sms", "smsMe", "smsCare")},
        "from": L["from"], "mo": L["mo"], "careName": L["care"][0], "spots": spots_text(),
    }
    summary = (
        '<div class="est-stick"><a class="est-bar" id="estBar" href="#estSum" hidden><span>%s</span><b id="estBarN">%s</b></a></div>'
        '<div class="box sum rv" id="estSum"><h3 class="sum-h">%s</h3><ul class="sum-lines" id="estLines"><li><span>%s</span><b>%s</b></li></ul>'
        '<p class="sum-row sum-total"><span>%s</span><b class="est-n" id="estTotal">%s</b></p>'
        '<p class="sum-row"><span>%s</span><b id="estDep">%s</b></p><p class="fine" id="estPay">%s</p>'
        '<p class="sum-row" id="estCare"><span>%s</span><b><small>%s</small> %s<small>%s</small></b></p>'
        '<p class="sum-row sum-due"><span>%s</span><b>$0</b></p>'
        '<p class="fine" id="estNote">%s</p>'
        '<div class="btns"><a class="btn btn-primary btn-wrap" id="estText" href="%s">%s</a><a class="btn btn-ghost" href="%s">%s</a></div></div>'
        % (esc(E["bar"]), money(pop["price"]), esc(E["title"]), esc(E["site"] % pop["name"]), money(pop["price"]),
           esc(E["total"]), money(pop["price"]), esc(E["start"]), money(pop["price"] // 2),
           esc((pay["es"] if es else pay)["over2500" if pop["price"] > 2500 else "deposit"]),
           esc(E["monthly"]), L["from"], t_from("care"), L["mo"], esc(L["due"]),
           esc(E["fine"]), esc(page_sms()), esc(E["text"]), L["formHref"], esc(L["formBtn"])))
    head = lambda title, note: '<h3 class="items-h">%s <span>%s</span></h3>' % (title, esc(note))
    return ('<div class="items boxed est" id="est" data-est="%s"><p class="est-hint">%s</p>%s<div class="boxes">%s</div>'
            '<div class="pair"><div class="pair-c">%s<div class="box group rv">%s</div></div>'
            '<div class="pair-c">%s<div class="box group rv">%s</div></div></div>%s</div>'
            % (esc(json.dumps(data, ensure_ascii=False), quote=True), esc(E["hint"]), head(web, E["pick"]), "".join(boxes),
               head(addons, E["optional"]), subs, head(care, E["included"]), carerow, summary))


VAN = (
    '<svg class="van" viewBox="0 0 900 400" aria-hidden="true"><ellipse class="van-shadow" cx="470" cy="376" rx="420" ry="9"/>'
    '<g class="van-body"><g class="van-rack"><path d="M330 56V34M560 56V34M790 56V34"/><path d="M300 34H850M300 20H850M340 20v14M390 20v14M440 20v14M490 20v14M540 20v14M590 20v14M640 20v14M690 20v14M740 20v14M790 20v14"/></g>'
    '<path class="van-side" d="M40 318 34 262Q34 234 62 224L150 192 236 74Q250 54 280 54H848Q872 54 872 78V316Q872 326 862 326H52Q42 326 40 318Z"/>'
    '<path class="van-stripe" d="M35 270 34 262Q34 250 40 242L872 242V272H35Z"/>'
    '<path class="van-dark" d="M32 296H872V316Q872 330 860 330H50Q34 330 33 314Z"/>'
    '<path class="van-glass" d="M178 190 249 92Q255 84 266 84H326V190Z"/><path class="van-line" d="M262 84V190M340 78V296"/>'
    '<path class="van-dark" d="M300 206h26v7h-26zM186 168q-16 0-16 14v12q0 8 9 8h11z"/><path class="van-lamp" d="M40 240 46 232Q56 226 74 224L66 246H38Z"/><path class="van-tail" d="M862 150h10v56h-10z"/>'
    '<text class="van-name" id="vanName" x="606" y="168" text-anchor="middle">%s</text><text class="van-sub" x="606" y="220" text-anchor="middle">Elgin, IL</text></g>'
    '<g class="wheel" style="transform-origin:180px 324px"><circle class="tire" cx="180" cy="324" r="50"/><circle class="rim" cx="180" cy="324" r="29"/><path class="spokes" d="M180 300v48M156 324h48M163 307l34 34M197 307l-34 34"/></g>'
    '<g class="wheel" style="transform-origin:690px 324px"><circle class="tire" cx="690" cy="324" r="50"/><circle class="rim" cx="690" cy="324" r="29"/><path class="spokes" d="M690 300v48M666 324h48M673 307l34 34M707 307l-34 34"/></g></svg>')


def t_hero():
    """Home pages: the opening. The visitor's business name goes on the van and on the phone beside it.
    Typing in the field also fills the story, the text message and the sample page (assets/site.js, [data-biz] and #tryBiz)."""
    es = LANG == "es"
    T = {"h": ("Su nombre ya está en la camioneta.", "Póngalo en un sitio web."),
         "p": "Soy Andrew, de Elgin. Hago sitios web para contratistas y negocios locales, los mantengo funcionando y, si quiere más llamadas, manejo sus anuncios. Precios fijos desde %s.",
         "l": "¿Cómo se llama su negocio?", "ph": "Escríbalo y véalo en su sitio", "n": "Es solo una muestra. No se envía nada.", "go": "Ver la muestra completa", "href": "/muestra.html",
         "head": "Trabajo de calidad, bien hecho.", "photo": "Sus fotos van aquí", "call": "Llamar", "rev": "Sus reseñas de Google van aquí"} if es else \
        {"h": ("Your name is on the van.", "Put it on a website."),
         "p": "I’m Andrew, in Elgin. I build websites for contractors and local businesses, keep them running and, if you want more calls, run your ads. Flat prices from %s.",
         "l": "What’s your business called?", "ph": "Type it and watch", "n": "Just a preview. Nothing is sent.", "go": "See the full sample site", "href": "/sample.html",
         "head": "Quality work, done right.", "photo": "Your job photos go here", "call": "Call now", "rev": "Your Google reviews go here"}
    you = story_words()["you"]
    return ('<section class="hero lot" id="top"><div class="wrap lot-top"><h1><span>%s</span> <span>%s</span></h1><div class="hero-copy"><p class="lede">%s</p>%s</div>'
            '<div class="lot-van">%s</div></div>'
            '<div class="road"><div class="wrap"><form class="plate" id="tryForm" action="%s" hidden><label for="tryBiz">%s</label>'
            '<input id="tryBiz" type="text" maxlength="40" autocomplete="organization" autocapitalize="words" spellcheck="false" enterkeyhint="done" placeholder="%s">'
            '<p class="plate-n"><span>%s</span><a href="%s" id="tryGo" hidden>%s</a></p></form>'
            '<div class="hp" aria-hidden="true"><div class="hp-in"><p class="hp-bar"><b data-biz>%s</b><i></i></p><p class="hp-h">%s</p><p class="hp-call">%s</p><p class="hp-photo">%s</p><p class="hp-li"></p><p class="hp-li s"></p><p class="hp-rev">%s</p></div></div>'
            '</div></div></section>'
            % (T["h"] + (T["p"] % t_from("websites"), t_textcta(), VAN % you, T["href"], T["l"], T["ph"], T["n"], T["href"], T["go"], you, T["head"], T["call"], T["photo"], T["rev"])))


def page_count(p):
    return int(re.search(r"\d+", p["pages"]).group())


def sheets(p):
    """One little page per page the package can have (3, 5, 8), so the sizes compare at a glance."""
    n = page_count(p)
    return '<div class="sheets" aria-hidden="true">%s</div>' % "".join('<i style="--i:%d"></i>' % i for i in range(n))


def t_packs():
    """Home pages: the three website packages, then what is monthly, on one sheet. On the English page each card opens its full list on the pricing page."""
    L, es = STR[LANG], LANG == "es"
    out = []
    for p in D["packages"]:
        w = p["es"] if es else p
        pages = re.sub(r"\s*\(.*?\)", "", w["pages"])
        inner = (('<span class="tag">%s</span>' % L["popular"] if p.get("popular") else "") + sheets(p) +
                 '<h3>%s</h3><div class="price">%s%s</div><p class="pkg-start">%s</p><p class="muted pitch">%s</p><p class="item-s"><i>%s</i><i>%s</i></p>'
                 % (esc(p["name"]), "<small>%s</small> " % L["from"] if p.get("priceFrom") else "", money(p["price"]), esc(start_text(p)),
                    esc(w["pitch"]), esc(L["pages"] % pages), esc(w["timeline"][0].upper() + w["timeline"][1:])))
        cls = "card pkg mini rv%s" % (" pop" if p.get("popular") else "")
        out.append('<article class="%s">%s</article>' % (cls, inner) if es else
                   '<a class="%s" href="/pricing.html#p-%s">%s<span class="pkg-more">See what’s included</span></a>' % (cls, p["key"], inner))
    ads = min(D["adPlans"]["plans"], key=lambda x: x["monthly"])
    T = [("Plan de mantenimiento", "Con todo sitio, cada mes", "Lo mantengo en línea, arreglo lo que falle y hago sus cambios. Cancele cuando quiera.", "", ""),
         ("Anuncios", "Opcional, cada mes", "Facebook, Instagram y Google, para gente cerca de usted.", "#anuncios", "Ver anuncios")] if es else \
        [("Care plan", "With every website, monthly", "I keep it online, fix anything broken and make your changes. Cancel anytime.", "/pricing.html#care", "See care plans"),
         ("Ads", "Optional, monthly", "Facebook, Instagram and Google ads, shown to people nearby.", "/pricing.html#ads", "See ads")]
    pr = [money(care_low()["monthly"]), money(ads["monthly"])]
    rows = "".join('<div class="mo-row"><h3>%s</h3><p class="mo-when">%s</p><p class="mo-d muted">%s%s</p><p class="price"><small>%s</small> %s<small>%s</small></p></div>'
                   % (n, w, d, ' <a href="%s">%s</a>' % (h, a) if h else "", L["from"], price, L["mo"]) for (n, w, d, h, a), price in zip(T, pr))
    return '<div class="pkgs">%s</div><div class="mo">%s</div>' % ("".join(out), rows)


def t_thread():
    """Home pages: the close. How it goes, told as the text thread it is, ending with the visitor's own first text already typed."""
    es = LANG == "es"
    T = {"h": "Mándeme un texto. Así funciona.", "p": "Soy Andrew Calles. Calles Group soy yo, aquí en Elgin. Usted trata conmigo desde el primer mensaje hasta el día del lanzamiento, y todo se puede hacer en español.",
         "s": [("Cuénteme de su negocio.", "Le mando un plan y un precio fijo por escrito."), ("Diseño y construyo su sitio.", "Usted lo ve primero. Nada se publica hasta que usted lo apruebe."),
               ("Su sitio se publica.", "Su dominio queda a su nombre. Yo lo mantengo mientras tenga su plan.")], "t": "Su mensaje, ya escrito", "x": ""} if es else \
        {"h": "Text me. Here’s how it goes.", "p": "I’m Andrew Calles. Calles Group is me, based in Elgin. You work with me from the first text to launch day. No call center, no handoffs.",
         "s": [("Tell me about your business.", "I send you a plan and a flat price in writing."), ("I design and build your site.", "You see it first. Nothing goes live until you approve it."),
               ("Your site goes live.", "Your domain is in your name. Leave anytime with your files.")], "t": "Your text, already typed",
         "x": '<p>Hablo español. <a href="/es.html" lang="es" hreflang="es">Ver esta página en español</a></p>'}
    hello = STR[LANG]["smsBody"] % ""
    return ('<section class="sec talk" id="talk" aria-labelledby="talk-h"><div class="wrap"><div class="talk-me"><h2 id="talk-h">%s</h2><p class="muted">%s</p>%s</div>'
            '<div class="talk-main"><ol class="thread rv">%s</ol><div class="draft"><span>%s</span><p data-hello>%s</p></div>%s</div></div></section>'
            % (T["h"], T["p"], T["x"], "".join('<li style="--i:%d"><b>%s</b> %s</li>' % (i, a, b) for i, (a, b) in enumerate(T["s"])), T["t"], esc(hello), t_textcta()))


def t_watch():
    """The intro video as a small button. It opens in a box over the page (assets/site.js); without scripts it is a plain link to the file."""
    return ('<a class="watch" id="watch" href="/assets/video/home-wide.mp4" data-tall="/assets/video/home-tall.mp4"><img src="/assets/video/thumb.jpg" width="120" height="68" alt="" loading="lazy">'
            '<span><b>Watch the video</b>41 seconds, with sound</span></a>')


def story_words():
    return {"h": "Un buen sitio web hace tres cosas.", "q": "pintor cerca de mí", "you": "Su negocio", "call": "Llamar", "now": "Llamar ahora", "calling": "Llamando",
         "s": [("La gente lo encuentra", "Hecho para aparecer cuando alguien busca su oficio en su ciudad."),
               ("Confían en usted", "Su trabajo, sus servicios y sus reseñas en un solo lugar, limpio y claro."),
               ("Le llaman", "Un toque para llamarle o escribirle, desde el celular.")]} if LANG == "es" else \
        {"h": "A good website does three things.", "q": "painter near me", "you": "Your business", "call": "Call", "now": "Call now", "calling": "Calling",
         "s": [("People find you", "Built to show up when someone searches for your trade in your town."),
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
            '</div>' % (T["q"], T["you"], T["call"], row * 3, T["you"], T["now"], T["calling"], T["you"]))


def story_steps(T):
    return '<ol class="story-steps">%s</ol>' % "".join(
        '<li data-s="%d"><h3>%s</h3><p class="muted">%s</p></li>' % (i + 1, esc(a), esc(c)) for i, (a, c) in enumerate(T["s"]))


def t_story():
    """Home pages: the three-step story. A small phone plays search, site, call once (assets/site.js); the three lines beside it say the same in words."""
    T = story_words()
    return ('<section class="sec" id="why" aria-labelledby="why-h"><div class="wrap">'
            '<div class="sec-head"><h2 id="why-h">%s</h2></div>'
            '<div class="story" id="story" data-step="2">%s<div class="story-side">%s%s</div></div></div></section>'
            % (T["h"], story_phone(T), story_steps(T), "" if LANG == "es" else t_watch()))


def t_lpphone():
    """Ad landing page: the same phone, searching for a contractor."""
    return story_phone(dict(story_words(), q="roofer near me"))


def t_lpsteps():
    T = story_words()
    return story_steps(dict(T, s=[("People find you", "Someone nearby searches for your trade. Your business shows up."),
                                  ("They trust you", "They see your work and your services on one clean page."),
                                  ("They call you", "One tap and your phone rings.")]))


def t_quoteform():
    """The scripts that mount Wix's quote form in <div id="quote">. Shared by contact.html and the ad landing page."""
    return part("quote-form").replace("{{needs}}", t_needs())


def t_payback():
    """Home pages: "What's one job worth to you?" One tap answers with how many jobs pay for the lowest-priced website.
    assets/site.js adds the amounts and does the dividing; the price and every word arrive here, from offers.json."""
    T = {"q": "¿Cuánto le deja un trabajo?", "wait": "Toque uno y vea qué tan rápido se paga un sitio web.", "tpl": "Un sitio de %p se paga solo con %n.",
         "one": "trabajo", "many": "trabajos", "fine": "Son solo cuentas, no una promesa."} if LANG == "es" else \
        {"q": "What’s one job worth to you?", "wait": "Tap one to see how fast a website pays for itself.", "tpl": "A %p website pays for itself in %n.",
         "one": "job", "many": "jobs", "fine": "Just the math, not a promise."}
    return ('<div class="payback" id="payback" data-price="%s" data-tpl="%s" data-one="%s" data-many="%s" hidden><p class="payback-q" id="pbQ">%s</p>'
            '<div class="chips-row" id="pbJobs" role="group" aria-labelledby="pbQ"></div><p class="payback-a" id="pbA" aria-live="polite">%s</p><p class="fine">%s</p></div>'
            % (t_from("websites"), esc(T["tpl"], quote=True), T["one"], T["many"], T["q"], T["wait"], T["fine"]))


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


def t_stamp():
    """The founding client offer as a rubber stamp."""
    f = D["founding"]
    title, text = (f["es"]["title"], f["es"]["text"]) if LANG == "es" else (f["title"], f["text"])
    return '<div class="stamp"><b>%s</b><span>%s</span><i>%s</i></div>' % (esc(title), esc(text), esc(spots_text()))


def t_faqes(*ids):
    return accordion([(f["id"], f["es"]["q"], "<p>%s</p>" % esc(f["es"]["a"])) for f in faq_items(ids=ids)])


def expander(uid, inner, label="See everything"):
    return ('<div class="acc-item xp"><div class="xp-h"><button type="button" class="acc-btn xp-btn" aria-expanded="false" aria-controls="x-%s" id="xb-%s">%s%s</button></div>'
            '<div class="acc-body" id="x-%s" role="region" aria-labelledby="xb-%s"><div><div class="acc-in">%s</div></div></div></div>'
            % (uid, uid, label, chev(), uid, uid, inner))


def t_packages():
    """Website packages: 3 cards, stacked on a phone and three across on a desktop. Every card carries the same facts in the same order:
    price, what starts it, one line, pages / timeline / rounds, then what you get."""
    L = STR[LANG]
    cards = []
    for p in D["packages"]:
        pages = re.sub(r"\s*\(.*?\)", "", p["pages"])  # the note about bigger sites is the line under the cards
        chips = "".join("<i>%s</i>" % esc(c) for c in (L["pages"] % pages, p["timeline"].capitalize(), L["rounds"] % p["rounds"]))
        plus = '<p class="plus">Everything in %s, plus:</p>' % esc(p["buildsOn"]) if p.get("buildsOn") else ""
        cards.append(
            '<article class="card pkg rv%s" id="p-%s">' % (" pop" if p.get("popular") else "", p["key"]) +
            ('<span class="tag">%s</span>' % L["popular"] if p.get("popular") else "") + sheets(p) +
            '<h3>%s</h3>' % esc(p["name"]) +
            ('<div class="price"><small>from</small> %s</div>' % money(p["price"]) if p.get("priceFrom") else '<div class="price">%s</div>' % money(p["price"])) +
            '<p class="pkg-start">%s</p>' % esc(start_text(p)) +
            '<p class="muted pitch">%s</p>' % esc(p["pitch"]) +
            '<p class="item-s">%s</p>' % chips +
            '<div class="pkg-list">%s%s</div>' % (plus, tick_list(p["includes"])) +
            pick_btns(p["key"], p["name"]) +
            "</article>")
    return '<div class="pkgs">%s</div>' % "".join(cards)


def t_founding():
    """Founding client banner."""
    f = D["founding"]
    return ('<div class="card teaser founding rv"><div><span class="save-tag">%s</span><p><b>%s:</b> %s</p></div>'
            '%s</div>'
            % (esc(spots_text()), esc(f["title"]), esc(f["text"]), pick_btns(f["key"], "the founding client offer", "ghost")))


def t_extras():
    """Logo, Brand Kit and photo shoot as one short list. No cards and no buttons: they are added when we talk."""
    logo, kit, ph, es = est_parts()
    L, E = STR[LANG], STR[LANG]["est"]
    rows = [(logo["key"], logo["name"], money(logo["price"]), "", esc(L["logo"])),
            (kit["key"], kit["name"], money(kit["withWebsite"]), "<small>%s</small>" % esc(E["withSite"]),
             esc(E["kit"] % sentence(kit["features"])) + " " + esc(E["alone"] % money(kit["price"]))),
            (ph["key"], ph["name"], money(ph["price"]), "", esc(L["photos"]))]
    return '<div class="items extras rv">%s</div>' % "".join(
        '<div class="item" id="%s"><span class="item-n">%s</span><span class="item-p">%s%s</span><span class="item-d">%s</span></div>'
        % (k, esc(n), pr, (" " + small) if small else "", d) for k, n, pr, small, d in rows)


def t_band():
    return '<p class="note-line">%s <a href="%s">Text Andrew</a></p>' % (esc(D["customBand"]), esc(page_sms()))


def care_card(c, main=False, button=True):
    lis = "".join('<li%s>%s</li>' % (' class="spot"' if f.get("spotlight") else "",
                                      ("<b>%s</b>" if f.get("bold") else "%s") % esc(f["t"])) for f in c["features"])
    # Only the plan that comes with every site shows its price by the day.
    day = '<p class="pkg-start">%s</p>' % esc(STR[LANG]["perDay"] % per_day(c["monthly"])) if main else ""
    return ('<article class="card plan rv%s" id="%s"><h3>%s</h3><div class="price">%s<small>/mo</small></div>%s<ul class="ticks">%s</ul>%s</article>'
            % (" plan-main" if main else "", c["key"], esc(c["name"]), money(c["monthly"]), day, lis,
               pick_btns(c["key"], "the %s care plan" % c["name"], "primary" if main else "ghost") if button else ""))


def t_care(where="page"):
    """The care plan. One plan up front (the lowest-priced one, which comes with every website); the bigger plans wait behind
    "Need more done each month?". {{care}} is the care plans page; {{care pricing}} is the shorter one on the pricing page, with no buttons."""
    plans = sorted(D["carePlans"], key=lambda c: c["monthly"])
    page = where == "page"
    more = "".join(care_card(c, button=page) for c in plans[1:])
    return ('<div class="care1">%s<details class="more-plans"><summary>%s</summary><div class="more-grid">%s</div></details></div>'
            % (care_card(plans[0], main=True, button=page), esc(D["careMore"]), more))


def t_ads():
    """Ads: two cards like the website packages (name, monthly price, one line, checklist, button), then the ad-budget box
    and the fine print. Words and prices are in adPlans in offers.json (English, and Spanish under es)."""
    A, es = D["adPlans"], LANG == "es"
    W = A["es"] if es else A
    L = STR[LANG]
    cards = []
    for p in A["plans"]:
        pitch, feats = (p["es"]["pitch"], p["es"]["features"]) if es else (p["pitch"], p["features"])
        cards.append(
            '<article class="card pkg ad rv" id="%s"><h3>%s</h3><div class="price">%s<small>%s</small></div>'
            '<p class="muted pitch">%s</p><div class="pkg-list">%s</div>%s</article>'
            % (p["key"], esc(p["name"]), money(p["monthly"]), L["mo"], esc(pitch), tick_list(feats),
               pick_btns("ads", p["name"], body="adsBody")))
    return ('<div class="pkgs two">%s</div><div class="wix-box ad-budget rv"><p>%s</p></div><p class="note-line">%s</p>'
            % ("".join(cards), esc(W["budget"]), esc(W["fine"])))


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
    return ('<p class="ways-num">Call or text <a href="%s">%s</a> or email <a href="mailto:%s">%s</a></p>'
            '<ul class="ways">'
            '<li><a class="btn btn-ghost" href="%s">Call</a></li>'
            '<li><a class="btn btn-ghost" href="%s">Text</a></li>'
            '<li><a class="btn btn-ghost" href="mailto:%s">Email</a></li></ul>'
            % (B["phoneHref"], B["phoneDisplay"], B["email"], B["email"], B["phoneHref"], esc(page_sms()), B["email"]))


def pay_methods():
    return "".join("<li>%s</li>" % esc(m) for m in D["policies"]["payment"]["methods"])


def t_payment():
    pay = D["policies"]["payment"]
    if FLAGS["paymentsLive"]:
        # Paste the pay button or payment link inside this mount.
        return '<div class="card mount" id="wix-payment-mount"></div>'
    how = " or ".join(m.lower() if i else m for i, m in enumerate(pay["methods"]))
    return ('<div class="card placeholder"><span class="tag">%s</span>'
            '<h2 class="h3">How to pay today</h2>'
            '<p><b>%s.</b> Call or text <a href="%s">%s</a> and Andrew will give you the details.</p>'
            '<p class="muted small">%s</p></div>' % (esc(pay["soon"]), esc(how), B["phoneHref"], B["phoneDisplay"], esc(pay["invoiceDue"])))


def t_deposits():
    """Pay your deposit page: the 50% that starts each package, worked out from offers.json."""
    f = D["founding"]
    rows = [("%s, founding client rate" % find(D["packages"], "launch")["name"], f["price"])] if f.get("spotsLeft") else []
    rows += [(p["name"], p["price"], p.get("priceFrom")) for p in D["packages"]]
    out = []
    for row in rows:
        name, price, quoted = (row + (False,))[:3]
        out.append('<div class="item"><span class="item-n">%s</span><span class="item-p">%s</span><span class="item-d">%s</span></div>'
                   % (esc(name), ("from " if quoted else "") + money(price // 2),
                      "Half of your quoted price starts the work." if quoted else "Half of %s starts the work." % money(price)))
    return '<div class="items">' + "".join(out) + "</div>"


def t_policy(*path):
    v = D["policies"]
    for k in path:
        v = v[k]
    return esc(v)


def t_faqall():
    out = []
    groups = []
    for f in D["faqs"]:
        if f["group"] not in groups:
            groups.append(f["group"])
    out.append('<nav class="chips faq-jump" aria-label="FAQ topics">' + "".join(
        '<a class="chip" href="#%s">%s</a>' % (re.sub(r"[^a-z]+", "-", g.lower()), esc(g)) for g in groups) + "</nav>")
    for g in groups:
        gid = re.sub(r"[^a-z]+", "-", g.lower())
        out.append('<section class="faq-group rv" id="%s" aria-labelledby="h-%s"><h2 id="h-%s">%s</h2>%s</section>'
                   % (gid, gid, gid, esc(g), t_faqgroup(*g.split())))
    return "".join(out)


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
    "price": t_price,      # {{price growth}}     -> $2,000
    "swatches": t_swatches,  # the sample site's color buttons
    "from": t_from,        # {{from websites}}    -> $1,500
    "faq": t_faq,          # {{faq own-site time-how}}
    "towns": t_towns,      # {{towns}}            -> service area chips
    "phone": lambda: '<a href="%s">%s</a>' % (B["phoneHref"], B["phoneDisplay"]),
    "email": lambda: '<a href="mailto:%s">%s</a>' % (B["email"], B["email"]),
    "reply": lambda: B["replyTime"],
    "partial": lambda name: part(name),  # {{partial before-after}}
    "packages": t_packages,  # the 3 website cards
    "story": t_story,        # home: the three-step story with the small phone
    "payback": t_payback,    # home: how many jobs pay for a website
    "extras": t_extras,      # logo, Brand Kit and photo shoot as one short list
    "founding": t_founding,  # founding client banner
    "brandnote": lambda: esc(D["brandingNote"]),
    "photonote": lambda: esc(D["photosNote"]),
    "band": t_band,          # "Need something that's not here?" band
    "care": t_care,          # the care plan: one up front, the bigger ones behind a tap
    "carehead": lambda k: esc(D["careHead"][k]),  # {{carehead title}}
    "carefine": lambda: esc(D["careFine"]),
    "faqgroup": t_faqgroup,  # {{faqgroup Care plans}}
    "faqall": t_faqall,      # every FAQ, grouped
    "needs": t_needs,        # JSON map of ?need= keys for the contact page
    "lpphone": t_lpphone,    # ad landing page: the story phone
    "lpsteps": t_lpsteps,    # ad landing page: the three story steps
    "quoteform": t_quoteform,  # the Wix quote form scripts
    "textcta": t_textcta,    # the main call to action: Text Andrew (phones) / the number big (computers), then the form
    "payment": t_payment,    # payment mount, or the placeholder while flags.paymentsLive is false
    "ways": contact_ways,    # call / text / email buttons
    "cookies": t_cookies,    # privacy policy: the cookies paragraph
    "policy": t_policy,      # {{policy payment deposit}}
    "hero": t_hero,          # home: the van, the field and the phone
    "packs": t_packs,        # home: the three packages, then the monthly rows
    "thread": t_thread,      # home: how it goes, as a text thread, with the closing buttons
    "watch": t_watch,        # home: the intro video button
    "ads": t_ads,              # pricing / Spanish page: the two ads cards, budget box and fine print
    "adsfaq": t_adsfaq,
    "adsub": lambda: esc((D["adPlans"]["es"] if LANG == "es" else D["adPlans"])["sub"]),        # Spanish page: the ads FAQs
    "lineitems": t_lineitems,  # sample pages: packages and extras as estimate line items
    "stamp": t_stamp,          # the founding offer as a rubber stamp
    "faqes": t_faqes,          # {{faqes own-site time-how}} in Spanish
    "deposits": t_deposits,    # deposit amount per package
    "sms": lambda: esc(page_sms()),  # sms: link with this page's typed hello
    "tel": lambda: B["phoneHref"],
    "phonenum": lambda: B["phoneDisplay"],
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
    navlinks = "".join('<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if meta.get("nav") == k else "", n) for k, h, n in nav)
    foot = "".join('<a href="%s">%s</a>' % (h, n) for k, h, n in nav)
    foot += ('<a href="/muestra.html">Vea una muestra</a><a href="%s">%s</a><a href="/" lang="en">English</a>' % (esc(page_sms()), L["book"])) if lang == "es" else \
        '<a href="/sample.html">See a sample site</a><a href="%s">Text Andrew</a><a href="/contact.html#form">Contact form</a><a href="/pay-deposit.html">Pay your deposit</a><a href="/es.html" lang="es">Español</a>' % esc(page_sms())
    towns = "".join('<a href="/%s">Web design %s</a>' % (t["page"], esc(t["name"])) for t in D["serviceArea"]["towns"] if t.get("page"))
    # The English home page and the Spanish page point at each other for search engines.
    alt = ('<link rel="alternate" hreflang="en" href="%s/">\n<link rel="alternate" hreflang="es" href="%s/es.html">\n'
           '<link rel="alternate" hreflang="x-default" href="%s/">\n' % (BASE, BASE, BASE)) if slug in ("index", "es") else \
          ('<link rel="alternate" hreflang="en" href="%s/sample.html">\n<link rel="alternate" hreflang="es" href="%s/muestra.html">\n' % (BASE, BASE)) if slug in ("sample", "muestra") else ""
    head = fill(part("head"), dict(COMMON, lang=lang, skip=L["skip"], alternates=alt,
        title=esc(meta["title"]), description=esc(meta["description"]), url=url,
        robots="index, follow" if meta.get("index", True) else "noindex, follow",
        verify='<meta name="google-site-verification" content="ADdwPb9axnmWCbzpY3gyaaUnq09scu5mJBVPGQg933g">\n' if slug == "index" else "",
        adstag=ads_tag(), jsonld=jsonld(schemas)))
    # Ad landing pages ("bare": true) get a header and footer with no menu, so every click stays on the page.
    bare = "-bare" if meta.get("bare") else ""
    hdr = {**COMMON, **L, "navlinks": navlinks, "textHref": esc(page_sms()), "textNum": L["textNum"] % B["phoneDisplay"]}
    out = head + fill(part("header" + bare), hdr) + body.strip() + "\n" + \
        fill(part("footer" + bare), {**COMMON, **L, "footlinks": foot, "townlinks": towns, "year": datetime.date.today().year, "scripts": meta.get("scripts", "")})
    open(os.path.join(ROOT, slug + ".html"), "w", encoding="utf-8").write(bust(out))
    return url if meta.get("index", True) else None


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
        global LANG, PAGE_FOR
        LANG, PAGE_FOR = meta.get("lang", "en"), meta.get("smsFor", "")
        body = expand(raw[m.end():])
        # Inner pages get a "Home / This page" line at the top, so there is always a way back.
        if meta.get("crumb") and '<div class="hero-copy">' in body:
            body = body.replace('<div class="hero-copy">', '<div class="hero-copy">' + crumbs([("Home", "/"), (meta["crumb"], None)]), 1)
        schemas = []
        for s in meta.get("schema", []):
            if s == "business":
                schemas.append(schema_business())
            elif s.startswith("faq:"):
                fs = faq_items(group=s[4:]) if s[4:] != "all" else D["faqs"]
                schemas.append(schema_faq([(f["q"], f["a"]) for f in fs]))
        if meta.get("crumb"):
            schemas.append(schema_crumbs([("Home", "/"), (meta["crumb"], "/%s.html" % slug)]))
        u = render(slug, meta, body, schemas)
        LANG, PAGE_FOR = "en", ""
        if u:
            urls.append(u)
        print("built", slug + ".html")
    return urls


def emlast(text, n=2):
    """Headings used to accent their last words. The current look sets them as one piece."""
    return esc(text)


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
        page = "web-design-%s.html" % t["slug"]
        url = BASE + "/" + page
        trail = [("Home", "/"), ("Web design " + t["name"], "/" + page)]
        rows = "".join(
            '<a class="prow rv" href="/pricing.html#p-%s"><b>%s</b><span class="muted">%s</span><span class="prow-p">%s</span></a>'
            % (p["key"], esc(p["name"]), esc(p["pitch"]), pmoney(p)) for p in D["packages"])
        faq = accordion([("%s-%d" % (t["slug"], i), q, "<p>%s</p>" % esc(a)) for i, (q, a) in enumerate(t["faq"])])
        others = "".join('<a class="chip" href="/%s">%s</a>' % (o["page"], esc(o["name"])) for o in linked if o["page"] != page)
        body = (
            '<section class="hero hero-short"><div class="wrap"><div class="hero-copy">' + crumbs(trail) +
            '<h1>%s</h1>' % emlast(t["h1"], len(t["name"].split()) + 1) +
            '<p class="lede">%s</p>' % esc(t["lead"]) +
            t_textcta() +
            '</div></div></section>'
            '<section class="sec sec-tight"><div class="wrap"><div class="prose rv"><h2>%s</h2>%s</div></div></section>' % (emlast(t["why_h"]), "".join("<p class=\"muted\">%s</p>" % esc(w) for w in t["why"])) +
            '<section class="sec band"><div class="wrap"><div class="sec-head rv"><h2>Website packages for %s businesses</h2><p class="muted">Flat prices, the same in %s as everywhere else.</p></div>'
            '<div class="prows rv">%s</div><p class="sec-end rv"><a href="/pricing.html">Compare website packages and branding</a></p></div></section>' % (esc(t["name"]), esc(t["name"]), rows) +
            '<section class="sec"><div class="wrap"><div class="sec-head rv"><h2>Who I build for in %s</h2></div><div class="chips rv">%s</div></div></section>'
            % (esc(t["name"]), "".join('<span class="chip">%s</span>' % esc(w) for w in t["who"])) +
            '<section class="sec band"><div class="wrap narrow"><div class="sec-head rv"><h2>Questions from %s business owners</h2></div><div class="rv">%s</div>'
            '<p class="sec-end rv"><a href="/faq.html">More answers in the FAQ</a></p></div></section>' % (esc(t["name"]), faq) +
            '<section class="sec sec-mid"><div class="wrap"><div class="sec-head rv"><h2>Also serving nearby</h2><p class="muted">%s</p></div><div class="chips rv">%s</div></div></section>'
            % (esc(D["serviceArea"]["note"]), others) +
            t_cta("Let's get your %s business more calls." % esc(t["name"]), "Tell me about your business. I reply %s." % B["replyTime"]))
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
             "Written in Andrew's own words (\"I\" means Andrew).", "",
             "Flat prices, shown before any work starts. Every website comes with a monthly care plan "
             "(hosting included). No lead or results guarantees.", "",
             "## Contact", "",
             "- Text or call Andrew at %s. I reply %s." % (B["phoneDisplay"], B["replyTime"]),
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
