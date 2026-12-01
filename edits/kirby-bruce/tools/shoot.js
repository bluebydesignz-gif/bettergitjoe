// Render each HTML page in pages.json to a transparent 1080x1920 PNG.
// usage: node shoot.js pages.json out_dir
const { chromium } = require("playwright");
const fs = require("fs");
(async () => {
  const pages = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
  const out = process.argv[3];
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const [id, html] of Object.entries(pages)) {
    const f = `${out}/${id}.html`;
    fs.writeFileSync(f, html);
    await p.goto("file://" + f, { waitUntil: "load" });
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: `${out}/${id}.png`, omitBackground: true });
  }
  await b.close();
})();
