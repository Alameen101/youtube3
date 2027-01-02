// Turns SVG files into PNG pictures with Chromium (so that fonts, blurs and gradients come out right). Usage: node shot.js FONT_DIR IN.svg OUT.png [W H] [IN OUT W H ...] ; transparent background
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
(async () => {
  const [fd, ...a] = process.argv.slice(2); const faces = fs.readdirSync(fd).filter(f => f.endsWith('.woff2') || f.endsWith('.ttf')).map(f => `@font-face{font-family:'${f.replace(/\.[^.]+$/, '')}';src:url(data:font/${f.endsWith('ttf') ? 'ttf' : 'woff2'};base64,${fs.readFileSync(path.join(fd, f)).toString('base64')})}`).join('\n');
  const b = await chromium.launch(); const jobs = []; for (let i = 0; i < a.length; i += 4) jobs.push(a.slice(i, i + 4)); let n = 0;
  const work = async () => { const p = await b.newPage(); while (n < jobs.length) { const [i, o, w, h] = jobs[n++]; await p.setViewportSize({ width: +w, height: +h }); await p.setContent(`<style>${faces} body{margin:0;background:transparent} svg{display:block;width:${w}px;height:${h}px}</style>` + fs.readFileSync(i, 'utf8')); await p.evaluate(() => document.fonts.ready.then(() => Promise.all([...document.fonts].map(f => f.load().catch(() => 0))))); await p.waitForTimeout(150); await p.screenshot({ path: o, omitBackground: true }); } };
  await Promise.all([work(), work(), work()]); await b.close();
})();
