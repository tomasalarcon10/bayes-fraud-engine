// app/bayes.js against src/bayes.py, then the built page in Chromium.
const fs = require("fs"), path = require("path");
const root = path.resolve(__dirname, "..");
eval(fs.readFileSync(path.join(root, "app/bayes.js"), "utf8"));
const D = JSON.parse(fs.readFileSync(path.join(root, "outputs/app_data.json"), "utf8"));
const P = JSON.parse(fs.readFileSync(path.join(root, "outputs/parity.json"), "utf8"));
let worst = 0, n = 0, cmBad = 0;
P.grid.forEach(g => BY.steps(D.model, g.e, g.prior).forEach((v, i) => { n++; worst = Math.max(worst, Math.abs(v - g.steps[i])); }));
P.confusion.forEach(c => { const r = BY.confusion(D.combos_test, D.model, c.t, c.prior); if (r.tp !== c.tp || r.fp !== c.fp || r.fn !== c.fn || r.tn !== c.tn) cmBad++; });
console.log(`bayes parity: ${n} posterior steps (worst gap ${worst.toExponential(2)}), ${P.confusion.length} confusion matrices (${cmBad} different)`);
(async () => {
  const { chromium } = require("playwright");
  const b = await chromium.launch(process.env.BP ? { executablePath: process.env.BP } : {});
  const p = await b.newPage({ viewport: { width: 1550, height: 950 } });
  const errs = []; p.on("pageerror", e => errs.push(String(e)));
  if (process.env.PLOTLY_JS) await p.route(/cdnjs/, r => r.fulfill({ path: process.env.PLOTLY_JS, contentType: "text/javascript" }));
  await p.goto("file://" + path.join(root, "outputs/bayes_fraud_engine.html"));
  await p.waitForTimeout(1000);
  const r = await p.evaluate(() => window.__set([1, 1, 1, 0], 0.05, 0.5));
  const want = (BY.posterior(D.model, [1, 1, 1, 0], 0.05) * 100).toFixed(2) + "%";
  const cm = BY.confusion(D.combos_test, D.model, 0.5, 0.05);
  await p.click("#e3");
  const after = await p.$eval("#post", e => e.textContent);
  if (process.env.SHOT) await p.screenshot({ path: process.env.SHOT });
  console.log(`browser: posterior ${r.post} (engine ${want}); TP ${r.tp} (engine ${cm.tp}); with a new device too: ${after}; ${errs.length} page errors`);
  await b.close();
  const ok = worst < 1e-15 && cmBad === 0 && r.post === want && r.tp.replace(/,/g, "") === String(cm.tp) && after !== r.post && errs.length === 0;
  console.log(ok ? "PASS" : "FAIL"); process.exit(ok ? 0 : 1);
})();
