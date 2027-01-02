// The six store pictures, 1920 x 1080. Usage: node pictures.js OUTDIR
const {chromium} = require('playwright'), fs = require('fs'), path = require('path');
const NAMES = ['1_cover', '2_inside', '3_pages', '4_two_files', '5_family', '6_what_you_get'];
(async () => { const D = __dirname, out = process.argv[2], row = l => l.map(n => `<img src="tex/page${String(n).padStart(2, '0')}.png">`).join('');
  const h = fs.readFileSync(D + '/pictures.html', 'utf8').replace('@@ROW1@@', row([6, 9, 12, 14, 16, 20])).replace('@@ROW2@@', row([22, 24, 28, 29, 35, 36])); fs.writeFileSync(D + '/_pictures.html', h);
  const b = await chromium.launch(), p = await b.newPage({viewport: {width: 1920, height: 1080}}); p.on('requestfailed', r => console.log('missing', r.url())); await p.goto('file://' + D + '/_pictures.html'); await p.evaluate('document.fonts.ready'); await p.waitForTimeout(300);
  for (let i = 0; i < 6; i++) await (await p.$('#k' + (i + 1))).screenshot({path: `${out}/${NAMES[i]}.jpg`, type: 'jpeg', quality: 91}); await b.close(); console.log('ok'); })();
