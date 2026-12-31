/* Shared decoration for the 2027 New Year posters: seeded dust, firework bursts and four-point glints,
   drawn as SVG so they stay sharp at any export scale. Same seed, same picture, every render. */
(function (g) {
  var NS = "http://www.w3.org/2000/svg", uid = 0;

  function el(name, attrs, parent) {
    var e = document.createElementNS(NS, name);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }

  function rng(seed) {                                       // mulberry32
    return function () {
      seed |= 0; seed = (seed + 0x6D2B79F5) | 0;
      var t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function defs(svg) { return svg.querySelector("defs") || el("defs", {}, svg); }

  function blur(svg, sd) {
    var id = "nyb" + uid++;
    var f = el("filter", { id: id, x: "-60%", y: "-60%", width: "220%", height: "220%" }, defs(svg));
    el("feGaussianBlur", { stdDeviation: sd }, f);
    return "url(#" + id + ")";
  }

  // fine dust, denser and brighter toward (cx, cy)
  function dust(svg, o) {
    var r = rng(o.seed || 1), grp = el("g", {}, svg);
    for (var i = 0; i < o.n; i++) {
      var x = r() * o.w, y = r() * o.h;
      var dx = (x - o.cx) / o.w, dy = (y - o.cy) / o.h, near = Math.max(0, 1 - Math.sqrt(dx * dx + dy * dy) / o.spread);
      if (r() > 0.3 + 0.7 * near) continue;
      var rad = o.rmin + Math.pow(r(), 3) * (o.rmax - o.rmin);
      var a = o.amin + (o.amax - o.amin) * (0.35 + 0.65 * near) * r();
      el("circle", { cx: x.toFixed(1), cy: y.toFixed(1), r: rad.toFixed(2), fill: o.colors[Math.floor(r() * o.colors.length)], opacity: a.toFixed(3) }, grp);
    }
    return grp;
  }

  // big out-of-focus discs
  function bokeh(svg, o) {
    var r = rng(o.seed || 3), grp = el("g", { filter: blur(svg, 10) }, svg);
    for (var i = 0; i < o.n; i++)
      el("circle", { cx: (r() * o.w).toFixed(0), cy: (r() * o.h).toFixed(0), r: (o.rmin + r() * (o.rmax - o.rmin)).toFixed(0), fill: o.color, opacity: (0.03 + r() * o.amax).toFixed(3) }, grp);
    return grp;
  }

  // a firework: rays that fade in from the centre and out at the tips, with sparks beyond them
  function burst(svg, o) {
    var r = rng(o.seed || 7), id = "nym" + uid++, d = defs(svg), box = { x: o.x - o.R - 20, y: o.y - o.R - 20, width: 2 * o.R + 40, height: 2 * o.R + 40 };
    var rg = el("radialGradient", { id: id + "g", cx: o.x, cy: o.y, r: o.R, gradientUnits: "userSpaceOnUse" }, d);
    [[0, 0], [0.2, 0.1], [0.62, 1], [1, 0]].forEach(function (s) { el("stop", { offset: s[0], "stop-color": "#fff", "stop-opacity": s[1] }, rg); });
    var m = el("mask", Object.assign({ id: id, maskUnits: "userSpaceOnUse" }, box), d);
    el("rect", Object.assign({ fill: "url(#" + id + "g)" }, box), m);
    var grp = el("g", { opacity: o.opacity == null ? 1 : o.opacity }, svg);
    el("circle", { cx: o.x, cy: o.y, r: o.R * 0.55, fill: o.glow || o.color, opacity: 0.12, filter: blur(svg, o.R * 0.3) }, grp);
    var rays = el("g", { mask: "url(#" + id + ")", stroke: o.color, "stroke-linecap": "round", "stroke-width": o.width || 2.2 }, grp);
    for (var i = 0; i < o.n; i++) {
      var ang = (i / o.n) * Math.PI * 2 + (r() - 0.5) * 0.1, len = o.R * (0.72 + 0.28 * r()), c = Math.cos(ang), s = Math.sin(ang);
      el("line", { x1: (o.x + c * o.R * 0.1).toFixed(1), y1: (o.y + s * o.R * 0.1).toFixed(1), x2: (o.x + c * len).toFixed(1), y2: (o.y + s * len).toFixed(1) }, rays);
      if (r() < 0.8) el("circle", { cx: (o.x + c * (len + 8)).toFixed(1), cy: (o.y + s * (len + 8)).toFixed(1), r: (1.1 + r() * 1.7).toFixed(2), fill: o.tip || o.color, opacity: (0.5 + r() * 0.45).toFixed(2) }, grp);
    }
    return grp;
  }

  // a four-point glint with a soft halo and a smaller diagonal star
  function glint(svg, x, y, s, color, halo) {
    var grp = el("g", { transform: "translate(" + x + " " + y + ")" }, svg);
    el("circle", { r: s * 0.7, fill: halo || color, opacity: 0.45, filter: blur(svg, s * 0.32) }, grp);
    var star = function (k, rot, op) {
      var a = s * k;
      el("path", { d: "M0," + -a + " Q0,0 " + a + ",0 Q0,0 0," + a + " Q0,0 " + -a + ",0 Q0,0 0," + -a + "Z", fill: color, opacity: op, transform: "rotate(" + rot + ")" }, grp);
    };
    star(1, 0, 1); star(0.42, 45, 0.85);
    el("circle", { r: s * 0.09, fill: "#fff" }, grp);
    return grp;
  }

  // export size from ?fmt=post (4:5) or ?fmt=story (9:16)
  function fmt() { return new URLSearchParams(location.search).get("fmt") || "post"; }

  // resolve once the fonts and images are in, so the renderer never captures a fallback face
  function ready(fonts) {
    var imgs = Array.prototype.map.call(document.images, function (im) { return im.decode ? im.decode().catch(function () {}) : null; });
    return Promise.all(fonts.map(function (f) { return document.fonts.load(f); }).concat(imgs))
      .then(function () { return document.fonts.ready; })
      .then(function () { g.__ready = true; });
  }

  g.NY = { el: el, rng: rng, dust: dust, bokeh: bokeh, burst: burst, glint: glint, fmt: fmt, ready: ready };
})(window);
