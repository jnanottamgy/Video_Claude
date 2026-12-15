// Renders the compositor's overlay assets (transparent PNGs) with the real brand fonts and the TW mark vector:
//   renders/sg_reel/overlay/watermark.png   the small "TW  TAXWISE" lockup for the top bar (from the drop to 28.8 s)
// Run: node why-singapore/tools/overlay_assets.js
const { chromium } = require("playwright");
const path = require("path");
(async () => {
  const proj = path.resolve(__dirname, "..", "..");
  const design = "file://" + path.join(proj, "design") + "/";
  const html = `<!doctype html><html><head><meta charset="utf-8">
  <link rel="stylesheet" href="${design}taxwise.css"><script src="${design}tw-mark.js"></script>
  <style>html,body{margin:0;background:transparent} #wm{display:inline-flex;align-items:center;gap:14px;padding:4px 6px}
  #m{width:38px;color:#d4b26a;filter:drop-shadow(0 0 6px rgba(232,196,120,.35))}
  #t{font-family:Montserrat;font-weight:700;font-size:25px;letter-spacing:.16em;color:#f4efe3}</style></head>
  <body><div id="wm"><div id="m"></div><div id="t">TAXWISE</div></div>
  <script>document.getElementById("m").innerHTML = twMarkSVG({fill:"url(#g)"}).replace('<path', '<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbefc8"/><stop offset=".45" stop-color="#e2c07a"/><stop offset="1" stop-color="#a57f3a"/></linearGradient></defs><path');
  document.querySelector("#m svg").style.width = "38px"; document.querySelector("#m svg").style.height = "auto";</script></body></html>`;
  const b = await chromium.launch();
  const p = await b.newPage({ deviceScaleFactor: 1 });
  const fs = require("fs");
  const tmp = path.join(proj, "renders/sg_reel/overlay/_watermark.html");
  fs.writeFileSync(tmp, html);
  await p.goto("file://" + tmp, { waitUntil: "load" });
  await p.evaluate(() => document.fonts.ready);
  const el = await p.$("#wm");
  await el.screenshot({ path: path.join(proj, "renders/sg_reel/overlay/watermark.png"), omitBackground: true });
  await b.close();
  console.log("ok");
})();
