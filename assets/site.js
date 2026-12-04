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

  // Ad landing page: the call bar at the bottom of a phone. It shows once the first button has scrolled away
  // and hides while the booking part is on screen, so it never covers the thing it points to.
  var stick = d.querySelector("[data-stick]");
  if (stick && "IntersectionObserver" in window) {
    var first = d.querySelector(".hero .btn-primary"), bookSec = d.getElementById("book"), seen = { first: true, book: false };
    stick.hidden = false;
    var sio2 = new IntersectionObserver(function (es) {
      es.forEach(function (e) { seen[e.target === first ? "first" : "book"] = e.isIntersecting; });
      stick.classList.toggle("on", !seen.first && !seen.book);
    });
    if (first) sio2.observe(first);
    if (bookSec) sio2.observe(bookSec);
  }

  // Home page: how many jobs pay for a website. The price comes from offers.json through data-price.
  var pay = d.getElementById("payback");
  if (pay) {
    var cost = +pay.dataset.price.replace(/\D/g, ""), jobs = d.getElementById("pbJobs"), ans = d.getElementById("pbA");
    [250, 500, 1000, 2500, 5000, 10000].forEach(function (v, i, all) {
      var b = d.createElement("button"); b.type = "button"; b.className = "pick"; b.setAttribute("aria-pressed", "false");
      b.textContent = "$" + v.toLocaleString("en-US") + (i === all.length - 1 ? "+" : "");
      b.addEventListener("click", function () {
        [].forEach.call(jobs.children, function (c) { c.setAttribute("aria-pressed", c === b); });
        var n = Math.ceil(cost / v), words = pay.dataset.tpl.split("%n"), b2 = d.createElement("b");
        b2.textContent = n + " " + (n === 1 ? pay.dataset.one : pay.dataset.many);
        ans.textContent = words[0].replace("%p", pay.dataset.price); ans.appendChild(b2); ans.appendChild(d.createTextNode(words[1] || ""));
      });
      jobs.appendChild(b);
    });
    pay.hidden = false;
  }

  // Intro video: a play button over the poster (the whole poster is the button). Without this script the video's own controls work.
  var vid = d.getElementById("introVid");
  if (vid) {
    var pb = d.createElement("button"); pb.type = "button"; pb.className = "vid-play"; pb.setAttribute("aria-label", "Play video");
    pb.innerHTML = '<span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15l13-7.5z" fill="currentColor"/></svg>Play video &middot; 0:40</span>';
    vid.controls = false; vid.parentNode.appendChild(pb);
    pb.addEventListener("click", function () { pb.remove(); vid.controls = true; vid.play(); vid.focus(); });
  }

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
