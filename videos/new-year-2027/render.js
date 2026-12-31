// Renders every poster at 2x: node render.js  ->  renders/<name>_<fmt>.png
const { chromium } = require("playwright");
const path = require("path");
const JOBS = [["shelf", "post", 1350], ["shelf", "story", 1920], ["taxwise", "post", 1350], ["taxwise", "story", 1920]];
const only = process.argv[2];
(async () => {
  const browser = await chromium.launch();
  for (const [name, fmt, h] of JOBS) {
    if (only && ![name, fmt, `${name}_${fmt}`].includes(only)) continue;   // node render.js [shelf|taxwise|post|story|shelf_post...]
    const page = await browser.newPage({ viewport: { width: 1080, height: h }, deviceScaleFactor: 2 });
    page.on("pageerror", (e) => console.error(name, fmt, "page error:", e.message));
    await page.goto("file://" + path.join(__dirname, name + ".html") + "?fmt=" + fmt);
    await page.waitForFunction(() => window.__ready === true, null, { timeout: 20000 });
    const out = path.join(__dirname, "renders", `${name}_${fmt}.png`);
    await page.screenshot({ path: out });
    console.log("rendered", path.relative(__dirname, out));
    await page.close();
  }
  await browser.close();
})();
