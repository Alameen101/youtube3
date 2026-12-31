// Pages of the book as pictures, some of them filled in by hand (example answers, in a handwriting font). Usage: node shot.js pen.html OUTDIR
const {chromium} = require('playwright'), fs = require('fs'), path = require('path');
const HAND = {
  p18: {'Who had the rack above yours?': 'Miller. Ohio. Snored.', 'And the one below?': 'Kowalski. Never said a word.', 'Who snored?': 'Miller', 'How many slept in there?': 'about 60', 'What was right next to your head?': 'A steam pipe. It knocked all night.',
        'What did you hide, and where?': ['Cookies from my mother, behind the pipe.', 'Miller found them.'], 'How did you stay in when she rolled?': 'One arm through the chain.', 'What woke you up, apart from the loudspeaker?': ['Miller.'], tick: ['My rack: Middle']},
  p19: {'Mid watch, 0000 to 0400: what I did': 'On watch. Engine room.', 'Morning watch, 0400 to 0800: what I did': 'Two hours of sleep', 'Forenoon watch, 0800 to 1200: what I did': 'Painting, as always.', 'Afternoon watch, 1200 to 1600: what I did': 'On watch again', 'First dog watch, 1600 to 1800: what I did': 'Chow line', 'Second dog watch, 1800 to 2000: what I did': 'Cards', 'Evening watch, 2000 to 2400: what I did': 'My rack',
        'Reveille was at': '0600', 'Taps was at': '2200', 'The longest I ever went without sleep:': '40 hours', 'What did you do in the hour that was really yours?': ['Sat on the fantail and watched the water.'],
        'When was the ship at her most beautiful?': ['Four in the morning, coming off watch.', 'No moon. The wake was glowing.'],
        wheel: 'WWWWSSCKKKKKWWWWFCFFSSSS'},
  p26: {'Name': 'Kelly', 'Rate': 'MMC', 'What we called the chief when nobody listened': 'the Voice', 'The first order I got': '“Take that hat off. No. Put it back on. Straight.”', 'The sentence the chief said every day': ['“Who told you to stop?”'], 'How could you tell that the chief was angry?': ['He got quiet.'],
        'When did the chief stand up for you?': ['The night I overslept my watch. He told the officer', 'it was his mistake. It wasn’t.'], 'What did you learn there that you still use?': ['Do it right, then you do it once.'], 'If the chief walked in right now, what would you say?': ['I would stand up first.']},
};
const COL = {S: '#6f8fc4', W: '#d0675c', K: '#e3b64c', C: '#78a86c', F: '#ffffff'};
(async () => { const [,, inp, out] = process.argv, b = await chromium.launch(), p = await b.newPage({viewport: {width: 816, height: 1056}, deviceScaleFactor: 2.4});
  await p.goto('file://' + path.resolve(inp)); await p.waitForFunction('window.ready'); await p.waitForTimeout(150);
  const snap = async (id, name) => (await p.$('#' + id)).screenshot({path: `${out}/${name}.png`});
  for (const n of [1, 2, 4, 6, 7, 9, 12, 13, 14, 16, 18, 19, 20, 21, 22, 23, 24, 26, 27, 28, 29, 32, 34, 35, 36, 38, 41, 42, 44, 45, 47]) await snap('p' + n, 'page' + String(n).padStart(2, '0'));
  await p.evaluate(({HAND, COL}) => {
    const put = (el, t, top, left, size) => { const s = document.createElement('span'); s.textContent = t; s.style.cssText = `position:absolute;left:${left}px;top:${top}px;font:400 ${size}px/1 Hand,Kalam;color:#1d3f94;white-space:nowrap;transform:rotate(${(Math.random() * 1.2 - .8).toFixed(2)}deg);transform-origin:0 100%;letter-spacing:.2px;z-index:5`; el.appendChild(s); };
    for (const [id, H] of Object.entries(HAND)) { const pg = document.getElementById(id), a = pg.getBoundingClientRect(); pg.style.position = 'relative';
      for (const e of pg.querySelectorAll('[data-f]')) { const v = H[e.dataset.f], r = e.getBoundingClientRect();
        if (H.tick && H.tick.includes(e.dataset.f)) put(pg, '✓', r.top - a.top - 9, r.left - a.left + 1, 32);
        if (!v) continue; (Array.isArray(v) ? v : [v]).forEach((t, i) => { const y = Array.isArray(v) ? r.top - a.top + 36 * (i + 1) : r.bottom - a.top; put(pg, t, y - 25, r.left - a.left + 8 + Math.random() * 8, 25); }); }
      if (H.wheel) { [...pg.querySelectorAll('.w1')].forEach((e, i) => { e.style.fill = COL[H.wheel[i]]; e.style.fillOpacity = .82; }); [...pg.querySelectorAll('.colors i')].forEach((e, i) => { e.style.background = COL['SWKCF'[i]]; }); } }
  }, {HAND, COL});
  await p.waitForTimeout(200); for (const id of Object.keys(HAND)) await snap(id, 'hand' + id.slice(1)); await b.close(); })();
