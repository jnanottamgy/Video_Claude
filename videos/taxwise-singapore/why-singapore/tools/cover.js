// Renders the reel's cover: why-singapore/cover/cover.html -> renders/sg_reel/deliver/cover.png (1080x1920)
// Run: NODE_PATH=$(npm root -g) node why-singapore/tools/cover.js
const { chromium } = require("playwright");
const path = require("path"), fs = require("fs");
(async () => {
  const proj = path.resolve(__dirname, "..", "..");
  const out = path.join(proj, "renders/sg_reel/deliver");
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await p.goto("file://" + path.join(proj, "why-singapore/cover/cover.html"), { waitUntil: "load" });
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(200);
  await p.screenshot({ path: path.join(out, "cover.png"), clip: { x: 0, y: 0, width: 1080, height: 1920 } });
  await b.close();
  console.log("cover.png");
})();
