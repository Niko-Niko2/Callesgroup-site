/* "Text Andrew" on a computer: a box with a code to scan. assets/site.js fetches this file the first time someone points at a text link
   with a mouse, so phones and tablets never load it. The words live in partials/textbox.html and STR in tools/build.py.

   The code holds the text message itself (SMSTO:number:message, which both iPhone and Android cameras read), so the phone opens a text to
   Andrew with the words the link would have typed. It is drawn right here in the browser. Nothing is sent anywhere. */
(function () {
  var d = document;

  // ---------- The code: a QR code, byte mode, level Q ----------
  // Level Q still reads with a quarter of it covered, which leaves room for the logo in the middle.
  // For sizes 1 to 24, from the standard's table: check bytes in each block, and how many blocks.
  var CHECK = [13, 22, 18, 26, 18, 24, 18, 22, 20, 24, 28, 26, 24, 20, 30, 24, 28, 28, 26, 30, 28, 30, 30, 30],
    BLOCKS = [1, 1, 2, 2, 4, 4, 6, 6, 8, 8, 8, 10, 12, 16, 12, 17, 16, 18, 21, 20, 23, 23, 25, 27];

  // Bytes that fit in a code of size v, check bytes included, and without them.
  function all(v) {
    var n = (16 * v + 128) * v + 64, a = v > 1 ? Math.floor(v / 7) + 2 : 0;
    if (a) n -= (25 * a - 10) * a - 55;
    return (v > 6 ? n - 36 : n) >> 3;
  }
  function room(v) { return all(v) - CHECK[v - 1] * BLOCKS[v - 1]; }

  // Arithmetic in the code's own number system (256 values, polynomial 285), for the check bytes.
  var EXP = [], LOG = [];
  for (var e = 0, x = 1; e < 255; e++) { EXP[e] = x; LOG[x] = e; x = x << 1 ^ (x > 127 ? 285 : 0); }
  function mul(a, b) { return a && b ? EXP[(LOG[a] + LOG[b]) % 255] : 0; }
  function divisor(n) {
    var g = [1];
    for (var i = 0; i < n; i++) {
      var h = g.concat(0);
      g.forEach(function (c, j) { h[j + 1] ^= mul(c, EXP[i]); });
      g = h;
    }
    return g;
  }
  function checks(data, g) {
    var r = data.concat(g.slice(1).map(function () { return 0; }));
    data.forEach(function (_, i) { var f = r[i]; g.forEach(function (c, j) { r[i + j] ^= mul(c, f); }); });
    return r.slice(data.length);
  }

  // The message as one long run of bytes: what it is, how long, the text, filler, then the check bytes, dealt out block by block.
  function pack(bytes, v) {
    var n = bytes.length, half = [4].concat(v > 9 ? [n >> 12, n >> 8 & 15] : [], n >> 4 & 15, n & 15), data = [], i;
    bytes.forEach(function (b) { half.push(b >> 4, b & 15); });
    half.push(0);
    for (i = 0; i < half.length; i += 2) data.push(half[i] << 4 | half[i + 1]);
    for (i = 0; data.length < room(v); i++) data.push(i % 2 ? 17 : 236);
    var count = BLOCKS[v - 1], check = CHECK[v - 1], each = Math.floor(all(v) / count) - check, small = count - all(v) % count,
      g = divisor(check), blocks = [], tails = [], out = [], at = 0;
    for (i = 0; i < count; i++) {
      var b = data.slice(at, at += each + (i < small ? 0 : 1));
      blocks.push(b); tails.push(checks(b, g));
    }
    for (i = 0; i <= each; i++) blocks.forEach(function (b) { if (i < b.length) out.push(b[i]); });
    for (i = 0; i < check; i++) tails.forEach(function (t) { out.push(t[i]); });
    return out;
  }

  var MASKS = [
    function (x, y) { return (x + y) % 2; }, function (x, y) { return y % 2; }, function (x) { return x % 3; }, function (x, y) { return (x + y) % 3; },
    function (x, y) { return (Math.floor(x / 3) + Math.floor(y / 2)) % 2; }, function (x, y) { return x * y % 2 + x * y % 3; },
    function (x, y) { return (x * y % 2 + x * y % 3) % 2; }, function (x, y) { return ((x + y) % 2 + x * y % 3) % 2; }];

  // How hard a finished code is to read: long runs, solid squares, shapes that look like a corner, too dark or too light.
  function bother(m) {
    var n = m.length, score = 0, dark = 0;
    var lines = m.map(function (r) { return r.join(""); }).concat(m.map(function (_, i) { return m.map(function (r) { return r[i]; }).join(""); }));
    lines.forEach(function (l) {
      (l.match(/0{5,}|1{5,}/g) || []).forEach(function (run) { score += run.length - 2; });
      score += 40 * ((l.match(/(?=10111010000)/g) || []).length + (l.match(/(?=00001011101)/g) || []).length);
    });
    for (var y = 0; y < n; y++) for (var x = 0; x < n; x++) {
      dark += m[y][x];
      if (y && x && m[y][x] === m[y - 1][x] && m[y][x] === m[y][x - 1] && m[y][x] === m[y - 1][x - 1]) score += 3;
    }
    return score + 10 * Math.floor(Math.abs(dark / (n * n) - .5) * 20);
  }

  // The finished code, as rows of 0 and 1, in the smallest size that holds the text.
  function code(text) {
    var bytes = unescape(encodeURIComponent(text)).split("").map(function (c) { return c.charCodeAt(0); }), v = 1, i, j;
    while (v < CHECK.length && room(v) < bytes.length + (v > 9 ? 3 : 2)) v++;
    var n = 17 + 4 * v, m = [];
    for (i = 0; i < n; i++) m.push([]);
    var ring = function (cx, cy, r, light) {  // a square target: dark rings around a dark middle
      for (var dy = -r; dy <= r; dy++) for (var dx = -r; dx <= r; dx++) {
        var far = Math.max(Math.abs(dx), Math.abs(dy));
        if (m[cy + dy] && cx + dx >= 0 && cx + dx < n) m[cy + dy][cx + dx] = light.indexOf(far) < 0 ? 1 : 0;
      }
    };
    for (i = 0; i < n; i++) m[6][i] = m[i][6] = 1 - i % 2;
    ring(3, 3, 4, [2, 4]); ring(n - 4, 3, 4, [2, 4]); ring(3, n - 4, 4, [2, 4]);
    if (v > 1) {
      var a = Math.floor(v / 7) + 2, step = Math.ceil((n - 13) / (2 * a - 2)) * 2, spots = [6];
      for (i = a - 2; i >= 0; i--) spots.push(n - 7 - i * step);
      spots.forEach(function (cy, p) {
        spots.forEach(function (cx, q) { if (!(p === 0 && (q === 0 || q === a - 1) || q === 0 && p === a - 1)) ring(cx, cy, 2, [1]); });
      });
    }
    // Which level and mask it uses, written twice, and from size 7 up the size as well.
    var label = function (mask) {
      var id = 3 << 3 | mask, r = id;
      for (var k = 0; k < 10; k++) r = r << 1 ^ (r >> 9) * 1335;
      r = (id << 10 | r) ^ 21522;
      for (k = 0; k < 15; k++) {
        var on = r >> k & 1;
        if (k < 8) { m[8][n - 1 - k] = on; m[k < 6 ? k : k + 1][8] = on; }
        else { m[n - 15 + k][8] = on; m[8][k < 9 ? 7 : 14 - k] = on; }
      }
      m[n - 8][8] = 1;
    };
    label(0);
    if (v > 6) {
      var r = v;
      for (i = 0; i < 12; i++) r = r << 1 ^ (r >> 11) * 7973;
      r = v << 12 | r;
      for (i = 0; i < 18; i++) m[Math.floor(i / 3)][n - 11 + i % 3] = m[n - 11 + i % 3][Math.floor(i / 3)] = r >> i & 1;
    }
    // The bytes go in from the bottom right, two columns at a time, up and down, around everything placed above.
    var data = pack(bytes, v), cells = [], up = true;
    for (var right = n - 1; right > 0; right -= 2, up = !up) {
      if (right === 6) right = 5;
      for (i = 0; i < n; i++) for (j = 0; j < 2; j++) {
        var cy = up ? n - 1 - i : i, cx = right - j;
        if (m[cy][cx] === undefined) { cells.push([cx, cy, data[cells.length >> 3] >> 7 - cells.length % 8 & 1]); m[cy][cx] = 0; }
      }
    }
    var wear = function (k) { label(k); cells.forEach(function (c) { m[c[1]][c[0]] = c[2] ^ (MASKS[k](c[0], c[1]) ? 0 : 1); }); };
    // Eight patterns can be laid over the bytes. The one that comes out easiest to read stays.
    var best, least = 1e9;
    for (i = 0; i < 8; i++) { wear(i); var s = bother(m); if (s < least) { least = s; best = i; } }
    wear(best);
    return m;
  }

  // As a drawing about 300 pixels wide: every square a whole number of pixels, never under 4, with a clear spot in the middle for the logo.
  // The three corners stay square on purpose. Rounded ones look nicer, but one of the four code readers tried could not find the code at all.
  function draw(m) {
    var n = m.length, px = Math.max(4, Math.floor(300 / n)), odd = function (t) { return Math.ceil(t / px / 2) * 2 + 1; }, w = odd(44), h = odd(34), mid = (n - 1) / 2, path = "";
    m.forEach(function (row, y) {
      for (var x = 0, from = -1; x <= n; x++) {
        var on = x < n && row[x] && !(Math.abs(x - mid) < w / 2 && Math.abs(y - mid) < h / 2);
        if (on && from < 0) from = x;
        if (!on && from >= 0) { path += "M" + from + " " + y + "h" + (x - from) + "v1H" + from + "z"; from = -1; }
      }
    });
    return '<svg viewBox="0 0 ' + n + " " + n + '" width="' + n * px + '" height="' + n * px + '" shape-rendering="crispEdges" aria-hidden="true"><path fill="currentColor" d="' + path + '"/></svg>';
  }

  // ---------- The box ----------
  window.cgText = function (a) {
    var href = a.href, to = href.slice(4).split("?")[0], say = decodeURIComponent(href.split("body=")[1] || ""),
      box = d.getElementById("textbox").content.firstElementChild.cloneNode(true), $ = function (s) { return box.querySelector(s); },
      copy = $("[data-copy]"), mac = $("[data-mac]"), no = $(".tbox-or b"), label = copy.textContent, logo = d.querySelector(".brand-m"), pic = $(".tbox-code div");
    // The words as they look on the page: curly apostrophes, and "One-time" never broken across two lines.
    (window.cgCurl ? window.cgCurl(say) : say).split(/(\w+-\w+)/).forEach(function (t, i) {
      var s = d.createElement("span"); s.textContent = t; if (i % 2) s.className = "nb"; $(".draft p").appendChild(s);
    });
    // A colon splits the parts of the code, so one inside the message becomes a comma.
    pic.innerHTML = draw(code("SMSTO:" + to + ":" + say.replace(/:/g, ",")));
    if (logo) pic.appendChild(logo.cloneNode(true));
    // Macs can text by themselves when they are linked to an iPhone. A button, not a link: site.js already counted the first click.
    mac.hidden = !/Mac/.test(navigator.platform);
    mac.addEventListener("click", function () { location.href = href; });
    copy.addEventListener("click", function () {
      var done = function () { copy.textContent = copy.dataset.copy; setTimeout(function () { copy.textContent = label; }, 2000); };
      var byHand = function () {
        var s = getSelection(), r = d.createRange();
        r.selectNodeContents(no); s.removeAllRanges(); s.addRange(r);
        if (d.execCommand("copy")) done();
      };
      if (navigator.clipboard) navigator.clipboard.writeText(no.textContent).then(done, byHand); else byHand();
    });
    var shut = box.lastElementChild;
    shut.addEventListener("click", function () { box.close(); });
    box.addEventListener("click", function (ev) { if (ev.target === box) box.close(); });
    box.addEventListener("close", function () { box.remove(); a.focus(); });
    d.body.appendChild(box); box.showModal();
  };
})();
