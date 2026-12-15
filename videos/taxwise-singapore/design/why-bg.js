/* "Why Singapore" reel: the shared background, painted as a pure function of the reel's global time.
 * Every scene draws it, so the cuts between scenes are seamless (the same dust, light and pulse at the same t).
 *
 *   whyBG.mount(stageEl)        -> inserts a 1080x1920 <canvas class="why-bg"> as the stage's first child
 *   whyBG.draw(tGlobal)          -> paints the frame for reel time tGlobal (seconds)
 *   whyBG.drive(tl, T0, dur)     -> adds the per-frame tween to a GSAP timeline: draws T0 + local time
 *
 * Deterministic: a seeded PRNG, no Math.random, no clocks. Cheap: ~90 particles and four gradients. */
(function (g) {
  var W = 1080, H = 1920;
  var BEAT = 0.51412, DROP = 4.113, FINAL = 37.0, STOP = 36.503;
  function mulberry32(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; var t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  var R = mulberry32(20261215);
  var dust = [];
  for (var i = 0; i < 90; i++) dust.push({ x: R() * W, y: R() * H, r: 0.6 + R() * 2.2, v: 6 + R() * 22, sway: R() * 6.283,
    tw: 0.4 + R() * 1.4, a: 0.10 + R() * 0.45, gold: R() < 0.8 });
  var bokeh = [];
  for (var j = 0; j < 12; j++) bokeh.push({ x: R() * W, y: 200 + R() * (H - 400), r: 18 + R() * 46, v: 3 + R() * 7, a: 0.025 + R() * 0.05 });
  var canvas = null, ctx = null;

  // light pulse on every downbeat after the drop (decays in 0.45 s); a big one on the drop and the final hit
  function pulse(t) {
    var p = 0;
    if (t >= DROP && t < STOP) { var k = Math.floor((t - DROP) / (4 * BEAT)); var dt = t - (DROP + k * 4 * BEAT); p = Math.exp(-dt / 0.45) * 0.55; }
    if (t >= DROP) p = Math.max(p, Math.exp(-(t - DROP) / 0.6));
    if (t >= FINAL) p = Math.max(p, Math.exp(-(t - FINAL) / 0.8));
    if (t >= STOP && t < FINAL) p = 0;
    return p;
  }
  function draw(t) {
    if (!ctx) return;
    var c = ctx;
    // base: midnight navy, darker toward the bottom
    var gr = c.createLinearGradient(0, 0, 0, H);
    gr.addColorStop(0, "#0a1430"); gr.addColorStop(0.45, "#060c1d"); gr.addColorStop(1, "#02040a");
    c.globalCompositeOperation = "source-over"; c.globalAlpha = 1; c.fillStyle = gr; c.fillRect(0, 0, W, H);
    var pu = pulse(t);
    var dim = (t >= STOP && t < FINAL) ? 0.55 : (t < DROP && t > 3.599 ? 0.6 : 1.0);   // the two silences go darker
    // a royal-blue pool of light behind the ring area, breathing slowly
    var br = 0.20 + 0.04 * Math.sin(t * 0.9) + 0.10 * pu;
    var rp = c.createRadialGradient(540, 880, 0, 540, 880, 900);
    rp.addColorStop(0, "rgba(58,79,214," + (br * dim).toFixed(3) + ")"); rp.addColorStop(0.55, "rgba(31,43,140," + (br * 0.35 * dim).toFixed(3) + ")");
    rp.addColorStop(1, "rgba(31,43,140,0)");
    c.fillStyle = rp; c.fillRect(0, 0, W, H);
    // warm gold floor glow and a faint top sheen
    var gp = c.createRadialGradient(540, 2150, 0, 540, 2150, 1100);
    gp.addColorStop(0, "rgba(232,196,120," + ((0.10 + 0.08 * pu) * dim).toFixed(3) + ")"); gp.addColorStop(1, "rgba(232,196,120,0)");
    c.fillStyle = gp; c.fillRect(0, 0, W, H);
    var tp = c.createRadialGradient(540, -300, 0, 540, -300, 900);
    tp.addColorStop(0, "rgba(244,239,227," + (0.05 * dim).toFixed(3) + ")"); tp.addColorStop(1, "rgba(244,239,227,0)");
    c.fillStyle = tp; c.fillRect(0, 0, W, H);
    // bokeh discs, very soft
    c.globalCompositeOperation = "lighter";
    for (var b = 0; b < bokeh.length; b++) {
      var o = bokeh[b], y = ((o.y - o.v * t) % H + H) % H;
      var bg = c.createRadialGradient(o.x, y, 0, o.x, y, o.r);
      bg.addColorStop(0, "rgba(232,196,120," + (o.a * dim * (1 + pu)).toFixed(3) + ")"); bg.addColorStop(1, "rgba(232,196,120,0)");
      c.fillStyle = bg; c.beginPath(); c.arc(o.x, y, o.r, 0, 6.2832); c.fill();
    }
    // fine dust drifting up, twinkling
    for (var d = 0; d < dust.length; d++) {
      var q = dust[d], yy = ((q.y - q.v * t) % H + H) % H, xx = q.x + Math.sin(t * 0.6 + q.sway) * 8;
      var a = q.a * (0.55 + 0.45 * Math.sin(t * q.tw * 3.1 + q.sway)) * dim * (1 + 0.8 * pu);
      c.fillStyle = q.gold ? "rgba(243,226,174," + a.toFixed(3) + ")" : "rgba(244,239,227," + (a * 0.7).toFixed(3) + ")";
      c.beginPath(); c.arc(xx, yy, q.r, 0, 6.2832); c.fill();
    }
    c.globalCompositeOperation = "source-over";
  }
  function mount(stage) {
    canvas = document.createElement("canvas"); canvas.width = W; canvas.height = H; canvas.className = "why-bg";
    canvas.style.cssText = "position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:0;";
    stage.insertBefore(canvas, stage.firstChild); ctx = canvas.getContext("2d");
    return canvas;
  }
  function drive(tl, T0, dur) {
    var p = { t: 0 };
    tl.to(p, { t: dur, duration: dur, ease: "none", onUpdate: function () { draw(T0 + p.t); } }, 0);
    draw(T0);
  }
  g.whyBG = { mount: mount, draw: draw, drive: drive, BEAT: BEAT, DROP: DROP, FINAL: FINAL, STOP: STOP };
})(window);
