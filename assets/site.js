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

  // One thing moves at a time: what is given to afterTow() waits until the headline's tow (below) is over and calls rest().
  var waiting = [], afterTow = function (f) { if (de.classList.contains("towing")) waiting.push(f); else f(); };
  var rest = function () { waiting.splice(0).forEach(function (f) { f(); }); };

  // The story: a small phone plays search, site, call once when it comes into view. Tapping a step shows its scene again.
  // On the get found page the phone stands alone and plays the search.
  // Visitors who ask for less motion get the first scene, standing still, and can still tap through.
  var story = d.getElementById("story"), replay = function () {};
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
      var sio = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { sio.disconnect(); afterTow(function () { go(1, true); }); } }, { threshold: 0.6 });
      sio.observe(story.querySelector(".story-phone"));
      replay = function () { go(1, true); };
    } else go(1);
  }

  // ---------- The tow ----------
  // The logo hauls something very heavy on a rope: the last word of the headline (home pages, thank-you page) and the price in
  // "What's one job worth to you?". The letters are linked like train cars. The rope pulls the first one and each pulls the next, so
  // they stretch apart, lean back, and bunch up again. x is how far each letter still has to go, p the same for the logo, tilt how hard
  // it leans into the rope, slack how much rope there is to take up. Every distance follows from the type size, so it moves alike at any width.
  function easeInOut(e) { return e < .5 ? 2 * e * e : 1 - 2 * (1 - e) * (1 - e); }
  function hauler(count, size, slack, paint) {
    var U = size / 122, x = [], v = [], lean = [], lv = [], p = 0, tilt = 0, tv = 0, plan = null, t = 0, last = 0, id = 0, i;
    for (i = 0; i < count; i++) x[i] = v[i] = lean[i] = lv[i] = 0;
    function place(far, ahead) {  // everything stands still, this far from the end
      cancelAnimationFrame(id); id = 0; plan = null; p = ahead; tilt = tv = 0;
      for (i = 0; i < count; i++) { x[i] = far; v[i] = lean[i] = lv[i] = 0; }
      paint(x, lean, p, 0, true);
    }
    function run() { if (!id) { last = performance.now(); id = requestAnimationFrame(step); } }
    function step(now) {
      var dt = Math.min(34, Math.max(1, now - last)) / 1000, h = dt / 6, want = 0, busy, k, f, n, was, a, F;
      last = now; t += dt;
      if (plan) {  // it leans in until the rope is tight, then lunges, sets itself, and lunges again
        k = Math.min(plan.pulls - 1, Math.floor((t - .42) / plan.beat)); f = (t - .42) / plan.beat - k;
        if (k < 0) { want = 15 * Math.min(1, t / .18); p = plan.from - 2.2 * U * Math.sin(Math.min(1, t / .42) * 3 * Math.PI); }
        else { want = f < .62 ? 17 : 4; p = plan.from * (1 - (k + easeInOut(Math.min(1, f / .62))) / plan.pulls); }
        if (k + (f > .6) > plan.done) {
          plan.each(++plan.done);
          if (plan.done === plan.pulls) { n = plan.then; plan = null; p = 0; n(tilt); }  // there: it lets go, and what is behind it slides home
        }
      }
      tv += ((want - tilt) * 520 - tv * 30) * dt; tilt += tv * dt; busy = !!plan || Math.abs(tilt) > .05 || Math.abs(tv) > 1;
      for (n = 0; n < 6; n++) {
        a = [];
        for (i = 0; i < count; i++) a[i] = plan ? 0 : -95 * x[i] - 16 * v[i];
        if (plan && x[0] - p > slack) a[0] = -2600 * (x[0] - p - slack) - 34 * v[0];
        for (i = 0; i < count - 1; i++) { F = 1500 * (x[i + 1] - x[i]) + 34 * (v[i + 1] - v[i]); a[i] += F; a[i + 1] -= F; }
        for (i = 0; i < count; i++) {
          was = v[i]; v[i] += a[i] * h;
          if (plan) v[i] = Math.abs(v[i]) < 1700 * U * h ? 0 : v[i] - (v[i] > 0 ? 1700 : -1700) * U * h;  // the ground holds it back
          x[i] += v[i] * h; lv[i] += (was - v[i]) * .42 / U; lv[i] -= (430 * lean[i] + 19 * lv[i]) * h;
          lean[i] = Math.max(-13, Math.min(13, lean[i] + lv[i] * h));
        }
      }
      for (i = 0; i < count; i++) if (Math.abs(x[i]) > .12 || Math.abs(v[i]) > 2 || Math.abs(lean[i]) > .06 || Math.abs(lv[i]) > 1.5) busy = true;
      id = 0;
      if (!busy) return place(0, 0);
      paint(x, lean, p, tilt); id = requestAnimationFrame(step);
    }
    return {
      place: place, busy: function () { return !!id; }, bump: function (n, speed) { v[n] += speed * U; run(); },
      go: function (o) { plan = { from: p, pulls: o.pulls, beat: o.beat, done: 0, each: o.each || function () {}, then: o.then || function () {} }; t = 0; run(); },
      back: function (far, then) {  // backs up to the start line first
        var x0 = x.slice(), p0 = p, t0 = performance.now(), mine; cancelAnimationFrame(id);
        if (p0 === far) { place(far, far); return then(); }
        id = mine = requestAnimationFrame(function f(now) {
          if (id !== mine) return;
          var e = Math.min(1, Math.max(0, now - t0) / 260); e = e * e * (3 - 2 * e);
          if (e === 1) { place(far, far); return then(); }
          paint(x0.map(function (n) { return n + (far - n) * e; }), lean.map(function () { return 0; }), p0 + (far - p0) * e, 0); id = mine = requestAnimationFrame(f);
        });
      }
    };
  }
  // Where the logo stands: on its front corner (x, y), leaning, facing left. Gives its middle, its angle and where the rope is tied.
  function stand(x, y, w, h, tilt) {
    var r = -tilt * Math.PI / 180, c = Math.cos(r), n = Math.sin(r);
    return { x: x + w / 2 * c + h / 2 * n, y: y + w / 2 * n - h / 2 * c, a: -tilt, rope: [x + w * .97 * c + h * .4 * n, y + w * .97 * n - h * .4 * c] };
  }
  // A rope from a to b. While it is slack it hangs in a curve.
  function ropeLine(a, b, len, bow) {
    var dx = b[0] - a[0], dy = b[1] - a[1], sag = bow || Math.sqrt(Math.max(0, len * len - dx * dx - dy * dy)) / 2, f = function (n) { return n.toFixed(1); };
    return "M" + f(a[0]) + " " + f(a[1]) + "Q" + f((a[0] + b[0]) / 2) + " " + f((a[1] + b[1]) / 2 + sag) + " " + f(b[0]) + " " + f(b[1]);
  }

  // The headline: once a visit the logo leaves its place in the header, hauls the last word in from off the screen, and hops back.
  // The rope it lets go of becomes the line under "pull". The stylesheet holds the word off the screen until this runs.
  // Tapped, a letter gets a shove: it bumps the others and they settle again.
  var tow = d.querySelector(".tow"), mark = d.querySelector(".hdr .brand-m");
  if (tow && mark) {
    var h1 = tow.querySelector("h1"), word = tow.querySelector(".tow-w"), under = tow.querySelector(".tow-a em i"), letters = [], team, m, act;
    h1.setAttribute("aria-label", h1.textContent.replace(/\s+/g, " ").trim());
    letters = word.textContent.split("").map(function (ch) { var i = d.createElement("i"); i.textContent = ch; return i; });
    word.textContent = ""; letters.forEach(function (i) { word.appendChild(i); });
    // Everything is measured from the top left corner of the opening.
    var measure = function () {
      letters.forEach(function (i) { i.style.transform = ""; });
      var o = tow.getBoundingClientRect(), fs = parseFloat(getComputedStyle(word).fontSize), h = fs * .496, w = h * 56 / 48;
      m = { fs: fs, x: letters[0].getBoundingClientRect().left - o.left, y: tow.querySelector(".road").getBoundingClientRect().top - o.top - fs * .034, w: w, h: h, slack: fs * .29 + w, far: o.right };
      m.far += fs * .02 - m.x - o.left;
      team = hauler(letters.length, fs, m.slack, function (x, lean, p, tilt, still) {
        letters.forEach(function (i, n) { i.style.transform = x[n] || lean[n] ? "translate3d(" + x[n].toFixed(2) + "px,0,0) skewX(" + (-lean[n]).toFixed(2) + "deg)" : ""; });
        tow.classList.toggle("moving", !still);
        if (!act || act.left) return;
        var s = stand(m.x + fs * .02 + p, m.y, w, h, tilt);
        act.end = [m.x + x[0] + fs * .1 + Math.tan(lean[0] * Math.PI / 180) * fs * .36, m.y - fs * .36]; act.tie = s.rope;
        act.pose(s.x, s.y, s.a, 1, 1); act.rope(ropeLine(s.rope, act.end, fs * .37 + w * .03), fs * .042, fs * .045);
      });
    };
    // Two copies of the logo, one over the yellow and one over the header, each cut off where its background ends: it turns
    // from graphite to bone right on the edge.
    var cast = function () {
      var stage = [tow, hdr].map(function (host) {
        var box = d.createElement("div"), logo = mark.cloneNode(true);
        box.className = "fly"; box.setAttribute("aria-hidden", "true"); logo.setAttribute("class", "fly-m"); logo.setAttribute("viewBox", "4 8 56 48");
        logo.style.width = m.w + "px"; logo.style.height = m.h + "px"; box.appendChild(logo); host.appendChild(box); return logo;
      });
      stage[0].insertAdjacentHTML("beforebegin", '<svg class="fly-r"><path class="rope o"/><path class="rope"/></svg>');
      var ropes = [].slice.call(stage[0].previousSibling.children);
      act = { rope: function (path, thick, edge, cap) {
        ropes.forEach(function (r, i) { r.setAttribute("d", path); r.style.strokeWidth = thick + (i ? 0 : edge); r.style.strokeLinecap = cap || "round"; });
      }, pose: function (x, y, a, sx, sy) {
        var o = tow.getBoundingClientRect(), q = hdr.getBoundingClientRect(), t = "rotate(" + a + "deg) scale(" + sx + "," + sy + ") translate(-50%,-50%)";
        stage[0].style.transform = "translate(" + x + "px," + y + "px) " + t; stage[1].style.transform = "translate(" + (x + o.left - q.left) + "px," + (y + o.top - q.top) + "px) " + t;
      }, off: function () { stage.forEach(function (l) { l.parentNode.remove(); }); act = null; de.classList.remove("towing", "hop", "tied"); } };
      de.classList.add("towing");
    };
    var leap = function (tilt) {  // it crouches, flips up into the header and lands in its place, while the rope flies up to the headline
      var t0 = performance.now(), me = act, x0 = m.x + m.fs * .02 + m.w / 2, y0 = m.y - m.h * .4; me.left = true;
      requestAnimationFrame(function f(now) {
        if (act !== me) return;
        var s = Math.max(0, now - t0) / 1000, o = tow.getBoundingClientRect(), e, g, k, b, q;
        if (s < .085) { e = Math.sin(s / .085 * Math.PI / 2); g = 1 - .2 * e; me.pose(x0, m.y - m.h / 2 * g, -tilt * (1 - e), 1 + .1 * e, g); }
        else if (s < .545) {
          de.classList.add("hop"); e = (s - .085) / .46; g = 1 - (1 - e) * (1 - e); b = mark.getBoundingClientRect(); k = 1 + (b.width * .875 / m.w - 1) * Math.pow(e, .8);
          me.pose(x0 + (b.left + b.width / 2 - o.left - x0) * g, y0 + (b.top + b.height / 2 - o.top - y0) * g, -360 * easeInOut(e), k, k * (1.12 - .12 * e));
        }
        else { me.off(); rest(); if (mark.animate) mark.animate([{ transform: "scale(1.22,.82)" }, { transform: "scale(.94,1.08)" }, { transform: "none" }], { duration: 260, easing: "ease-out" }); return; }
        q = Math.min(1, s / (under ? .44 : .16)); e = 1 - Math.pow(1 - q, 3);
        if (q === 1) { de.classList.add("tied"); me.rope("", 0, 0); }
        else {
          b = under ? under.getBoundingClientRect() : 0; g = b ? [b.left - o.left, b.top + b.height / 2 - o.top, b.right - o.left] : [me.tie[0], me.tie[1], me.tie[0]];
          k = [me.tie[0] + (g[0] - me.tie[0]) * e, me.tie[1] + (g[1] - me.tie[1]) * e]; b = [me.end[0] + (g[2] - me.end[0]) * e, me.end[1] + (g[1] - me.end[1]) * e];
          g = Math.sin(q * Math.PI * 2.5) * (1 - q) * m.fs * .44; if (g < 0) g *= .2;  // it swings down freely, but hardly up, where the word is
          me.rope(ropeLine(k, b, 0, g), m.fs * .042 + ((under ? under.offsetHeight : 0) - m.fs * .042) * e, m.fs * .045 * (1 - e), under && q > .8 && "butt");
        }
        requestAnimationFrame(f);
      });
    };
    var finish = function () { if (act) act.off(); team.place(0, 0); };
    de.classList.add("ready");
    if (!reduce && !de.classList.contains("parked") && performance.now() < 3400) {
      try { if (tow.dataset.once) sessionStorage.setItem(tow.dataset.once, "1"); } catch (e) {}  // partials/head.html parks it for the rest of the visit
      measure(); cast(); team.place(m.far, m.far - m.slack);
      var big = innerWidth, pull = function () {
        if (!pull) return; pull = null; finish(); measure(); cast(); team.place(m.far, m.far - m.slack);
        team.go({ pulls: innerWidth < 760 ? 4 : 5, beat: innerWidth < 760 ? .46 : .5, then: leap });
      };
      addEventListener("resize", function () {  // a phone's address bar comes and goes: that one changes nothing here
        if (innerWidth === big && big < 760) return;
        big = innerWidth; if (team.busy() || act) finish(); rest();
      });
      // The letters are measured in their own typeface. It is preloaded, so this is right away.
      if (d.fonts && d.fonts.load) d.fonts.load('800 40px "Big Shoulders"').then(function () { setTimeout(function () { if (pull) pull(); }, 120); }, function () {});
      setTimeout(function () { if (pull) pull(); }, 1200);
    }
    word.addEventListener("click", function (e) {
      var i = letters.indexOf(e.target), b; if (i < 0 || reduce || act) return;
      if (!team || !team.busy()) measure();
      b = e.target.getBoundingClientRect(); team.bump(i, e.clientX < b.left + b.width / 2 ? 620 : -620);
    });
  }

  // How many jobs pay for a website: the logo hauls its price tag down the road to the flag, one heave per job (tools/build.py draws it).
  // It is the headline's tow turned around, so it moves the way you read. The price comes from offers.json through data-price.
  var pay = d.getElementById("payback");
  if (pay) {
    var cost = +pay.dataset.price.replace(/\D/g, ""), jobs = d.getElementById("pbJobs"), ans = d.getElementById("pbA"), scene = pay.querySelector(".haul");
    var bit = function (c) { return scene.querySelector(c); }, marks = bit(".marks"), tagEl = bit(".ptag"), mover = bit(".mover"), cords = scene.querySelectorAll(".rope"), WAY = 320;
    var haul = hauler(1, 170, 0, function (x, lean, p, tilt) {
      var s = stand(p - 832, 250, 112, 96, tilt), left = 324 - x[0], up = Math.max(0, lean[0]) * .3, r = up * Math.PI / 180;  // a hard pull lifts the front of the tag
      tagEl.setAttribute("transform", "translate(" + left.toFixed(1) + " 132) rotate(" + (-up).toFixed(2) + " 0 118)");
      mover.setAttribute("transform", "translate(" + (-s.x).toFixed(1) + " " + s.y.toFixed(1) + ") rotate(" + (-s.a).toFixed(2) + ")");
      var line = ropeLine([-s.rope[0], s.rope[1]], [left + 318 * Math.cos(r) - 59 * Math.sin(r), 250 - 318 * Math.sin(r) - 59 * Math.cos(r)], 90);
      [].forEach.call(cords, function (c) { c.setAttribute("d", line); });
    });
    haul.place(WAY, WAY);
    [250, 500, 1000, 2500, 5000, 10000].forEach(function (v, i, all) {
      var b = d.createElement("button"); b.type = "button"; b.className = "pick"; b.setAttribute("aria-pressed", "false");
      b.textContent = "$" + v.toLocaleString("en-US") + (i === all.length - 1 ? "+" : "");
      b.addEventListener("click", function () {
        [].forEach.call(jobs.children, function (c) { c.setAttribute("aria-pressed", c === b); });
        var n = Math.ceil(cost / v), words = pay.dataset.tpl.split("%n"), b2 = d.createElement("b"), html = "", j, x;
        b2.textContent = n + " " + (n === 1 ? pay.dataset.one : pay.dataset.many);
        ans.textContent = words[0].replace("%p", pay.dataset.price); ans.appendChild(b2); ans.appendChild(d.createTextNode(words[1] || ""));
        for (j = 1; j <= n; j++) {
          x = (842 - WAY + WAY * j / n).toFixed(1);
          html += '<g><path d="M' + x + ' 250v11"/><text x="' + x + '" y="305" text-anchor="middle">' + j + "</text></g>";
        }
        marks.innerHTML = html; scene.classList.remove("paid");
        var hit = function (k) { marks.children[k - 1].setAttribute("class", "on"); if (k === n) scene.classList.add("paid"); };
        if (reduce) { haul.place(0, 0); for (j = 1; j <= n; j++) hit(j); return; }
        haul.back(WAY, function () { haul.go({ pulls: n, beat: .44 + .36 / n, each: hit }); });
      });
      jobs.appendChild(b);
    });
    pay.hidden = false;
  }

  // The visitor's business name. Typed once, on the home page, under a van or on the sample page, it goes on the vans and the phones and into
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
    // It has arrived: partials/head.html parks it for the rest of the visit.
    try { sessionStorage.setItem("cgVan", "1"); } catch (e) {}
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
      if (!reduce && body && body.animate) body.animate([{ transform: "none" }, { transform: "translateY(4px)" }, { transform: "none" }], { duration: 180, easing: "ease-out" });
    });
    // On the home pages the field sits under the story's phone: name typed, the story plays again with it.
    if (tryF.closest(".story")) tryIn.addEventListener("change", function () { if (shown) replay(); });
    tryF.addEventListener("submit", function (e) { e.preventDefault(); tryIn.blur(); });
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

  // "Text Andrew" with a mouse. A text link opens Messages on a Mac and does nothing on most other computers, so there it opens a box with a
  // code for the phone's camera and the same words already typed. The box is in assets/text.js, fetched the first time someone points at a
  // text link. Fingers never get it, and if it can't load the link does what it always did.
  var tpl = d.getElementById("textbox"), mouse = matchMedia("(hover:hover) and (pointer:fine)"), clicked = null;
  if (tpl && window.HTMLDialogElement) {
    var textLink = function (e) { return mouse.matches && e.target.closest ? e.target.closest('a[href^="sms:"]') : null; };
    var getBox = function (e) {
      if (!tpl || !textLink(e)) return;
      var s = d.createElement("script"); s.src = tpl.dataset.src; tpl = null;
      s.onload = function () { if (clicked) window.cgText(clicked); clicked = null; };
      s.onerror = function () { mouse = {}; if (clicked) location.href = clicked.href; };
      d.head.appendChild(s);
    };
    d.addEventListener("pointerover", getBox); d.addEventListener("focusin", getBox);
    d.addEventListener("click", function (e) {
      var a = textLink(e); if (!a) return;
      e.preventDefault(); getBox(e);
      if (window.cgText) window.cgText(a); else clicked = a;
    });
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
