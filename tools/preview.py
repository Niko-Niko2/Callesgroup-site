#!/usr/bin/env python3
"""Makes a copy of the built site that works from any folder, for private previews.

  python3 tools/build.py && python3 tools/preview.py

Output: _preview/ (not committed, not published). Differences from the real site:
  - every /root link becomes a relative link, so the copy works without a web server at the domain root
  - every page is marked noindex and carries a "Preview. Not live." bar, with the Google tag taken out
  - the Wix quote form is replaced by a note, because it only loads on the real domain
  - an opening plays every time its page opens, not once a visit, so it can be watched again
"""
import os
import re
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "_preview")
BAR = '<div style="background:#EDEAE6;color:#151515;padding:7px 16px;font:600 13px/1.4 Montserrat,Arial,sans-serif">Preview. Not live.</div>'
# what the preview says about itself when Andrew searches his artifacts
ABOUT = ('<meta name="claude:search" content="Private preview of the Calles Group website before a change goes live: home, pricing, care plans, FAQ, get found, '
         'the sample site, town pages and the Spanish pages. Every page carries a Preview. Not live. bar. Graphite, bone and work-zone yellow with big condensed '
         'headings. On the home page the logo tows in the word WEIGHT on a rope.">')
NOTE = ('<script>window.cgFormDown=function(){};document.getElementById("quote").innerHTML=\'<p style="padding:8px 0 24px"><b>The quote form loads here on the real site.</b> '
        'It is the same Wix form that is live today, so leads keep landing in Wix.</p>\';</script>')


def rel(m):
    attr, url = m.group(1), m.group(2)
    if url == "/":
        return '%s="index.html"' % attr
    if url.startswith("/#"):
        return '%s="index.html%s"' % (attr, url[1:])
    return '%s="%s"' % (attr, url[1:])


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(os.path.join(OUT, "assets", "fonts"))
    n = 0
    for f in sorted(os.listdir(ROOT)):
        if not f.endswith(".html") or f == "palette-preview.html" or f.endswith("-bundle.html"):
            continue
        t = open(os.path.join(ROOT, f), encoding="utf-8").read()
        t = re.sub(r'\b(href|src|data-tall|action)="(/[^"/][^"]*|/#[^"]*|/)"', rel, t)
        t = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex, nofollow">', t)
        t = re.sub(r'<script async src="https://www.googletagmanager.com[\s\S]*?</script>\n<script>[\s\S]*?</script>\n', "", t)
        t = re.sub(r'<link rel="(canonical|alternate)"[^>]*>\n', "", t)
        t = re.sub(r'<script type="speculationrules">[\s\S]*?</script>\n', "", t)
        t = t.replace('location.assign("/thank-you.html")', 'location.assign("thank-you.html")')
        t = t.replace('location.replace("/sample.html"', 'location.replace("sample.html"').replace('location.replace("/muestra.html"', 'location.replace("muestra.html"')
        t = re.sub(r'<script type="module">[\s\S]*?</script>', NOTE, t)
        t = re.sub(r'if\(sessionStorage\.\w+&&[^;]*?c\.add\("parked"\)', "", t)
        t = re.sub(r"(<body>\n)", r"\1" + BAR.replace("\\", "\\\\") + "\n", t, count=1)
        t = re.sub(r"(assets/[\w.-]+)\?v=\w+", r"\1", t)
        if f == "index.html":  # the preview gets its own name so it is easy to tell from the real site
            t = re.sub(r"<title>.*?</title>", "<title>Calles Group Site Preview</title>\n" + ABOUT, t, count=1)
        open(os.path.join(OUT, f), "w", encoding="utf-8").write(t)
        n += 1
    css = open(os.path.join(ROOT, "assets", "styles.css"), encoding="utf-8").read().replace("url(/assets/fonts/", "url(fonts/")
    open(os.path.join(OUT, "assets", "styles.css"), "w", encoding="utf-8").write(css)
    for f in ("site.js", "tools.js", "text.js"):
        shutil.copy(os.path.join(ROOT, "assets", f), os.path.join(OUT, "assets", f))
    for f in os.listdir(os.path.join(ROOT, "assets", "fonts")):
        shutil.copy(os.path.join(ROOT, "assets", "fonts", f), os.path.join(OUT, "assets", "fonts", f))
    shutil.copytree(os.path.join(ROOT, "assets", "video"), os.path.join(OUT, "assets", "video"))
    for f in ("favicon.svg", "apple-touch-icon.png", "og-image.png"):
        shutil.copy(os.path.join(ROOT, f), os.path.join(OUT, f))
    print("preview copy:", n, "pages in", OUT)


if __name__ == "__main__":
    main()
