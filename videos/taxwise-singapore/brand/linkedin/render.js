// Renders the TaxWise LinkedIn covers at 2x: company cover (1128x191 -> 2256x382), profile banner (1584x396 -> 3168x792).
// Run: NODE_PATH=$(npm root -g) node videos/taxwise-singapore/brand/linkedin/render.js
const { chromium } = require("playwright");
const path = require("path"), fs = require("fs");
(async () => {
  const here = __dirname, proj = path.resolve(here, "..", "..");
  const out = path.join(proj, "renders/brand/linkedin"); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  for (const [mode, W, H] of [["company", 1128, 191], ["profile", 1584, 396]]) {
    const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 2 });
    await p.goto("file://" + path.join(here, "cover.html") + "#" + mode, { waitUntil: "load" });
    await p.evaluate(() => document.fonts.ready);
    await p.reload({ waitUntil: "load" });
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(200);
    await p.screenshot({ path: path.join(out, "TAXWISE_linkedin_" + mode + ".png"), clip: { x: 0, y: 0, width: W, height: H } });
    await p.close();
  }
  await b.close();
  console.log(fs.readdirSync(out).join(" "));
})();
