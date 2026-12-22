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

  // Full-height menu panel below 1100px. While it is open the page behind it is out of reach, for fingers and for the Tab key.
  var nav = d.getElementById("nav"), mb = d.getElementById("menuBtn");
  if (nav && mb) {
    var setMenu = function (open, quiet) {
      if (open === nav.classList.contains("open")) return;
      nav.classList.toggle("open", open); mb.setAttribute("aria-expanded", open);
      d.body.style.overflow = open ? "hidden" : "";
      d.querySelectorAll(".skip,.brand,.hdr-m,main,footer").forEach(function (el) { el.inert = open; });
      if (!quiet) (open ? nav.querySelector(".nav-close") : mb).focus();
    };
    mb.addEventListener("click", function (e) { e.preventDefault(); setMenu(true); });
    mb.addEventListener("keydown", function (e) { if (e.key === " ") { e.preventDefault(); setMenu(true); } });
    nav.addEventListener("click", function (e) { if (e.target.closest(".nav-close")) setMenu(false); });
    d.addEventListener("keydown", function (e) { if (e.key === "Escape") setMenu(false); });
    // Never left open behind someone: a tablet turned sideways gets the full header, and the Back button gets the page.
    var wide = matchMedia("(min-width:1100px)");
    if (wide.addEventListener) wide.addEventListener("change", function () { setMenu(false, true); });
    addEventListener("pagehide", function () { setMenu(false, true); });
  }

  // Questions open and close.
  d.querySelectorAll(".acc-btn").forEach(function (b) {
    b.addEventListener("click", function () {
      b.setAttribute("aria-expanded", b.closest(".acc-item").classList.toggle("open"));
    });
  });

  // Mark things .in once as they come on screen (the stylesheet decides what that looks like).
  // If the browser never reports back, everything is shown after a moment so nothing can stay hidden.
  var rv = d.querySelectorAll(".rv"), showAll = function () { rv.forEach(function (el) { el.classList.add("in"); }); };
  if (!reduce && "IntersectionObserver" in window) {
    var heard = false;
    var io = new IntersectionObserver(function (es) {
      heard = true;
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -8% 0px" });
    rv.forEach(function (el) { io.observe(el); });
    setTimeout(function () { if (!heard) showAll(); }, 1500);
  } else showAll();

  // Prices roll like a slot machine the first time they scroll into view. The real price never leaves the page:
  // each digit spins two full turns and lands back on itself, then the plain text is put back exactly as it was.
  // When the last digit lands, the box around the price lights up for a moment (.lit in the stylesheet).
  var TURNS = 20;
  function light(el) {
    var box = el.closest(".box,.card,.offer"); if (!box) return;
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
  var prices = d.querySelectorAll(".price,.item-p,.est-n");
  if (prices.length && !reduce && "IntersectionObserver" in window && d.body.animate) {
    var pio = new IntersectionObserver(function (es) {
      var i = 0;
      es.forEach(function (e) { if (e.isIntersecting) { pio.unobserve(e.target); reel(e.target, 120 + i++ * 110); } });
    }, { threshold: 0.9, rootMargin: "0px 0px -6% 0px" });
    prices.forEach(function (el) { pio.observe(el); });
  }

  // The story: a small phone plays search, site, call once when it comes into view. Tapping a step shows its scene again.
  // On the get found page the phone stands alone and plays the search.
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
    steps.forEach(function (li) {  // the whole step can be tapped; its heading becomes a real button for keyboards and screen readers
      var h = li.querySelector("h3"), b = d.createElement("button");
      b.type = "button"; b.textContent = h.textContent; h.textContent = ""; h.appendChild(b);
      li.addEventListener("click", function () { go(+li.dataset.s); });
    });
    if (!reduce && "IntersectionObserver" in window) {
      go(0);
      var sio = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { sio.disconnect(); go(1, true); } }, { threshold: 0.6 });
      sio.observe(story.querySelector(".story-phone"));
    } else go(1);
  }

  // The website that pulls its weight: the logo in work boots, roped to a load (tools/build.py draws it). Everything follows from q,
  // how far it has walked. At 0 it stands as the page draws it; below 0 it is still on its way there. The boot on the ground never
  // slides, the other one swings past it. lean, 0 to 1, is how hard it pulls. sway is the load rocking when it stops.
  var STRIDE = 115;
  function puller(svg, strides) {
    var all = function (c) { return svg.querySelectorAll(c); }, legs = all(".leg"), boots = all(".boot"), ropes = all(".rope"), wheels = all(".wheel"), sweat = all(".sweat"),
        win = all(".win")[0], haul = all(".haul")[0], body = all(".van-body")[0], load = all(".load")[0], hook = svg.dataset.hook.split(" ").map(Number);
    var r1 = function (n) { return Math.round(n * 10) / 10; }, pt = function (x, y) { return r1(x) + " " + r1(y); };
    var move = function (el, x, y, turn) { el.setAttribute("transform", "translate(" + pt(x, y) + ")" + (turn ? " rotate(" + r1(turn) + ")" : "")); };
    return function (q, lean, sway) {
      var n = q / STRIDE, k = Math.floor(n + 1e-6), f = Math.max(0, n - k), up = Math.sin(Math.PI * f), odd = (k + strides) & 1;
      var hx = 158 - q, hy = 234 + 3 * lean - 6 * up, tilt = -13 - 11 * lean, co = Math.cos(tilt * Math.PI / 180), si = Math.sin(tilt * Math.PI / 180);
      var on = function (x, y) { return [hx + x * co - y * si, hy + x * si + y * co]; };  // a spot on the leaning window
      for (var i = 0; i < 2; i++) {
        var swing = i ^ odd, x = hx - 38 + STRIDE * (swing ? 1 - f * f * (3 - 2 * f) : f), y = 312 - (swing ? 22 * up : 0), h = on(i ? 8 : -8, -6);
        // Two bones, 60 and 58 long, from the hip to the ankle. The knee bends forward.
        var dx = x - h[0], dy = y - h[1], len = Math.min(Math.sqrt(dx * dx + dy * dy), 117.9), a = Math.atan2(dy, dx) + Math.acos((236 + len * len) / (120 * len));
        legs[i].setAttribute("d", "M" + pt(h[0], h[1]) + "L" + pt(h[0] + 60 * Math.cos(a), h[1] + 60 * Math.sin(a)) + "L" + pt(x, y));
        move(boots[i], x, y + 3, swing ? (f < .5 ? -20 : -12) * Math.sin(2 * Math.PI * f) : 0);
      }
      move(win, hx, hy, tilt); move(haul, -q, 0);
      wheels.forEach(function (w) { w.style.transform = "rotate(" + r1(-q / 34 * 180 / Math.PI) + "deg)"; });
      if (body) body.style.transform = "rotate(" + (.5 * lean - .2 * (sway || 0)).toFixed(2) + "deg)";
      if (load) load.style.transform = "skewX(" + ((sway || 0) - 1.6 * lean).toFixed(2) + "deg)";
      var t = on(111, -21), e = [hook[0] - q, hook[1]], d2 = "M" + pt(t[0], t[1]) + "Q" + pt((t[0] + e[0]) / 2, (t[1] + e[1]) / 2 + 20 * (1 - lean)) + " " + pt(e[0], e[1]);
      ropes.forEach(function (r) { r.setAttribute("d", d2); });
      sweat.forEach(function (s, j) {  // two drops fly off the back corner with every stride
        var c = on(94, -178); move(s, c[0] + 14 + 10 * j + f * (34 + 22 * j), c[1] - 8 - 12 * j - f * (26 + 8 * j) + f * f * (52 + 10 * j), 28 + 14 * j);
        s.style.opacity = f ? r1(Math.min(1, f * 6) * (1 - f * f)) : 0;
      });
    };
  }
  // One walk: it leans in until the rope is tight, makes its pulls ([how far, how long] each), then stands up and the load settles.
  function walk(pose, from, pulls, onPull, live) {
    var t0, done = 0;
    requestAnimationFrame(function frame(t) {
      if (live && !live()) return;
      t0 = t0 || t;
      var ms = t - t0, q = from, i = 0, f, lean, sway = 0, end = false;
      if (ms < 460) { f = ms / 460; lean = 1 - Math.pow(1 - f, 3) + .07 * Math.sin(26 * f) * f * (1 - f) * 4; }
      else {
        ms -= 460;
        while (i < pulls.length && ms >= pulls[i][1]) { q += pulls[i][0]; ms -= pulls[i][1]; i++; }
        if (i < pulls.length) { f = ms / pulls[i][1]; q += pulls[i][0] * (.35 * f + .65 * f * f * (3 - 2 * f)); lean = i ? .62 + .38 * Math.sin(Math.PI * f) : 1 - .38 * f * f * f; }
        else { f = Math.min(1, ms / 700); lean = .62 * Math.pow(1 - f, 3); sway = 3.4 * Math.exp(-3.5 * f) * Math.sin(11 * f) * (1 - f); end = f === 1; }
      }
      while (onPull && done < i) onPull(++done);
      pose(q, lean, sway);
      if (!end) requestAnimationFrame(frame);
    });
  }

  // The home page: the website pulls the van in from off the screen, once a visit. The stylesheet holds it out there until this runs.
  var rig = d.querySelector(".lot-van .rig"), tug = function () {};
  if (rig) {
    var strides = +getComputedStyle(rig).getPropertyValue("--strides") || 5, draw = puller(rig, strides), calm = true;
    var pose = function (q, lean, sway) { calm = !q && !lean; draw(q, lean, sway); };
    if (!reduce && !de.classList.contains("parked") && performance.now() < 3400) {
      var plan = [], far = -strides * STRIDE;
      for (var st = 0; st < strides; st++) plan.push([STRIDE, [640, 500][st] || 380]);
      pose(far, 0);
      setTimeout(function () { walk(pose, far, plan); }, 200);
    }
    // Tapped, or a name typed and entered: one more heave on the rope.
    tug = function () { if (!reduce && calm) walk(pose, 0, []); };
    rig.parentNode.addEventListener("click", function () { tug(); });
  }

  // How many jobs pay for a website: the little website pulls its own price down the road, one pull per job, to the flag.
  // The price comes from offers.json through data-price.
  var pay = d.getElementById("payback");
  if (pay) {
    var cost = +pay.dataset.price.replace(/\D/g, ""), jobs = d.getElementById("pbJobs"), ans = d.getElementById("pbA");
    var track = pay.querySelector(".rig"), marks = pay.querySelector(".marks"), LONG = 5 * STRIDE, step = puller(track, 5), at, turn = 0;
    var put = function (q, lean, sway) { at = q; step(q, lean, sway); };
    put(-LONG, 0);
    [250, 500, 1000, 2500, 5000, 10000].forEach(function (v, i, all) {
      var b = d.createElement("button"); b.type = "button"; b.className = "pick"; b.setAttribute("aria-pressed", "false");
      b.textContent = "$" + v.toLocaleString("en-US") + (i === all.length - 1 ? "+" : "");
      b.addEventListener("click", function () {
        [].forEach.call(jobs.children, function (c) { c.setAttribute("aria-pressed", c === b); });
        var n = Math.ceil(cost / v), words = pay.dataset.tpl.split("%n"), b2 = d.createElement("b"), mine = ++turn, pulls = [], html = "";
        b2.textContent = n + " " + (n === 1 ? pay.dataset.one : pay.dataset.many);
        ans.textContent = words[0].replace("%p", pay.dataset.price); ans.appendChild(b2); ans.appendChild(d.createTextNode(words[1] || ""));
        for (var j = 1; j <= n; j++) {
          var x = 112 + LONG * j / n;
          html += '<g><path d="M' + x + ' 338v14"/><text x="' + x + '" y="396" text-anchor="middle">' + j + "</text></g>";
          pulls.push([LONG / n, 160 + 1500 / n]);
        }
        marks.innerHTML = html; track.classList.remove("paid");
        var hit = function (k) { marks.children[k - 1].setAttribute("class", "on"); if (k === n) track.classList.add("paid"); };
        var live = function () { return mine === turn; };
        if (reduce) { put(0, 0); for (j = 1; j <= n; j++) hit(j); return; }
        // Tapped again: it backs up to the start first.
        var from = at, t0;
        requestAnimationFrame(function back(t) {
          if (!live()) return;
          t0 = t0 || t; var f = from > -LONG ? Math.min(1, (t - t0) / 260) : 1;
          put(from + (-LONG - from) * f * f * (3 - 2 * f), 0);
          if (f < 1) requestAnimationFrame(back); else walk(put, -LONG, pulls, hit, live);
        });
      });
      jobs.appendChild(b);
    });
    pay.hidden = false;
  }

  // The visitor's business name. Typed once, under the van or on the sample page, it goes on the van and the phones and into
  // every text they could send Andrew, on every page they open after that. It stays in this browser (sessionStorage "cg",
  // the same note the sample page keeps). Nothing is sent.
  var note = function () { try { return JSON.parse(sessionStorage.getItem("cg") || "{}") || {}; } catch (e) { return {}; } };
  var esp = de.lang === "es", hi = esp ? "Hola Andrew, " : "Hi Andrew, ", slots = [];
  // "Hi Andrew, I want..." becomes "Hi Andrew, it's Rivera Roofing. I want..."
  var greet = function (t, s, apo) {
    if (!s || t.indexOf(hi) !== 0) return t;
    var rest = t.slice(hi.length);
    return hi + (esp ? "soy de " : "it" + apo + "s ") + s + ". " + rest.charAt(0).toUpperCase() + rest.slice(1);
  };
  // On the page a typed name gets a curly apostrophe, and "&" stays with the word after it, so a long one breaks as
  // "Garcia & Sons / Roofing". In a real text it stays as typed.
  var curl = window.cgCurl = function (s) { return s.replace(/'/g, "\u2019").replace(/(^| )(&|and|of|the|y|de|del|la|el) /gi, "$1$2\u00a0"); };
  d.querySelectorAll("[data-biz]").forEach(function (el) { var was = el.textContent; slots.push(function (s) { el.textContent = curl(s) || was; }); });
  d.querySelectorAll("[data-hello]").forEach(function (el) { var was = el.textContent; slots.push(function (s) { el.textContent = greet(was, curl(s), "\u2019"); }); });
  d.querySelectorAll('a[href^="sms:"]').forEach(function (a) {
    if (a.id === "estText" || a.closest("[data-demo-text]")) return;  // tools.js words these two itself
    var to = a.getAttribute("href").split("body="), was = decodeURIComponent(to[1] || "");
    slots.push(function (s) { a.href = to[0] + "body=" + encodeURIComponent(greet(was, s, "'")); });
  });
  var vanName = d.getElementById("vanName");
  if (vanName) {
    var you = vanName.textContent, town = vanName.nextElementSibling, NS = "http://www.w3.org/2000/svg";
    // Letter the van, always inside the side panel (480 wide) and clear of the town. Returns the size the letters came out at.
    var letter = function (lines) {
      var two = lines.length > 1, size = two ? 66 : 92;
      vanName.textContent = ""; vanName.style.fontSize = size + "px";
      lines.forEach(function (l, i) {
        var ts = d.createElementNS(NS, "tspan"); ts.setAttribute("x", 606); ts.setAttribute("y", two ? 123 + i * 67 : 168); ts.textContent = l; vanName.appendChild(ts);
      });
      if (town) town.setAttribute("y", two ? 227 : 220);
      size *= Math.min(1, 480 / Math.max.apply(null, [].map.call(vanName.children, function (ts) { return ts.getComputedTextLength() || 1; })));
      vanName.style.fontSize = size + "px"; return size;
    };
    // One line while the letters stay big. A longer name goes on two, broken where the halves come out closest.
    slots.push(function (s) {
      s = curl(s) || you;
      var w = s.split(" "), best = 1, gap = 1e9;
      if (letter([s]) > 72 || w.length < 2) return;
      for (var i = 1; i < w.length; i++) { var g = Math.abs(w.slice(0, i).join(" ").length - w.slice(i).join(" ").length); if (g < gap) { gap = g; best = i; } }
      letter([w.slice(0, best).join(" "), w.slice(best).join(" ")]);
    });
    // It has arrived: partials/head.html parks it for the rest of the visit. The home page's pull and the other pages' van count separately.
    try { sessionStorage.setItem(rig ? "cgPull" : "cgVan", "1"); } catch (e) {}
  }
  var shown = "", cgName = window.cgName = function (raw) {
    shown = String(raw || "").replace(/[<>\u0000-\u001f]/g, "").replace(/\s+/g, " ").trim().slice(0, 40);
    slots.forEach(function (f) { f(shown); });
    return shown;
  };
  var tryF = d.getElementById("tryForm"), tryIn = d.getElementById("tryBiz"), tryGo = d.getElementById("tryGo"), known = note().biz;
  if (known) cgName(known);
  if (tryF && tryIn) {
    var link = function () { if (tryGo) tryGo.hidden = !shown; };
    var body = d.querySelector(".van-body");
    tryF.hidden = false; tryIn.value = shown; link();
    tryIn.addEventListener("input", function () {
      var m = note(); m.biz = cgName(tryIn.value); link();
      try { sessionStorage.setItem("cg", JSON.stringify(m)); } catch (e) {}
      // The van dips on its springs with each letter.
      if (!reduce && body.animate) body.animate([{ transform: "none" }, { transform: "translateY(4px)" }, { transform: "none" }], { duration: 180, easing: "ease-out" });
    });
    tryF.addEventListener("submit", function (e) { e.preventDefault(); tryIn.blur(); tug(); });
  }
  // The lettering is measured again once the real typeface is in.
  if (d.fonts) d.fonts.ready.then(function () { if (shown) cgName(shown); });

  // Intro video: the button opens it in a box over the page. Phones get the vertical cut.
  var watch = d.getElementById("watch");
  if (watch && window.HTMLDialogElement) watch.addEventListener("click", function (e) {
    e.preventDefault();
    var tall = matchMedia("(max-width:759px)").matches, box = d.createElement("dialog"), v = d.createElement("video"), x = d.createElement("button");
    box.className = "vbox" + (tall ? " tall" : ""); box.setAttribute("aria-label", "Calles Group in 41 seconds");
    v.controls = true; v.playsInline = true; v.src = tall ? watch.dataset.tall : watch.getAttribute("href"); v.poster = v.src.replace(".mp4", ".jpg");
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
