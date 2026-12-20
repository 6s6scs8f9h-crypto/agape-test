const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage();
  for (const L of ['en', 'fr']) {
    const f = path.join(__dirname, `brochure-${L}.html`);
    const errs = [];
    p.removeAllListeners('requestfailed');
    p.on('requestfailed', r => errs.push(r.url()));
    await p.goto('file://' + f, { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    await p.pdf({ path: path.join(__dirname, `out-${L}.pdf`), preferCSSPageSize: true, printBackground: true });
    // overflow check
    const ov = await p.evaluate(() => [...document.querySelectorAll('.page')].map((pg, i) => {
      const r = pg.getBoundingClientRect(); const bad = [];
      pg.querySelectorAll('*').forEach(e => { const q = e.getBoundingClientRect(); if (q.width && (q.bottom > r.bottom + 1 || q.right > r.right + 1) && !e.closest('.full,.bleed,.collage,.c,.ring')) bad.push(e.className || e.tagName); });
      return bad.length ? `p${i + 1}: ${[...new Set(bad)].slice(0, 5)}` : null;
    }).filter(Boolean));
    console.log(L, 'failed:', errs, 'overflow:', ov);
  }
  await b.close();
})();
