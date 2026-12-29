// cover.js 1 3.7 -> ../cover.jpg (scene 1 moved down so the 3:4 profile grid crop keeps the title)
const { chromium } = require("playwright"); const http = require("http"), fs = require("fs"), path = require("path");
(async () => {
  const [n, ...ts] = process.argv.slice(2); const dir = path.join(__dirname, "build/s" + n);
  const srv = http.createServer((q, r) => fs.readFile(path.join(dir, q.url === "/" ? "index.html" : q.url), (e, d) => { r.writeHead(e ? 404 : 200, { "content-type": q.url === "/" ? "text/html" : q.url.endsWith(".css") ? "text/css" : q.url.endsWith(".js") ? "text/javascript" : "image/" + (q.url.endsWith("jpg") ? "jpeg" : "png") }); r.end(d); })).listen(0);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on("pageerror", (e) => console.log("ERR s" + n, e.message)); p.on("console", (m) => /warn|error/.test(m.type()) && console.log("s" + n, m.text()));
  await p.goto("http://localhost:" + srv.address().port + "/"); await p.addStyleTag({content:".grade{transform:translateY(90px)}.frame{background:none}"});
  await p.evaluate(() => { document.querySelector("#t3").textContent = "IS A PLACE"; });
  for (const t of ts) { await p.evaluate((t) => { const T = Object.values(window.__timelines)[0]; T.seek(t); }, +t); await p.waitForTimeout(60); await p.screenshot({ path: __dirname+"/../cover.jpg", type: "jpeg", quality: 93 }); }
  await b.close(); srv.close();
})();
