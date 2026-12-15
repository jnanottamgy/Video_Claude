/* "Why Singapore" opening (why_hook + why_reveal): the pieces both scenes share, so the hook's last frame and the
 * reveal's first frame are built by the same code. SAME FILE IN BOTH SLOTS (keep them identical).
 *
 *   OPEN.word      SINGAPORE / scramble geometry at the handoff (Montserrat 900, 132 px, 0.05em, centre 540, 760)
 *   OPEN.cam       the camera at the handoff: scale about (540, 640), then +y   (the #1 card fills the width)
 *   OPEN.globe     the gold dot-matrix horizon globe: init(canvas), draw(state), END (its frozen state)
 *   OPEN.mulberry32, OPEN.hash
 * Deterministic: no Math.random, no clocks. */
(function (g) {
  "use strict";
  var W = 1080, H = 1920, D2R = Math.PI / 180;

  function mulberry32(a) {
    return function () {
      a |= 0; a = (a + 0x6d2b79f5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function hash(i) {
    var x = (i * 0x9e3779b1 + 0x7f4a7c15) | 0;
    x = Math.imul(x ^ (x >>> 16), 0x85ebca6b); x = Math.imul(x ^ (x >>> 13), 0xc2b2ae35); x ^= x >>> 16;
    return (x >>> 0) / 4294967296;
  }
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function sstep(a, b, v) { var k = clamp((v - a) / (b - a), 0, 1); return k * k * (3 - 2 * k); }

  // ------------------------------------------------------------------ the word at the handoff
  // Montserrat 900 advances per 100 px (measured in Chromium; SINGAPORE has no kerning pairs)
  var ADV = { S: 65.7, I: 35.0, N: 80.41, G: 76.91, A: 80.61, P: 74.31, O: 84.81, R: 74.5, E: 67.31,
    B: 77.31, C: 73.7, D: 82.61, F: 64.41, H: 80.41, J: 57.41, K: 76.5, L: 61.7, M: 95.41, Q: 84.81,
    T: 65.41, U: 78.41, V: 78.61, W: 120.61, X: 76.2, Y: 71.0, Z: 68.7 };
  var WORD = "SINGAPORE";
  var F = 132, LS = 0.05;                 // font size, tracking (em)
  var lefts = [], acc = 0;
  for (var i = 0; i < WORD.length; i++) { lefts.push(acc / 100 * F + i * LS * F); acc += ADV[WORD[i]]; }
  var span = lefts[8] + ADV.E / 100 * F;  // ink-box width, no trailing tracking
  var word = {
    text: WORD, F: F, LS: LS, cx: 540, cy: 760, CAPC: 0.51,
    left: 540 - span / 2, top: 760 - 0.51 * F, width: span,
    lefts: lefts,                                          // per-letter left, relative to word.left
    adv: WORD.split("").map(function (c) { return ADV[c] / 100 * F; }),
    ADV: ADV
  };

  // ------------------------------------------------------------------ the camera at the handoff
  // The hook's #1 card is centred at (540, 640). The push ends with the card (and its centred name) at (540, 760),
  // scaled 1.5: the name is laid out at 88 px inside the card, so it lands at exactly 132 px.
  var cam = { ox: 540, oy: 640, sEnd: 1.5, yEnd: 120, nameF: 88 };

  // ------------------------------------------------------------------ the horizon globe
  var GL = { cx: 540, cy: 1800, r: 900, lat: -26, roll: 0, stopLon: 103.82 };  // stops with Singapore on the centre line
  var data = null;
  function b64(s, Ty) {
    var bin = atob(s), u8 = new Uint8Array(bin.length);
    for (var k = 0; k < bin.length; k++) u8[k] = bin.charCodeAt(k);
    return new Ty(u8.buffer);
  }
  function load() {
    if (data) return data;
    var GD = g.GLOBE_DATA, N = GD.n, LL = b64(GD.ll, Int16Array), COV = b64(GD.cov, Uint8Array);
    var VX = new Float32Array(N), VY = new Float32Array(N), VZ = new Float32Array(N), HS = new Float32Array(N), CF = new Float32Array(N);
    for (var k = 0; k < N; k++) {
      var lo = LL[2 * k] / 100 * D2R, la = LL[2 * k + 1] / 100 * D2R, cb = Math.cos(la);
      VX[k] = cb * Math.cos(lo); VY[k] = cb * Math.sin(lo); VZ[k] = Math.sin(la);
      HS[k] = hash(k); CF[k] = COV[k] / 255;
    }
    // faint graticule (every 20 deg) for the ocean's shape
    var GRAT = [], la2, lo2, j, pts;
    for (la2 = -60; la2 <= 60; la2 += 20) { pts = []; for (j = 0; j <= 180; j++) pts.push(vec(-180 + j * 2, la2)); GRAT.push(pts); }
    for (lo2 = -180; lo2 < 180; lo2 += 20) { pts = []; for (j = 0; j <= 90; j++) pts.push(vec(lo2, -90 + j * 2)); GRAT.push(pts); }
    data = { N: N, VX: VX, VY: VY, VZ: VZ, HS: HS, CF: CF, GRAT: GRAT,
      bx0: new Float32Array(N), by0: new Float32Array(N), bx1: new Float32Array(N), by1: new Float32Array(N), bk: new Uint8Array(N) };
    return data;
  }
  function vec(lon, lat) { var a = lon * D2R, b = lat * D2R, cb = Math.cos(b); return [cb * Math.cos(a), cb * Math.sin(a), Math.sin(b)]; }
  // d3-style rotation [-lon, -lat, roll] as a 3x3 matrix; rows = depth, screen-right, screen-up
  function rotM(lon, lat, roll) {
    var a = -lon * D2R, b = -lat * D2R, c = roll * D2R;
    var ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b), cg = Math.cos(c), sg = Math.sin(c);
    return [ca * cb, -sa * cb, -sb,
      sa * cg - ca * sb * sg, ca * cg + sa * sb * sg, -cb * sg,
      sa * sg + ca * sb * cg, ca * sg - sa * sb * cg, cb * cg];
  }
  // colour ramp: deep champagne (dim) -> pale gold (bright); NB alpha steps x NZ sizes
  var NB = 10, NZ = 3, RAMP = [], SZ = [0.72, 0.86, 1.0];
  (function () {
    var lo = [176, 138, 70], hi = [250, 232, 186];
    for (var b = 0; b < NB; b++) {
      var u = b / (NB - 1), a = 0.20 + 0.62 * u;
      RAMP.push("rgba(" + Math.round(lo[0] + (hi[0] - lo[0]) * u) + "," + Math.round(lo[1] + (hi[1] - lo[1]) * u) + "," +
        Math.round(lo[2] + (hi[2] - lo[2]) * u) + "," + a.toFixed(3) + ")");
    }
  })();

  /* st: { lon, lat, zoom, prevLon (streak start; = lon when still), tw (twinkle clock) } */
  function draw(ctx, st) {
    var D = load();
    var R = GL.r * st.zoom, cx = GL.cx, cy = H - (H - GL.cy) * st.zoom;   // zoom about the frame's bottom centre
    var m = rotM(st.lon, st.lat, GL.roll), mp = rotM(st.prevLon, st.lat, GL.roll);
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, W, H);
    ctx.globalCompositeOperation = "source-over"; ctx.globalAlpha = 1;
    // atmosphere: a royal-blue rim outside the limb (the one blue touch), and a deep body
    var ga = ctx.createRadialGradient(cx, cy, R * 0.975, cx, cy, R * 1.16);
    ga.addColorStop(0, "rgba(58,79,214,0)");
    ga.addColorStop(0.10, "rgba(96,118,240,0.46)");
    ga.addColorStop(0.24, "rgba(58,79,214,0.20)");
    ga.addColorStop(0.55, "rgba(40,56,170,0.06)");
    ga.addColorStop(1, "rgba(31,43,140,0)");
    ctx.fillStyle = ga; ctx.beginPath(); ctx.arc(cx, cy, R * 1.16, 0, 6.2832); ctx.fill();
    var gb = ctx.createRadialGradient(cx, cy - R * 0.55, R * 0.1, cx, cy, R);
    gb.addColorStop(0, "rgba(5,10,26,0.30)"); gb.addColorStop(0.8, "rgba(4,8,22,0.42)"); gb.addColorStop(1, "rgba(14,24,64,0.40)");
    ctx.fillStyle = gb; ctx.beginPath(); ctx.arc(cx, cy, R, 0, 6.2832); ctx.fill();
    // inner fresnel: blue-gold light along the limb, inside
    var gf = ctx.createRadialGradient(cx, cy, R * 0.86, cx, cy, R);
    gf.addColorStop(0, "rgba(58,79,214,0)"); gf.addColorStop(0.75, "rgba(58,79,214,0.07)"); gf.addColorStop(1, "rgba(110,128,240,0.22)");
    ctx.fillStyle = gf; ctx.beginPath(); ctx.arc(cx, cy, R, 0, 6.2832); ctx.fill();

    var m0 = m[0], m1 = m[1], m2 = m[2], m3 = m[3], m4 = m[4], m5 = m[5], m6 = m[6], m7 = m[7], m8 = m[8];
    var p3 = mp[3], p4 = mp[4], p5 = mp[5], p6 = mp[6], p7 = mp[7], p8 = mp[8];
    var j, k;
    // graticule, front half only, very faint
    ctx.lineWidth = 1; ctx.strokeStyle = "rgba(232,203,134,0.055)"; ctx.beginPath();
    for (k = 0; k < D.GRAT.length; k++) {
      var L = D.GRAT[k], pen = false;
      for (j = 0; j < L.length; j++) {
        var v = L[j], d = m0 * v[0] + m1 * v[1] + m2 * v[2];
        if (d > 0.02) {
          var x = cx + R * (m3 * v[0] + m4 * v[1] + m5 * v[2]), y = cy - R * (m6 * v[0] + m7 * v[1] + m8 * v[2]);
          if (pen) ctx.lineTo(x, y); else ctx.moveTo(x, y); pen = true;
        } else pen = false;
      }
    }
    ctx.stroke();

    // land dots: halftone, gold at ~35-55 %, brighter toward the horizon, fading into the floor
    var dotD = 3.5 * st.zoom, nv = 0, VX = D.VX, VY = D.VY, VZ = D.VZ, HS = D.HS, CF = D.CF, tw = st.tw;
    for (var i = 0; i < D.N; i++) {
      var X = VX[i], Y = VY[i], Z = VZ[i];
      var dd = m0 * X + m1 * Y + m2 * Z;
      if (dd < 0.01) continue;
      var sy = m6 * X + m7 * Y + m8 * Z, py = cy - R * sy;
      if (py > H + 8) continue;
      var sx = m3 * X + m4 * Y + m5 * Z, px = cx + R * sx;
      if (px < -8 || px > W + 8) continue;
      var top = sstep(0.62, 0.995, sy);                       // toward the horizon
      var b = 0.40 + 0.34 * top + 0.16 * (HS[i] - 0.5);
      b *= 0.55 + 0.45 * Math.sqrt(sstep(0.0, 0.25, dd));    // soften right at the limb
      b *= 1 - 0.55 * sstep(1480, 1920, py);                 // dissolve into the floor
      if (HS[i] < 0.045) { var s6 = Math.sin(6.2832 * (0.4 + HS[i] * 11) * tw + HS[i] * 97); if (s6 > 0) b += 0.5 * Math.pow(s6, 6); }
      var szf = (0.62 + 0.38 * CF[i]) * (0.5 + 0.5 * Math.sqrt(sstep(0.0, 0.35, dd)));
      var zk = szf > 0.86 ? 2 : szf > 0.7 ? 1 : 0;
      D.bx0[nv] = cx + R * (p3 * X + p4 * Y + p5 * Z); D.by0[nv] = cy - R * (p6 * X + p7 * Y + p8 * Z);
      // motion blur keeps its energy: a dot smeared into a long streak gets dimmer
      var ls = Math.abs(px - D.bx0[nv]) + Math.abs(py - D.by0[nv]);
      if (ls > 1) b *= Math.max(0.34, Math.pow((dotD + 2) / (ls + dotD + 2), 0.35));
      var bk = clamp(Math.floor(b * NB), 0, NB - 1);
      D.bx1[nv] = px + 0.01; D.by1[nv] = py; D.bk[nv] = bk * NZ + zk; nv++;
    }
    ctx.lineCap = "round";
    for (var bb = 0; bb < NB * NZ; bb++) {
      ctx.beginPath();
      var any = false;
      for (j = 0; j < nv; j++) {
        if (D.bk[j] !== bb) continue;
        ctx.moveTo(D.bx0[j], D.by0[j]); ctx.lineTo(D.bx1[j], D.by1[j]); any = true;
      }
      if (!any) continue;
      ctx.strokeStyle = RAMP[(bb / NZ) | 0];
      ctx.lineWidth = dotD * SZ[bb % NZ];
      ctx.stroke();
    }
    // the horizon: a crisp gold-white limb, brightest at the centre line
    var lg = ctx.createLinearGradient(0, 0, W, 0);
    lg.addColorStop(0, "rgba(232,196,120,0.0)"); lg.addColorStop(0.22, "rgba(236,204,140,0.30)");
    lg.addColorStop(0.5, "rgba(255,242,210,0.85)"); lg.addColorStop(0.78, "rgba(236,204,140,0.30)"); lg.addColorStop(1, "rgba(232,196,120,0.0)");
    ctx.save();
    ctx.strokeStyle = lg; ctx.lineWidth = 1.6; ctx.shadowColor = "rgba(240,206,140,0.9)"; ctx.shadowBlur = 14;
    ctx.beginPath(); ctx.arc(cx, cy, R + 0.5, Math.PI * 1.08, Math.PI * 1.92); ctx.stroke();
    ctx.restore();
  }

  // the hook's globe over time (local = reel time): a slow turn, a whip from 3.085, dead stop at 3.599
  var T_WHIP = 3.085, T_STOP = 3.599, OMEGA = 4.5, WHIP = 100;   // opens over the Atlantic, whips east to Asia
  function lonAt(t) {
    if (t >= T_STOP) return GL.stopLon;
    var lon = GL.stopLon - WHIP - OMEGA * T_STOP + OMEGA * t;
    if (t > T_WHIP) { var u = (t - T_WHIP) / (T_STOP - T_WHIP); lon += WHIP * u * u * u; }
    return lon;
  }
  function zoomAt(t) { var u = clamp((t - T_WHIP) / (T_STOP - T_WHIP), 0, 1); return 1 + 0.035 * u * u; }
  function stateAt(t) {
    var lon = lonAt(t);
    return { lon: lon, lat: GL.lat, zoom: zoomAt(t), prevLon: t >= T_STOP ? lon : lonAt(Math.max(0, t - 1 / 60)), tw: Math.min(t, T_STOP) };
  }

  g.OPEN = {
    word: word, cam: cam, mulberry32: mulberry32, hash: hash,
    globe: { GL: GL, draw: draw, stateAt: stateAt, END: stateAt(T_STOP + 1), T_WHIP: T_WHIP, T_STOP: T_STOP, DIM: 0.4 }
  };
})(window);
