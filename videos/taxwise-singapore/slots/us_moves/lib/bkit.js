/* Builder B kit (copied from why_tax into us_moves; Num gained sx/sy/oy and negative brightness).
 * Identical copy in each of the three slots (lib/bkit.js): the internal handoffs (tax->zero, zero->start) are
 * computed by the same functions on both sides of the cut, so the two handoff frames match exactly.
 * Everything is a pure function of time. Each scene calls its render(t) from one GSAP proxy tween. */
(function (g) {
  "use strict";
  var CX = 540, CY = 880, R = 300, CIRC = 2 * Math.PI * R, NS = "http://www.w3.org/2000/svg";

  /* ---------------- math, easing, envelopes ---------------- */
  function clamp(x, a, b) { return x < a ? a : x > b ? b : x; }
  function seg(t, t0, d) { return d <= 0 ? (t >= t0 ? 1 : 0) : clamp((t - t0) / d, 0, 1); }
  function lerp(a, b, x) { return a + (b - a) * x; }
  function mod(a, n) { return ((a % n) + n) % n; }
  function smooth(x) { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); }
  var E = {
    lin: function (x) { return x; },
    p2o: function (x) { return 1 - (1 - x) * (1 - x); },
    p3o: function (x) { return 1 - Math.pow(1 - x, 3); },
    p4o: function (x) { return 1 - Math.pow(1 - x, 4); },
    p2i: function (x) { return x * x; },
    p3i: function (x) { return x * x * x; },
    p4i: function (x) { return x * x * x * x; },
    p2io: function (x) { return x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2; },
    p3io: function (x) { return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; },
    eo: function (x) { return x >= 1 ? 1 : 1 - Math.pow(2, -10 * x); },
    ei: function (x) { return x <= 0 ? 0 : Math.pow(2, 10 * x - 10); },
    sio: function (x) { return -(Math.cos(Math.PI * x) - 1) / 2; },
    bio: function (x, s) { if (s === undefined) s = 1.70158; var c = s * 1.525;
      return x < 0.5 ? (Math.pow(2 * x, 2) * ((c + 1) * 2 * x - c)) / 2 : (Math.pow(2 * x - 2, 2) * ((c + 1) * (x * 2 - 2) + c) + 2) / 2; },
    bo: function (x, s) { if (s === undefined) s = 1.70158; var c = s + 1; return 1 + c * Math.pow(x - 1, 3) + s * Math.pow(x - 1, 2); }
  };
  // 0 before t0, rises over `rise` s, then decays with time constant `tau` s
  function flash(t, t0, rise, tau) { if (t < t0) return 0; var k = t - t0; return k < rise ? E.p2o(k / rise) : Math.exp(-(k - rise) / tau); }
  // keyframe track: [[t, value, ease], ...]; the ease of a key shapes the segment that ends on it (default sine in-out)
  function track(keys, t) {
    if (t <= keys[0][0]) return keys[0][1];
    for (var i = 1; i < keys.length; i++) {
      if (t <= keys[i][0]) { var a = keys[i - 1], b = keys[i], x = (t - a[0]) / (b[0] - a[0]); return lerp(a[1], b[1], E[b[2] || "sio"](x)); }
    }
    return keys[keys.length - 1][1];
  }
  function mulberry32(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; var t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function f3(x) { return (Math.abs(x) < 5e-5 ? 0 : x).toFixed(3); }
  function f2(x) { return (Math.abs(x) < 5e-4 ? 0 : x).toFixed(2); }
  // point on the ring at fraction p of a turn (0 = 12 o'clock, clockwise), radius r
  function polar(p, r) { var a = p * 2 * Math.PI; return [CX + r * Math.sin(a), CY - r * Math.cos(a)]; }

  /* ---------------- DOM writers (cached: they only touch the DOM when a value changes) ---------------- */
  function S(el, prop, val) { var c = el.__bks || (el.__bks = {}); if (c[prop] !== val) { c[prop] = val; el.style[prop] = val; } }
  function A(el, name, val) { val = String(val); var c = el.__bka || (el.__bka = {}); if (c[name] !== val) { c[name] = val; el.setAttribute(name, val); } }
  function T(el, txt) { if (el.__bkt !== txt) { el.__bkt = txt; el.textContent = txt; } }
  function vis(el, o) { S(el, "opacity", f3(clamp(o, 0, 1))); S(el, "visibility", o > 0.002 ? "visible" : "hidden"); }
  function svg(tag, attrs, parent) { var e = document.createElementNS(NS, tag); for (var k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; }
  function stageSVG(host) {
    var s = svg("svg", { viewBox: "0 0 1080 1920", width: "1080", height: "1920", class: "bk-svg" }, host);
    return s;
  }

  /* ---------------- camera: one transform for the object layers (ring, fx, number) ----------------
   * c = { s, rx, ry, x, y, z } ; identity returns "none" so the handoff frames are untouched */
  function camTf(c, z) {
    var s = c.s === undefined ? 1 : c.s, rx = c.rx || 0, ry = c.ry || 0, x = c.x || 0, y = c.y || 0, zz = (z || 0) * (c.depth || 0);
    if (Math.abs(s - 1) < 1e-5 && Math.abs(rx) < 1e-4 && Math.abs(ry) < 1e-4 && Math.abs(x) < 1e-3 && Math.abs(y) < 1e-3 && Math.abs(zz) < 1e-3) return "none";
    var tf = "translate(" + f2(x) + "px," + f2(y) + "px)";
    if (Math.abs(rx) >= 1e-4 || Math.abs(ry) >= 1e-4 || Math.abs(zz) >= 1e-3)
      tf += " perspective(2200px) rotateX(" + f3(rx) + "deg) rotateY(" + f3(ry) + "deg) translateZ(" + f2(zz) + "px)";
    if (Math.abs(s - 1) >= 1e-5) tf += " scale(" + s.toFixed(5) + ")";
    return tf;
  }

  /* ---------------- the number engine ----------------
   * Montserrat 900 metrics (per em): tabular digits advance 0.700, cap height 0.700; a line-height:1 box puts
   * the baseline 0.8585 em below its top (hhea = typo = 968/-251, USE_TYPO_METRICS). Digit ink [left, right]: */
  var INK = [[0.028, 0.672], [0.118, 0.614], [0.026, 0.636], [0.029, 0.660], [0.017, 0.667], [0.027, 0.648], [0.029, 0.679], [0.049, 0.658], [0.031, 0.669], [0.021, 0.671]];
  var BASE = 0.8585;
  var GOLD = "linear-gradient(180deg, #fff6d8 0%, #f0d58f 34%, #cfa75a 60%, #a57f3a 100%)";
  var SHEEN = "linear-gradient(100deg, rgba(255,248,228,0) 0%, rgba(255,249,232,0.45) 34%, rgba(255,253,246,1) 50%, rgba(255,249,232,0.45) 66%, rgba(255,248,228,0) 100%)";
  var SHADOW = "drop-shadow(0 3px 0 rgba(50,32,6,0.45)) drop-shadow(0 0 26px rgba(232,196,120,0.30))";
  var numSeq = 0;
  function gSpan(fs, w, parent) {
    var s = document.createElement("span"); s.className = "bk-g";
    s.setAttribute("data-layout-allow-occlusion", ""); s.setAttribute("data-layout-allow-overflow", "");
    s.style.fontSize = fs + "px"; s.style.lineHeight = fs + "px"; s.style.height = fs + "px"; s.style.width = w + "px";
    s.style.backgroundImage = SHEEN + ", " + GOLD; s.style.backgroundSize = "10px 100%, 100% 100%"; s.style.backgroundPosition = "-9999px 0px, 0px 0px";
    if (parent) parent.appendChild(s); return s;
  }
  /* cfg: { id, F (px), cx, cy (cap middle), track (em), cells: [...] }
   *   col   : { key, kind:"col", pre, post }                       an odometer wheel (two digit spans in a soft mask)
   *   glyph : { key, kind:"glyph", text, size, adv, ink:[l,r], ls, pre, post, dy }   a static glyph run (size in F) */
  function Num(host, cfg) {
    var self = this, F = cfg.F; numSeq++;
    this.F = F; this.cx = cfg.cx || CX; this.cy = cfg.cy || CY; this.id = cfg.id || ("bkn" + numSeq);
    this.SW = 0.95 * F;
    var root = document.createElement("div"); root.className = "bk-num"; root.id = this.id; host.appendChild(root);
    var inner = document.createElement("div"); inner.className = "bk-num-in"; root.appendChild(inner);
    inner.style.transformOrigin = this.cx + "px " + this.cy + "px";
    var defs = svg("svg", { width: "0", height: "0", style: "position:absolute;left:0;top:0" }, root);
    var fa = svg("filter", { id: this.id + "-vb", x: "-10%", y: "-50%", width: "120%", height: "200%", "color-interpolation-filters": "sRGB" }, defs);
    this.vbAll = svg("feGaussianBlur", { stdDeviation: "0 0" }, fa);
    this.root = root; this.inner = inner; this.cells = []; this.by = {};
    var track = cfg.track === undefined ? 0.035 : cfg.track;
    cfg.cells.forEach(function (c) {
      var size = c.size || 1, fs = size * F;
      var cell = { key: c.key, kind: c.kind, size: size, fs: fs, pre: (c.pre || 0) * F, post: (c.post || 0) * F, dy: (c.dy || 0) * F };
      if (c.kind === "col") {
        cell.boxW = 0.7 * fs; cell.post -= track * F; cell.win = 1.2 * fs; cell.inset = 0.1 * fs;
        var col = document.createElement("div"); col.className = "bk-col";
        col.style.width = cell.boxW + "px"; col.style.height = cell.win + "px";
        cell.a = gSpan(fs, cell.boxW, col); cell.b = gSpan(fs, cell.boxW, col);
        cell.spans = [cell.a, cell.b]; inner.appendChild(col); cell.el = col;
        var f = svg("filter", { id: self.id + "-vb-" + c.key, x: "-10%", y: "-60%", width: "120%", height: "220%", "color-interpolation-filters": "sRGB" }, defs);
        cell.blurNode = svg("feGaussianBlur", { stdDeviation: "0 0" }, f);
        cell.filterUrl = "url(#" + self.id + "-vb-" + c.key + ")";
      } else {
        var n = c.text.length, ls = c.ls || 0;
        cell.boxW = (c.adv + ls * (n - 1)) * fs; cell.post -= (c.track || 0) * F;
        cell.ink = [c.ink[0] * fs, (c.ink[1] + ls * (n - 1)) * fs];
        var s = gSpan(fs, cell.boxW); s.textContent = c.text; if (ls) s.style.letterSpacing = ls + "em";
        inner.appendChild(s); cell.el = s; cell.spans = [s];
      }
      self.cells.push(cell); self.by[c.key] = cell;
    });
  }
  /* st = { o, s, rx, x, y, blur, vblur, glow, sheen (0..1 or <0), cells: { key: { w, pos, vb } } } */
  Num.prototype.update = function (st) {
    var F = this.F, cells = this.cells, i, c, cs;
    if (!st || !(st.o > 0.002)) { vis(this.root, 0); return; }
    vis(this.root, st.o);
    var cursor = 0, minL = 1e9, maxR = -1e9, lay = [];
    for (i = 0; i < cells.length; i++) {
      c = cells[i]; cs = st.cells[c.key] || {};
      var w = cs.w === undefined ? 1 : cs.w, wl = clamp(w, 0, 1);
      var cxl = cursor + c.pre * wl + c.boxW * wl / 2, inkL, inkR;
      if (c.kind === "col") {
        var pos = cs.pos || 0, fl = Math.floor(pos), f = pos - fl, d0 = mod(fl, 10), d1 = mod(fl + 1, 10);
        inkL = lerp(INK[d0][0], INK[d1][0], f) * c.fs; inkR = lerp(INK[d0][1], INK[d1][1], f) * c.fs;
        c._d0 = d0; c._d1 = d1; c._f = f;
      } else { inkL = c.ink[0]; inkR = c.ink[1]; }
      if (wl > 0.0005) { minL = Math.min(minL, cxl - (c.boxW / 2 - inkL) * wl); maxR = Math.max(maxR, cxl + (inkR - c.boxW / 2) * wl); }
      lay.push(cxl);
      cursor += (c.pre + c.boxW + c.post) * wl;
    }
    if (minL > maxR) { vis(this.root, 0); return; }
    var ox = this.cx - (minL + maxR) / 2, yb = this.cy + 0.35 * F;
    this.inkL = minL + ox; this.inkR = maxR + ox;
    var sx = (st.sheen >= 0 && st.sheen <= 1) ? lerp(this.inkL - this.SW * 0.6, this.inkR + this.SW * 0.6, st.sheen) : null;
    for (i = 0; i < cells.length; i++) {
      c = cells[i]; cs = st.cells[c.key] || {};
      var w2 = cs.w === undefined ? 1 : cs.w;
      var tx = ox + lay[i] - c.boxW / 2, ty = yb - BASE * c.fs + c.dy + (cs.dy || 0) - (c.inset || 0);
      if (!(w2 > 0.002)) { S(c.el, "visibility", "hidden"); continue; }
      S(c.el, "visibility", "inherit");
      S(c.el, "opacity", f3(clamp(w2, 0, 1) * (cs.o === undefined ? 1 : cs.o)));
      S(c.el, "transform", "translate(" + f2(tx) + "px," + f2(ty) + "px) scale(" + f3(Math.max(0.001, w2)) + ")");
      if (c.kind === "col") {
        T(c.a, String(c._d0)); T(c.b, String(c._d1));
        S(c.a, "transform", "translateY(" + f2(c.inset - c._f * c.win) + "px)");
        S(c.b, "transform", "translateY(" + f2(c.inset + (1 - c._f) * c.win) + "px)");
        S(c.b, "visibility", c._f > 1e-4 ? "inherit" : "hidden");
        var vb = cs.vb || 0;
        A(c.blurNode, "stdDeviation", "0 " + f2(vb));
        S(c.el, "filter", vb > 0.05 ? c.filterUrl : "none");
      }
      var bp = sx === null ? "-9999px 0px, 0px 0px" : f2(sx - tx - this.SW / 2) + "px 0px, 0px 0px";
      for (var j = 0; j < c.spans.length; j++) { S(c.spans[j], "backgroundPosition", bp); S(c.spans[j], "backgroundSize", f2(this.SW) + "px 100%, 100% 100%"); }
    }
    var s = st.s === undefined ? 1 : st.s, rx = st.rx || 0, sxm = st.sx === undefined ? 1 : st.sx, sym = st.sy === undefined ? 1 : st.sy;
    S(this.inner, "transformOrigin", this.cx + "px " + f2(this.cy + (st.oy || 0)) + "px");
    var tf = "translate(" + f2(st.x || 0) + "px," + f2(st.y || 0) + "px)";
    if (Math.abs(rx) > 1e-3) tf += " perspective(" + (st.persp || 1100) + "px) rotateX(" + f3(rx) + "deg)";
    tf += " scale(" + (s * sxm).toFixed(5) + "," + (s * sym).toFixed(5) + ")";
    S(this.inner, "transform", tf);
    var vbl = st.vblur || 0, bl = st.blur || 0, gl = st.glow || 0;
    A(this.vbAll, "stdDeviation", "0 " + f2(vbl));
    var flt = (vbl > 0.05 ? "url(#" + this.id + "-vb) " : "") + (bl > 0.05 ? "blur(" + f2(bl) + "px) " : "") + SHADOW +
      (gl > 0.01 ? " drop-shadow(0 0 " + f2(18 + 22 * gl) + "px rgba(255,226,160," + f3(Math.min(0.9, 0.55 * gl)) + "))" : "") +
      (Math.abs(st.bright || 0) > 0.005 ? " brightness(" + f3(Math.max(0.2, 1 + st.bright)) + ")" : "");
    S(this.inner, "filter", flt);
  };

  /* ---------------- text helpers (kicker, masked words/lines, swaps) ---------------- */
  // pieces: the .bk-i children of a block; they slide inside their .bk-m masks (yPercent / xPercent)
  function pieces(el) {
    var a = [].slice.call(el.querySelectorAll(".bk-i"));
    a.forEach(function (p) { p.setAttribute("data-layout-allow-overflow", ""); });
    return a;
  }
  /* masked rise in, then an exit. o = { tin, dur, stag, tout, odur, ostag, odir ("up"|"down"), from (y%), blur } */
  function dflt(v, d) { return v === undefined ? d : v; }
  function maskRise(el, items, t, o) {
    var tin = o.tin, tout = dflt(o.tout, 1e9), n = items.length, stag = dflt(o.stag, 0.06), dur = dflt(o.dur, 0.4);
    var ostag = dflt(o.ostag, 0.03), odur = dflt(o.odur, 0.2), from = dflt(o.from, 112), blur = dflt(o.blur, 6);
    var end = tout + (n - 1) * ostag + odur;
    if (t < tin || t >= end) { S(el, "visibility", "hidden"); return false; }
    S(el, "visibility", "visible");
    for (var j = 0; j < n; j++) {
      var x = seg(t, tin + j * stag, dur), y = from * (1 - E.p4o(x)), b = blur * (1 - E.p3o(x));
      var q = seg(t, tout + j * ostag, odur);
      if (q > 0) { y += (o.odir === "down" ? 1 : -1) * 115 * E.p3i(q); b += 5 * E.p2i(q); }
      S(items[j], "transform", "translateY(" + f2(y) + "%)");
      S(items[j], "filter", b > 0.05 ? "blur(" + f2(b) + "px)" : "none");
    }
    return true;
  }
  /* the kicker: "01" + a hairline + the word sliding out from behind the hairline. tin/tout = entrance/exit starts */
  function Kicker(el) { this.el = el; this.n = el.querySelector(".bk-kn"); this.h = el.querySelector(".bk-hair"); this.w = el.querySelector(".bk-kw");
    this.w.setAttribute("data-layout-allow-overflow", ""); }
  Kicker.prototype.update = function (t, tin, tout, fast) {
    var sp = fast ? 0.72 : 1, el = this.el;
    if (t < tin || t > tout + 0.4) { S(el, "visibility", "hidden"); return; }
    S(el, "visibility", "visible");
    var k = t - tin, q = Math.max(0, t - tout);
    var hs = E.eo(seg(k, 0, 0.34 * sp)) * (1 - E.p3i(seg(q, 0.06, 0.2)));
    var hn = E.p2o(seg(k, 0.02, 0.22 * sp)) * (1 - seg(q, 0.1, 0.16));
    var nx = -26 * (1 - E.p3o(seg(k, 0.02, 0.34 * sp))) - 12 * E.p2i(seg(q, 0.1, 0.16));
    var wx = -104 * (1 - E.p4o(seg(k, 0.08 * sp, 0.42 * sp))) - 104 * E.p3i(seg(q, 0, 0.2));
    var wb = 5 * (1 - E.p3o(seg(k, 0.08 * sp, 0.3 * sp))) + 4 * E.p2i(seg(q, 0, 0.2));
    S(this.h, "transform", "scaleX(" + f3(hs) + ")"); S(this.h, "opacity", f3(Math.min(1, hs * 3)));
    S(this.n, "opacity", f3(hn)); S(this.n, "transform", "translateX(" + f2(nx) + "px)");
    S(this.w, "transform", "translateX(" + f2(wx) + "%)"); S(this.w, "filter", wb > 0.05 ? "blur(" + f2(wb) + "px)" : "none");
  };
  function setBlock(el, o, tf, blur) {
    vis(el, o); S(el, "transform", tf || "none"); S(el, "filter", blur > 0.05 ? "blur(" + f2(blur) + "px)" : "none");
  }

  /* ---------------- FX: the light kit drawn over/under the ring ----------------
   * opts: { sparks: n, stopwatch: bool } -> builds the elements; each scene drives them from render(t) */
  function FX(below, above, top, opts) {
    opts = opts || {};
    var sb = stageSVG(below), sa = stageSVG(above), st = stageSVG(top);
    var d = svg("defs", {}, sa);
    function rg(id, stops) { var r = svg("radialGradient", { id: id }, d); stops.forEach(function (s) { svg("stop", { offset: s[0], "stop-color": s[1], "stop-opacity": s[2] }, r); }); return r; }
    function lg(id, a, stops, parent) { var l = svg("linearGradient", Object.assign({ id: id }, a), parent || d); stops.forEach(function (s) { svg("stop", { offset: s[0], "stop-color": s[1], "stop-opacity": s[2] }, l); }); return l; }
    function blurF(id, sd, parent) { var f = svg("filter", { id: id, x: "-50%", y: "-50%", width: "200%", height: "200%" }, parent || d); svg("feGaussianBlur", { stdDeviation: sd }, f); }
    rg("bkHalo", [[0, "#fffbea", 1], [0.25, "#ffe9b0", 0.85], [0.6, "#e8c478", 0.28], [1, "#e8c478", 0]]);
    rg("bkBloom", [[0, "#fff6dc", 0.9], [0.3, "#f3d48a", 0.35], [1, "#e8c478", 0]]);
    rg("bkDisc", [[0, "#ffe7b0", 0.55], [0.55, "#e8c478", 0.12], [1, "#e8c478", 0]]);
    rg("bkBack", [[0, "#e8c478", 0.30], [0.6, "#e8c478", 0.08], [1, "#e8c478", 0]]);
    lg("bkStreak", { x1: "0", y1: "0", x2: "1", y2: "0" }, [[0, "#ffe6a8", 0], [0.35, "#ffe9b8", 0.35], [0.5, "#fffaf0", 1], [0.65, "#ffe9b8", 0.35], [1, "#ffe6a8", 0]]);
    lg("bkRay", { x1: "0", y1: "0", x2: "0", y2: "1" }, [[0, "#ffe6a8", 0], [0.5, "#fffaf0", 0.9], [1, "#ffe6a8", 0]]);
    blurF("bkSoft", 5); blurF("bkB10", 10); blurF("bkB16", 16); blurF("bkB3", 2.5);
    var db = svg("defs", {}, sb); blurF("bkSoftB", 5, db);
    var dt = svg("defs", {}, st); blurF("bkSoftT", 4, dt); blurF("bkB2T", 1.6, dt);
    lg("bkStreakT", { x1: "0", y1: "0", x2: "1", y2: "0" }, [[0, "#ffe6a8", 0], [0.35, "#ffe9b8", 0.35], [0.5, "#fffaf0", 1], [0.65, "#ffe9b8", 0.35], [1, "#ffe6a8", 0]], dt);
    lg("bkRayT", { x1: "0", y1: "0", x2: "0", y2: "1" }, [[0, "#ffe6a8", 0], [0.5, "#fffaf0", 0.9], [1, "#ffe6a8", 0]], dt);
    var rgT = svg("radialGradient", { id: "bkBloomT" }, dt); [[0, "#fff6dc", 0.9], [0.3, "#f3d48a", 0.35], [1, "#e8c478", 0]].forEach(function (s) { svg("stop", { offset: s[0], "stop-color": s[1], "stop-opacity": s[2] }, rgT); });
    var rgB = svg("radialGradient", { id: "bkBackB" }, db); [[0, "#e8c478", 0.30], [0.6, "#e8c478", 0.08], [1, "#e8c478", 0]].forEach(function (s) { svg("stop", { offset: s[0], "stop-color": s[1], "stop-opacity": s[2] }, rgB); });
    var fx = { sb: sb, sa: sa, st: st };
    // below the ring: a warm backlight behind the number
    fx.back = svg("circle", { cx: CX, cy: CY, r: 270, fill: "url(#bkBackB)", opacity: 0 }, sb);
    // above the ring: rim bloom + hot rim, shockwave + inner flash, outward halo ring, comet
    fx.disc = svg("circle", { cx: CX, cy: CY, r: 292, fill: "url(#bkDisc)", opacity: 0 }, sa);
    fx.shock = svg("circle", { cx: CX, cy: CY, r: 80, fill: "none", stroke: "#ffe3a6", "stroke-width": 20, filter: "url(#bkSoft)", opacity: 0 }, sa);
    fx.shock2 = svg("circle", { cx: CX, cy: CY, r: 80, fill: "none", stroke: "#fff4d8", "stroke-width": 2.5, opacity: 0 }, sa);
    fx.rimBloom = svg("circle", { cx: CX, cy: CY, r: R, fill: "none", stroke: "#ffdf9a", "stroke-width": 34, filter: "url(#bkB10)", opacity: 0 }, sa);
    fx.rimHot = svg("circle", { cx: CX, cy: CY, r: R, fill: "none", stroke: "#fff7e2", "stroke-width": 3.5, opacity: 0 }, sa);
    fx.halo = svg("circle", { cx: CX, cy: CY, r: R, fill: "none", stroke: "#ffe7b4", "stroke-width": 6, filter: "url(#bkB3)", opacity: 0 }, sa);
    fx.comet = [];
    for (var ci = 0; ci < 7; ci++) {
      fx.comet.push(svg("circle", { cx: CX, cy: CY, r: R, fill: "none", stroke: ci === 0 ? "#fffaf0" : "#ffe9b8", "stroke-width": ci === 0 ? 10 : 14 - ci,
        "stroke-linecap": "round", "stroke-dasharray": "0 " + CIRC.toFixed(2), transform: "rotate(-90 " + CX + " " + CY + ")", filter: "url(#bkB3)", opacity: 0 }, sa));
    }
    // the gauge head (comet head on the arc's leading end)
    fx.head = svg("g", { opacity: 0 }, sa);
    fx.headHalo = svg("circle", { cx: 0, cy: 0, r: 30, fill: "url(#bkHalo)" }, fx.head);
    fx.headCore = svg("circle", { cx: 0, cy: 0, r: 6, fill: "#fffaf0" }, fx.head);
    // top layer: the flare (bloom + anamorphic streak + ray) and sparks
    fx.flare = svg("g", { opacity: 0 }, st);
    fx.flareBloom = svg("circle", { cx: 0, cy: 0, r: 95, fill: "url(#bkBloomT)" }, fx.flare);
    fx.flareStreakSoft = svg("rect", { x: -260, y: -9, width: 520, height: 18, fill: "url(#bkStreakT)", filter: "url(#bkSoftT)", opacity: 0.55 }, fx.flare);
    fx.flareStreak = svg("rect", { x: -230, y: -1.8, width: 460, height: 3.6, fill: "url(#bkStreakT)" }, fx.flare);
    fx.flareRay = svg("rect", { x: -1.5, y: -80, width: 3, height: 160, fill: "url(#bkRayT)", filter: "url(#bkB2T)" }, fx.flare);
    fx.sparks = [];
    var n = opts.sparks || 0, rnd = mulberry32(7741);
    for (var si = 0; si < n; si++) {
      var a = (si / n) * 2 * Math.PI + (rnd() - 0.5) * 0.5;
      fx.sparks.push({ a: a, v: 700 + rnd() * 900, life: 0.38 + rnd() * 0.42, w: 1.6 + rnd() * 2.4, r0: 105 + rnd() * 40,
        el: svg("line", { x1: 0, y1: 0, x2: 0, y2: 0, stroke: rnd() < 0.6 ? "#ffe9b8" : "#fffaf0", "stroke-linecap": "round", "stroke-width": 2, opacity: 0 }, st) });
    }
    if (opts.stopwatch) buildStopwatch(fx, sb, sa, d, db);
    return fx;
  }
  // gauge head glow at fraction p, intensity k (0..~1.6)
  function headAt(fx, p, k) {
    if (!(k > 0.003) || p <= 0.0005) { A(fx.head, "opacity", 0); return; }
    var pt = polar(p, R);
    A(fx.head, "opacity", f3(Math.min(1, k)));
    A(fx.head, "transform", "translate(" + f2(pt[0]) + " " + f2(pt[1]) + ") scale(" + f3(0.75 + 0.45 * Math.min(1.6, k)) + ")");
  }
  function flareAt(fx, x, y, k, sc) {
    if (!(k > 0.003)) { A(fx.flare, "opacity", 0); return; }
    A(fx.flare, "opacity", f3(Math.min(1, k)));
    A(fx.flare, "transform", "translate(" + f2(x) + " " + f2(y) + ") scale(" + f3((sc || 1) * (0.7 + 0.3 * Math.min(1, k))) + ")");
  }
  function sparksAt(fx, tau, cx, cy) {
    for (var i = 0; i < fx.sparks.length; i++) {
      var s = fx.sparks[i];
      if (tau < 0 || tau > s.life) { A(s.el, "opacity", 0); continue; }
      var x = tau / s.life, dist = s.r0 + s.v * 0.22 * (1 - Math.exp(-tau / 0.22)), sp = s.v * Math.exp(-tau / 0.22);
      var len = Math.max(4, sp * 0.028), ca = Math.sin(s.a), sa2 = -Math.cos(s.a);
      A(s.el, "x1", f2(cx + ca * dist)); A(s.el, "y1", f2(cy + sa2 * dist));
      A(s.el, "x2", f2(cx + ca * (dist - len))); A(s.el, "y2", f2(cy + sa2 * (dist - len)));
      A(s.el, "stroke-width", f2(s.w * (1 - 0.5 * x)));
      A(s.el, "opacity", f3((1 - E.p2i(x)) * 0.95));
    }
  }
  // comet: a bright arc running clockwise around the ring, head at fraction p, intensity k
  function cometAt(fx, p, k, minP, seglen) {
    seglen = seglen || 0.032; minP = minP === undefined ? -9 : minP;
    for (var i = 0; i < fx.comet.length; i++) {
      var el = fx.comet[i];
      if (!(k > 0.003)) { A(el, "opacity", 0); continue; }
      var end = p - i * seglen, start = Math.max(minP, end - seglen * (i === 0 ? 0.35 : 1.05));
      if (end <= start + 1e-5) { A(el, "opacity", 0); continue; }
      var L = CIRC * Math.max(0, end - start), off = -CIRC * start;
      A(el, "stroke-dasharray", f2(L) + " " + f2(CIRC));
      A(el, "stroke-dashoffset", f2(off));
      A(el, "opacity", f3(k * (i === 0 ? 1 : 0.85 * Math.pow(0.62, i))));
    }
  }

  /* ---------------- the stopwatch (why_start): crown, 60 ticks, hand ---------------- */
  function buildStopwatch(fx, sb, sa, d, db) {
    // crown (below the ring, clipped above the rim so it rises out of the ring line)
    var cp = svg("clipPath", { id: "bkCrownClip" }, db); svg("rect", { x: 380, y: 300, width: 320, height: 279 }, cp);
    var mg = svg("linearGradient", { id: "bkMetalH", x1: "0", y1: "0", x2: "1", y2: "0" }, db);
    [[0, "#7d5d24"], [0.18, "#c9a35a"], [0.42, "#fff1c6"], [0.58, "#f0d58f"], [0.82, "#b18a44"], [1, "#6f511d"]].forEach(function (s) { svg("stop", { offset: s[0], "stop-color": s[1] }, mg); });
    var cg = svg("g", { "clip-path": "url(#bkCrownClip)" }, sb);
    fx.crown = svg("g", { opacity: 0 }, cg);
    svg("rect", { x: 527, y: 549, width: 26, height: 44, rx: 3, fill: "url(#bkMetalH)" }, fx.crown);           // stem
    for (var k = 0; k < 4; k++) svg("rect", { x: 527, y: 554 + k * 6, width: 26, height: 1.6, fill: "rgba(60,40,10,0.55)" }, fx.crown);
    svg("rect", { x: 500, y: 520, width: 80, height: 31, rx: 9, fill: "url(#bkMetalH)" }, fx.crown);           // button
    svg("rect", { x: 506, y: 523, width: 68, height: 3, rx: 1.5, fill: "rgba(255,250,236,0.85)" }, fx.crown);  // top highlight
    svg("rect", { x: 500, y: 545, width: 80, height: 6, rx: 3, fill: "rgba(60,40,10,0.35)" }, fx.crown);       // underside shade
    fx.crownGlint = svg("rect", { x: 500, y: 520, width: 80, height: 31, rx: 9, fill: "#fff8e6", opacity: 0 }, fx.crown);
    // ticks (above the ring, inside the rim)
    fx.ticks = [];
    var tg = svg("g", {}, sa);
    for (var i = 0; i < 60; i++) {
      var long = i % 5 === 0, a = i / 60;
      fx.ticks.push({ i: i, long: long, a: a, r0: 284, len: long ? 30 : 15,
        el: svg("line", { x1: CX, y1: CY, x2: CX, y2: CY, stroke: long ? "#ecd08e" : "rgba(244,239,227,0.5)", "stroke-width": long ? 4.5 : 2.2, "stroke-linecap": "round", opacity: 0 }, tg) });
    }
    // hand: a slim tapered needle from r 168 to r 284 (drawn pointing at 12, rotated about the centre)
    var hgr = svg("linearGradient", { id: "bkHandG", x1: "0", y1: String(CY - 168), x2: "0", y2: String(CY - 286), gradientUnits: "userSpaceOnUse" }, d);
    [[0, "#a57f3a"], [0.55, "#f0d58f"], [1, "#fff6dc"]].forEach(function (s) { svg("stop", { offset: s[0], "stop-color": s[1] }, hgr); });
    fx.hand = svg("g", { opacity: 0 }, sa);
    fx.handGlow = svg("path", { d: "", fill: "#ffe2a0", filter: "url(#bkSoft)", opacity: 0.55 }, fx.hand);
    fx.handBody = svg("path", { d: "", fill: "url(#bkHandG)" }, fx.hand);
    fx.handTip = svg("circle", { cx: CX, cy: CY - 284, r: 4.2, fill: "#fffaf0" }, fx.hand);
    fx.handTipHalo = svg("circle", { cx: CX, cy: CY - 284, r: 22, fill: "url(#bkHalo)", opacity: 0.8 }, fx.hand);
  }
  function needlePath(rin, rout, wIn, wOut) {
    return "M" + f2(CX - wIn) + "," + f2(CY - rin) + " L" + f2(CX - wOut) + "," + f2(CY - rout) + " Q" + CX + "," + f2(CY - rout - 3) + " " + f2(CX + wOut) + "," + f2(CY - rout) +
      " L" + f2(CX + wIn) + "," + f2(CY - rin) + " Z";
  }
  // hand at angle deg (0 = 12 o'clock), inner radius rin (retracts toward the rim), opacity o
  function handAt(fx, deg, rin, o) {
    if (!(o > 0.003)) { A(fx.hand, "opacity", 0); return; }
    A(fx.hand, "opacity", f3(o));
    A(fx.hand, "transform", "rotate(" + f3(deg) + " " + CX + " " + CY + ")");
    var dpath = needlePath(rin, 284, 3.6, 1.3);
    A(fx.handBody, "d", dpath); A(fx.handGlow, "d", needlePath(rin, 284, 6, 3));
  }
  // ticks: drawn fraction per tick via fn(i) -> {d (0..1 drawn), lit (0..1)}
  function ticksAt(fx, fn) {
    for (var i = 0; i < 60; i++) {
      var tk = fx.ticks[i], st = fn(i);
      if (!(st.d > 0.003)) { A(tk.el, "opacity", 0); continue; }
      var p1 = polar(tk.a, tk.r0), p0 = polar(tk.a, tk.r0 - tk.len * st.d);
      A(tk.el, "x1", f2(p0[0])); A(tk.el, "y1", f2(p0[1])); A(tk.el, "x2", f2(p1[0])); A(tk.el, "y2", f2(p1[1]));
      var lit = st.lit || 0;
      A(tk.el, "stroke", tk.long ? (lit > 0.5 ? "#fff3cf" : "#ecd08e") : (lit > 0.5 ? "#f3dc9e" : "rgba(244,239,227,0.5)"));
      A(tk.el, "opacity", f3(Math.min(1, st.d * 1.6) * (st.o === undefined ? 1 : st.o)));
    }
  }

  /* ---------------- the shared handoffs ---------------- */
  /* tax -> zero: the 0% slam. u = seconds after the handoff frame (the handoff frame itself is u = 0).
   * In flight from u = -1 frame (why_tax's second-to-last frame), impact at u = +1 frame (why_zero's frame 2). */
  var SLAM = { F: 250, U0: -0.0334, UI: 0.0333 };
  function slamState(u) {
    if (u < SLAM.U0) return null;
    if (u < SLAM.UI) {
      var x = (u - SLAM.U0) / (SLAM.UI - SLAM.U0);
      return { o: lerp(0.25, 1, x), s: lerp(1.62, 0.955, E.p2i(x)), blur: 22 * Math.pow(1 - x, 1.2), impact: false };
    }
    var k = u - SLAM.UI;
    return { o: 1, s: 1 - 0.045 * Math.exp(-k / 0.075) * Math.cos(2 * Math.PI * k / 0.22), blur: 0, impact: true, k: k };
  }
  /* zero -> start: the gauge keeps filling and the camera pushes in, then pulls back. v = seconds after the handoff
   * frame (v = 0 is both why_zero's last frame and why_start's first). */
  var FILL = { V0: -0.50, G0: 0.12, V1: 1.013, M0: 0.48, M1: 0.55, SH: 1.045 };
  function fillG(v) {
    if (v <= FILL.V0) return 0;
    if (v <= 0) { var x = (v - FILL.V0) / -FILL.V0; return FILL.G0 * x * x; }
    if (v >= FILL.V1) return 1;
    var y = v / FILL.V1, D = FILL.V1, p0 = FILL.G0, p1 = 1, m0 = FILL.M0 * D, m1 = FILL.M1 * D;
    var y2 = y * y, y3 = y2 * y;
    return (2 * y3 - 3 * y2 + 1) * p0 + (y3 - 2 * y2 + y) * m0 + (-2 * y3 + 3 * y2) * p1 + (y3 - y2) * m1;
  }
  function fillCam(v) {
    if (v <= FILL.V0) return 1;
    if (v <= 0) return lerp(1, FILL.SH, E.sio((v - FILL.V0) / -FILL.V0));
    return lerp(FILL.SH, 1, E.sio(seg(v, 0, FILL.V1)));
  }

  function fillHeadK(v) {
    var G = fillG(v), sp = (G - fillG(v - 1 / 60)) * 60;
    return G > 0.0005 ? Math.min(1.6, 0.5 + sp * 1.6) * smooth(G / 0.01) : 0;
  }
  g.BK = { CX: CX, CY: CY, R: R, CIRC: CIRC, clamp: clamp, seg: seg, lerp: lerp, mod: mod, smooth: smooth, E: E, flash: flash, track: track,
    mulberry32: mulberry32, f2: f2, f3: f3, polar: polar, S: S, A: A, T: T, vis: vis, svg: svg, camTf: camTf, Num: Num, pieces: pieces,
    maskRise: maskRise, Kicker: Kicker, setBlock: setBlock, FX: FX, headAt: headAt, flareAt: flareAt, sparksAt: sparksAt, cometAt: cometAt,
    handAt: handAt, ticksAt: ticksAt, SLAM: SLAM, slamState: slamState, FILL: FILL, fillG: fillG, fillCam: fillCam, fillHeadK: fillHeadK, SHADOW: SHADOW };
})(window);
