// pdf_v7.mjs — report/v7/rapport-v7.html → report/rapport-grandcanal-v7.pdf (A3 paysage), et une vignette PNG par page dans report/v7/apercu/
import { chromium } from 'file:///C:/GITHUB/code-runner/node_modules/playwright/index.mjs';
import { pathToFileURL } from 'url'; import path from 'path'; import fs from 'fs';
const ICI = path.dirname(new URL(import.meta.url).pathname).replace(/^\/([A-Z]:)/, '$1');
const src = process.argv[3] ? path.resolve(process.argv[3]) : path.join(ICI, '..', 'report', 'v7', 'rapport-v7.html'), out = path.join(ICI, '..', 'report', process.argv[2] || 'rapport-grandcanal-v7.pdf');
const b = await chromium.launch({ channel: 'msedge' }).catch(() => chromium.launch());
const p = await b.newPage();
await p.goto(pathToFileURL(src).href, { waitUntil: 'load' });
await p.pdf({ path: out, width: '420mm', height: '297mm', printBackground: true, preferCSSPageSize: true });
await b.close(); console.log(out, fs.statSync(out).size);
