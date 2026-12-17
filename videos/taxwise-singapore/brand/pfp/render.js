// Renders the TaxWise Instagram profile pictures (1080x1080 PNG) and a preview sheet of how Instagram shows them.
// Run: NODE_PATH=$(npm root -g) node videos/taxwise-singapore/brand/pfp/render.js
const { chromium } = require("playwright");
const path = require("path"), fs = require("fs");
(async () => {
  const here = __dirname, proj = path.resolve(here, "..", "..");
  const out = path.join(proj, "renders/brand/pfp"); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1080 }, deviceScaleFactor: 1 });
  for (const v of ["signature", "clean", "ivory"]) {
    await p.goto("file://" + path.join(here, "pfp.html") + "#" + v, { waitUntil: "load" });
    await p.reload({ waitUntil: "load" });
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(150);
    await p.screenshot({ path: path.join(out, "TAXWISE_pfp_" + v + ".png") });
  }
  await b.close();
  console.log(fs.readdirSync(out).join(" "));
})();
