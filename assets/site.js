/* Calles Group site script. Everything here is an enhancement: pages read fine without it. */
(function () {
  var d = document, de = d.documentElement;
  de.classList.add("js");
  var reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Old one-page links (/#pricing) go to the real page.
  var old = { pricing: "/pricing.html", faq: "/faq.html", contact: "/contact.html",
    "bundle-launch": "/pricing.html", "bundle-growth": "/pricing.html", "bundle-premium": "/pricing.html",
    websites: "/pricing.html", bundles: "/pricing.html", branding: "/pricing.html#branding",
    addons: "/pricing.html", care: "/care-plans.html" };
  var h = location.hash.slice(1);
  if ((location.pathname === "/" || location.pathname === "/index.html") && old[h]) { location.replace(old[h]); return; }

  // Header hairline after 8px of scroll.
  var hdr = d.querySelector(".hdr");
  if (hdr) {
    var onScroll = function () { hdr.classList.toggle("scrolled", scrollY > 8); };
    addEventListener("scroll", onScroll, { passive: true }); onScroll();
  }

  // Full-height menu panel below 1100px.
  var nav = d.getElementById("nav"), mb = d.getElementById("menuBtn");
  if (nav && mb) {
    var setMenu = function (open) {
      nav.classList.toggle("open", open); mb.setAttribute("aria-expanded", open);
      d.body.style.overflow = open ? "hidden" : "";
      if (open) { var c = nav.querySelector(".nav-close"); c && c.focus(); } else mb.focus();
    };
    mb.addEventListener("click", function (e) { e.preventDefault(); setMenu(true); });
    nav.addEventListener("click", function (e) { if (e.target.closest(".nav-close")) setMenu(false); });
    d.addEventListener("keydown", function (e) { if (e.key === "Escape" && nav.classList.contains("open")) setMenu(false); });
  }

  // Segmented switches: <div class="seg" data-switch="name"> with buttons carrying data-value.
  // Elements with data-<name>-<value> attributes swap their text; .roll wrappers animate the change.
  function rollTo(el, text) {
    if (el.textContent === text) return;
    if (reduce || !el.classList.contains("roll")) { el.textContent = text; return; }
    var cur = el.firstElementChild || el;
    var next = d.createElement("span"); next.textContent = text; next.className = "in";
    if (cur === el) { el.textContent = ""; cur = d.createElement("span"); el.appendChild(cur); }
    el.appendChild(next);
    requestAnimationFrame(function () { cur.className = "out"; next.className = ""; });
    setTimeout(function () { cur.remove(); }, 360);
  }
  function placePill(seg) {
    var pill = seg.querySelector(".seg-pill"), on = seg.querySelector("[aria-pressed=true]");
    if (!pill || !on) return;
    pill.style.width = on.offsetWidth + "px";
    pill.style.transform = "translateX(" + (on.offsetLeft - 4) + "px)";
  }
  function applySwitch(seg, b, animate) {
    var name = seg.dataset.switch, v = b.dataset.value, attr = "data-" + name + "-" + v;
    seg.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-pressed", x === b); });
    placePill(seg);
    d.querySelectorAll("[" + attr + "]").forEach(function (el) {
      var t = el.getAttribute(attr);
      animate ? rollTo(el, t) : (el.textContent = t);
    });
    d.querySelectorAll("[data-" + name + "-href-" + v + "]").forEach(function (el) { el.href = el.getAttribute("data-" + name + "-href-" + v); });
    d.querySelectorAll("[data-" + name + "-show]").forEach(function (el) { el.hidden = el.getAttribute("data-" + name + "-show") !== v; });
  }
  d.querySelectorAll(".seg").forEach(function (seg) {
    var pill = d.createElement("span"); pill.className = "seg-pill"; pill.setAttribute("aria-hidden", "true");
    seg.prepend(pill);
    // A button with data-hash="bundles" is chosen when the page opens at #bundles.
    var start = (location.hash && seg.querySelector('[data-hash="' + location.hash.slice(1) + '"]')) || seg.querySelector("[aria-pressed=true]");
    applySwitch(seg, start, false);
    seg.addEventListener("click", function (e) {
      var b = e.target.closest("button"); if (!b || b.getAttribute("aria-pressed") === "true") return;
      applySwitch(seg, b, true);
    });
  });
  // A link to #book or #details on the same page flips the matching switch.
  addEventListener("hashchange", function () {
    var b = location.hash && d.querySelector('.seg [data-hash="' + location.hash.slice(1) + '"]');
    if (b) applySwitch(b.closest(".seg"), b, true);
  });
  addEventListener("resize", function () { d.querySelectorAll(".seg").forEach(placePill); });
  if (d.fonts) d.fonts.ready.then(function () { d.querySelectorAll(".seg").forEach(placePill); });

  // Before / after slider. A real range input drives it, so keyboards and screen readers work too.
  d.querySelectorAll(".ba").forEach(function (ba) {
    var r = ba.querySelector("input");
    var set = function (v) { ba.style.setProperty("--cut", v + "%"); };
    r.addEventListener("input", function () { ba.classList.remove("nudge"); set(r.value); });
    if (reduce) return;
    // One nudge on load to show it can be dragged.
    setTimeout(function () {
      ba.classList.add("nudge"); set(38);
      setTimeout(function () { set(50); setTimeout(function () { ba.classList.remove("nudge"); }, 460); }, 460);
    }, 700);
  });

  // Accordions and See-everything expanders. Inside .open-desktop they start open on wide screens.
  var wide = matchMedia("(min-width:760px)").matches;
  d.querySelectorAll(".acc-item").forEach(function (it) {
    var b = it.querySelector(".acc-btn");
    if (wide && it.closest(".open-desktop")) { it.classList.add("open"); b.setAttribute("aria-expanded", "true"); }
    b.addEventListener("click", function () {
      var o = it.classList.toggle("open"); b.setAttribute("aria-expanded", o);
    });
  });

  // Swipe rows: dots follow the card in view; the active dot grows into a pill.
  d.querySelectorAll(".swipe").forEach(function (row) {
    var cards = [].slice.call(row.children), dots = row.nextElementSibling;
    if (!dots || !dots.classList.contains("dots")) return;
    var mark = function () {
      var best = 0, bd = 1e9, left = row.getBoundingClientRect().left;
      cards.forEach(function (c, i) { var dd = Math.abs(c.getBoundingClientRect().left - left - 16); if (dd < bd) { bd = dd; best = i; } });
      [].forEach.call(dots.children, function (x, i) { x.classList.toggle("on", i === best); });
    };
    row.addEventListener("scroll", function () { requestAnimationFrame(mark); }, { passive: true });
    row.scrollToCard = function (i) { row.scrollLeft = cards[i].offsetLeft - row.offsetLeft - 16; mark(); };
    mark();
  });

  // Mark things .in once as they enter the viewport (the stylesheet decides what that looks like). Siblings stagger by 60ms.
  // If the browser never reports back, everything is shown after a moment so nothing can stay hidden.
  var rv = d.querySelectorAll(".rv"), showAll = function () { rv.forEach(function (el) { el.classList.add("in"); }); };
  if (!reduce && "IntersectionObserver" in window) {
    var heard = false;
    var io = new IntersectionObserver(function (es) {
      heard = true;
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -8% 0px" });
    rv.forEach(function (el) {
      var p = el.parentElement, sib = p ? [].filter.call(p.children, function (c) { return c.classList.contains("rv"); }) : [];
      if (sib.length > 1) el.style.transitionDelay = (sib.indexOf(el) * 60) + "ms";
      io.observe(el);
    });
    setTimeout(function () { if (!heard) showAll(); }, 1500);
  } else showAll();

  // Prices roll like a slot machine the first time they scroll into view. The real price never leaves the page:
  // each digit spins two full turns and lands back on itself, then the plain text is put back exactly as it was.
  // When the last digit lands, the box around the price lights up for a moment (.lit in the stylesheet).
  var TURNS = 20;
  function light(el) {
    var box = el.closest(".box,.card,.total,.prows"); if (!box) return;
    box.classList.add("lit"); clearTimeout(box._lit);
    box._lit = setTimeout(function () { box.classList.remove("lit"); }, 900);
  }
  function reel(el, wait) {
    var tw = d.createTreeWalker(el, NodeFilter.SHOW_TEXT, null), nodes = [], n, strips = [], undo = [];
    while ((n = tw.nextNode())) if (/\d/.test(n.nodeValue)) nodes.push(n);
    nodes.forEach(function (tn) {
      var wrap = d.createElement("span"), sr = d.createElement("span"), vis = d.createElement("span");
      sr.className = "sr"; sr.textContent = tn.nodeValue; vis.setAttribute("aria-hidden", "true");
      tn.nodeValue.split(/(\d)/).forEach(function (part) {
        if (!part) return;
        if (!/^\d$/.test(part)) { vis.appendChild(d.createTextNode(part)); return; }
        var cell = d.createElement("span"), ghost = d.createElement("span"), strip = d.createElement("span"), html = "";
        cell.className = "reel-c"; ghost.className = "reel-g"; strip.className = "reel-s"; ghost.textContent = part;
        // Top to bottom: one digit past the target (seen only in the bounce), the target, then the turns that lead down to it.
        for (var j = -1; j <= TURNS; j++) html += "<i>" + ((+part + 30 - j) % 10) + "</i>";
        strip.innerHTML = html; cell.appendChild(ghost); cell.appendChild(strip); vis.appendChild(cell); strips.push(strip);
      });
      wrap.appendChild(sr); wrap.appendChild(vis); tn.parentNode.replaceChild(wrap, tn);
      undo.push(function () { if (wrap.parentNode) wrap.parentNode.replaceChild(tn, wrap); });
    });
    var N = TURNS + 2, done = function () { undo.forEach(function (f) { f(); }); light(el); };
    Promise.all(strips.map(function (strip, k) {
      return strip.animate([{ transform: "translateY(" + (-(N - 1) / N * 100) + "%)" }, { transform: "translateY(" + (-100 / N) + "%)" }],
        { duration: 1100 + k * 140, delay: wait, easing: "cubic-bezier(.16,.84,.3,1.07)", fill: "both" }).finished;
    })).then(done, done);
  }
  var prices = d.querySelectorAll(".item-p,.price,.prow-p,.total-n,.total-s b,.est-n");
  if (prices.length && !reduce && "IntersectionObserver" in window && d.body.animate) {
    var pio = new IntersectionObserver(function (es) {
      var i = 0;
      es.forEach(function (e) { if (e.isIntersecting) { pio.unobserve(e.target); reel(e.target, 120 + i++ * 110); } });
    }, { threshold: 0.9, rootMargin: "0px 0px -6% 0px" });
    prices.forEach(function (el) { pio.observe(el); });
  }

  // Home page story: a small phone plays search, site, call once when it comes into view. Tapping a step shows its scene again.
  // Visitors who ask for less motion get the first scene, standing still, and can still tap through.
  var story = d.getElementById("story");
  if (story) {
    var steps = [].slice.call(story.querySelectorAll(".story-steps li")), stTimer;
    var go = function (n, auto) {
      clearTimeout(stTimer); story.classList.toggle("play", !!auto); story.dataset.step = n;
      steps.forEach(function (li) {
        var on = +li.dataset.s === n; li.classList.toggle("on", on);
        if (on) li.setAttribute("aria-current", "step"); else li.removeAttribute("aria-current");
      });
      if (auto && n < steps.length) stTimer = setTimeout(function () { go(n + 1, true); }, 3000);
    };
    steps.forEach(function (li) {
      li.tabIndex = 0;
      li.addEventListener("click", function () { go(+li.dataset.s); });
      li.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); go(+li.dataset.s); } });
    });
    if (!reduce && "IntersectionObserver" in window) {
      go(0);
      var sio = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { sio.disconnect(); go(1, true); } }, { threshold: 0.6 });
      sio.observe(story.querySelector(".story-phone"));
    } else go(1);
  }

  // Home page: how many jobs pay for a website. The price comes from offers.json through data-price.
  var pay = d.getElementById("payback");
  if (pay) {
    var cost = +pay.dataset.price.replace(/\D/g, ""), jobs = d.getElementById("pbJobs"), ans = d.getElementById("pbA");
    var tally = d.createElement("div"); tally.className = "tally-w"; ans.parentNode.insertBefore(tally, ans);
    [250, 500, 1000, 2500, 5000, 10000].forEach(function (v, i, all) {
      var b = d.createElement("button"); b.type = "button"; b.className = "pick"; b.setAttribute("aria-pressed", "false");
      b.textContent = "$" + v.toLocaleString("en-US") + (i === all.length - 1 ? "+" : "");
      b.addEventListener("click", function () {
        [].forEach.call(jobs.children, function (c) { c.setAttribute("aria-pressed", c === b); });
        var n = Math.ceil(cost / v), words = pay.dataset.tpl.split("%n"), b2 = d.createElement("b");
        b2.textContent = n + " " + (n === 1 ? pay.dataset.one : pay.dataset.many);
        ans.textContent = words[0].replace("%p", pay.dataset.price); ans.appendChild(b2); ans.appendChild(d.createTextNode(words[1] || ""));
        // The same number in tally marks, five to a bundle.
        var marks = "";
        for (var m = 0; m < n; m++) { var bx = Math.floor(m / 5) * 78, k = m % 5; marks += '<path style="--i:' + m + '" d="' + (k < 4 ? "M" + (bx + 6 + k * 14) + " 3l-2 34" : "M" + (bx - 4) + " 31L" + (bx + 58) + " 9") + '"/>'; }
        tally.innerHTML = '<svg class="tally" viewBox="-6 0 150 40" aria-hidden="true">' + marks + "</svg>";
      });
      jobs.appendChild(b);
    });
    pay.hidden = false;
  }

  // Home page: the visitor's business name. It goes on the van, the phones, the typed text message and the sample page.
  // It stays in this browser (sessionStorage "cg", the same note the sample page keeps). Nothing is sent.
  var tryF = d.getElementById("tryForm"), tryIn = d.getElementById("tryBiz");
  if (tryF && tryIn) {
    var vanName = d.getElementById("vanName"), you = vanName.textContent, esp = de.lang === "es", go2 = d.getElementById("tryGo");
    var hello = d.querySelector("[data-hello]"), helloWas = hello ? hello.textContent : "", NS = "http://www.w3.org/2000/svg";
    var memo = {}; try { memo = JSON.parse(sessionStorage.getItem("cg") || "{}") || {}; } catch (e) {}
    // Letter the van: one line if it fits, two if the name is long, always inside the side panel.
    var letter = function (s) {
      var w = s.split(" "), lines = [s];
      if (s.length > 13 && w.length > 1) {
        var best = 1, gap = 1e9;
        for (var i = 1; i < w.length; i++) { var g = Math.abs(w.slice(0, i).join(" ").length - w.slice(i).join(" ").length); if (g < gap) { gap = g; best = i; } }
        lines = [w.slice(0, best).join(" "), w.slice(best).join(" ")];
      }
      var size = lines.length > 1 ? 74 : 92;
      vanName.textContent = "";
      lines.forEach(function (l, i) {
        var ts = d.createElementNS(NS, "tspan"); ts.setAttribute("x", 606); ts.setAttribute("y", lines.length > 1 ? 124 + i * 66 : 168); ts.textContent = l; vanName.appendChild(ts);
      });
      vanName.style.fontSize = size + "px";
      var wide = Math.max.apply(null, [].map.call(vanName.children, function (ts) { return ts.getComputedTextLength(); }));
      if (wide > 480) vanName.style.fontSize = size * 480 / wide + "px";
    };
    var setBiz = function (raw) {
      var s = raw.replace(/[<>\u0000-\u001f]/g, "").replace(/\s+/g, " ").trim().slice(0, 40);
      letter(s || you);
      d.querySelectorAll("[data-biz]").forEach(function (el) { el.textContent = s || you; });
      go2.hidden = !s;
      var text = s ? helloWas.replace(esp ? "Hola Andrew, " : "Hi Andrew, ", esp ? "Hola Andrew, soy de " + s + ". " : "Hi Andrew, it’s " + s + ". ").replace(". quiero", ". Quiero") : helloWas;
      if (hello) hello.textContent = text;
      d.querySelectorAll('a[href^="sms:"]').forEach(function (a) { a.href = a.getAttribute("href").split("body=")[0] + "body=" + encodeURIComponent(text); });
      memo.biz = s; try { sessionStorage.setItem("cg", JSON.stringify(memo)); } catch (e) {}
    };
    tryF.hidden = false;
    if (memo.biz) { tryIn.value = memo.biz; setBiz(memo.biz); }
    if (d.fonts) d.fonts.ready.then(function () { if (tryIn.value) setBiz(tryIn.value); });
    var bodyEl = d.querySelector(".van-body");
    tryIn.addEventListener("input", function () {
      setBiz(tryIn.value);
      // The van dips on its springs with each letter.
      if (!reduce && bodyEl.animate) bodyEl.animate([{ transform: "none" }, { transform: "translateY(4px)" }, { transform: "none" }], { duration: 180, easing: "ease-out" });
    });
    tryF.addEventListener("submit", function (e) { e.preventDefault(); tryIn.blur(); });
  }

  // Intro video: the button opens it in a box over the page. Phones get the vertical cut.
  var watch = d.getElementById("watch");
  if (watch && window.HTMLDialogElement) watch.addEventListener("click", function (e) {
    e.preventDefault();
    var tall = matchMedia("(max-width:759px)").matches, box = d.createElement("dialog"), v = d.createElement("video"), x = d.createElement("button");
    box.className = "vbox" + (tall ? " tall" : ""); box.setAttribute("aria-label", "Calles Group in 41 seconds");
    v.controls = true; v.playsInline = true; v.src = tall ? watch.dataset.tall : watch.getAttribute("href");
    x.type = "button"; x.className = "btn btn-ghost btn-sm"; x.textContent = "Close";
    box.appendChild(v); box.appendChild(x); d.body.appendChild(box);
    x.addEventListener("click", function () { box.close(); });
    box.addEventListener("click", function (ev) { if (ev.target === box) box.close(); });
    box.addEventListener("close", function () { v.pause(); box.remove(); watch.focus(); });
    box.showModal(); var p = v.play(); if (p) p.catch(function () {});
  });

  // Google Ads conversions. Only runs when data/offers.json has a Google tag (tools/build.py then sets window.CG_ADS).
  // book: a tap on a "text Andrew" link, or the quote form sent (counted once on the thank-you page it lands on).
  // call: a tap on the phone number. Without its own label it counts as a booked call.
  var ads = window.CG_ADS;
  if (ads && window.gtag) {
    // A value with a slash is an older "AW-123/AbCd" label; anything else is the event's own name.
    var conv = function (k) {
      var v = ads[k]; if (!v) return;
      if (v.indexOf("/") > 0) {
        var o = { send_to: v, transport_type: "beacon" };
        if (ads.currency) { o.value = ads.value; o.currency = ads.currency; }
        window.gtag("event", "conversion", o);
      }
      else window.gtag("event", v, { transport_type: "beacon" });
    };
    d.addEventListener("click", function (e) {
      var a = e.target.closest ? e.target.closest("a[href]") : null, h = a ? a.getAttribute("href") : "";
      if (h.indexOf("sms:") === 0) conv("book"); else if (h.indexOf("tel:") === 0) conv(ads.call ? "call" : "book");
    });
    try { if (/thank-you/.test(location.pathname) && sessionStorage.getItem("cgLead")) { sessionStorage.removeItem("cgLead"); conv("book"); } } catch (e) {}
  }

  de.classList.add("ready");
  var yr = d.getElementById("yr"); if (yr) yr.textContent = new Date().getFullYear();
})();
