// svg2png.mjs — rastérise des SVG en PNG avec Playwright (Chromium/Edge). Usage : node svg2png.mjs <scale> <a.svg> [<b.svg> …]
import fs from 'fs';
import { chromium } from 'file:///C:/GITHUB/code-runner/node_modules/playwright/index.mjs';
const [scale, ...files] = process.argv.slice(2);
const b = await chromium.launch({ channel: 'msedge' }).catch(() => chromium.launch());
for (const f of files) {
  const svg = fs.readFileSync(f, 'utf8'); const m = /width="([\d.]+)" height="([\d.]+)"/.exec(svg);
  const p = await b.newPage({ viewport: { width: Math.ceil(+m[1]), height: Math.ceil(+m[2]) }, deviceScaleFactor: +scale });
  await p.setContent('<html><body style="margin:0">' + svg + '</body></html>');
  await p.screenshot({ path: f.replace(/\.svg$/, '.png'), clip: { x: 0, y: 0, width: +m[1], height: +m[2] } });
  await p.close(); console.log(f.replace(/\.svg$/, '.png'));
}
await b.close();
