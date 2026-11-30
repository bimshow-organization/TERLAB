// Note A3 « Simulation des surfaces » FJT Mille Roches — réponse à la présentation Konseyali du 11/11/2026
import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const [, , metricsFile, outDir] = process.argv;
const M = JSON.parse(fs.readFileSync(metricsFile, 'utf8'));
const PL = 'C:/GITHUB/code-runner/docs/bve-pro/planches';
fs.mkdirSync(outDir, { recursive: true });
const f1 = v => (Math.round(v * 10) / 10).toLocaleString('fr-FR', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const f2 = v => (Math.round(v * 100) / 100).toLocaleString('fr-FR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const f0 = v => Math.round(v).toLocaleString('fr-FR');
const pc = (a, b) => { const p = (a - b) / b * 100; return (p > 0 ? '+' : p < 0 ? '−' : '') + Math.abs(p).toLocaleString('fr-FR', { maximumFractionDigits: 1, minimumFractionDigits: 1 }) + ' %'; };
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
const C = Object.fromEntries(M.cas.map(c => [c.k, c])), REF = C.ref;

// ---------- page 1 : tableau ----------
const DESC = {
  ref: { t: 'Ind 1 · dessin actuel', s: '50 T1 · 7 T1 bis · 3 T2', u: ['T1 20,5 m²', 'T1 bis 32,4 m²', 'T2 46,2 m²'] },
  p0: { t: 'Retour aux surfaces du programme', s: 'T1 sous 20 m², T1 bis à 30 m²', u: ['T1 18,8 m²', 'T1 bis 30,6 m²', 'T2 46,2 m²'] },
  s1: { t: 'Scénario 1 · Konseyali', s: 'T1 de 16 m²', u: ['T1 15,4 m²', 'T1 bis 32,4 m²', 'T2 46,2 m²'] },
  s2: { t: 'Scénario 2 · Konseyali', s: '7 T1 bis → T1 25 m², 3 T2 → T1 bis 30 m²', u: ['T1 20,5 m² (×50)', 'T1 25,2 m² (×7)', 'T1 bis 30,8 m² (×3)'] },
  s3: { t: 'Scénario 3 · Konseyali', s: 'réductions cumulées', u: ['T1 15,4 m² (×50)', 'T1 25,2 m² (×7)', 'T1 bis 30,8 m² (×3)'] },
};
// T1 dessinables : sans entrée (variante MGA) le séjour-cuisine vaut W × 5,70 − salle d'eau
const T1SE = { ref: 16.2, p0: 14.85, s1: 12.35, s2: 16.2, s3: 12.35 };
const ligne = k => { const c = C[k], d = DESC[k];
  return `<tr class="${k === 'ref' ? 'ref' : ''}"><th><b>${d.t}</b><span>${d.s}</span></th>
  <td class="u">${d.u.join('<br>')}</td>
  <td class="n">${f0(c.shab)} m²${k === 'ref' ? '' : `<span>${pc(c.shab, REF.shab)}</span>`}</td>
  <td class="n">${f0(c.varangues)} m²${k === 'ref' ? '' : `<span>${pc(c.varangues, REF.varangues)}</span>`}</td>
  <td class="n">${f0(c.construite)} m²${k === 'ref' ? '' : `<span>${pc(c.construite, REF.construite)}</span>`}</td>
  <td class="n">${f1(c.longueur)} m${k === 'ref' ? '' : `<span>${pc(c.longueur, REF.longueur)}</span>`}</td>
  <td class="n">${f1(T1SE[k])} m²<span class="${T1SE[k] >= 14 ? 'ok' : 'ko'}">${T1SE[k] >= 14 ? '≥ 14 m²' : 'sous 14 m²'}</span></td></tr>`; };

const page1 = `<section class="page">
<header><div><p class="sur">FJT Mille Roches · BH 513 · Saint-André</p><h1>Simulation des surfaces des logements</h1>
<p class="chapo">Les trois scénarios de réduction de la présentation Konseyali du 11 novembre 2026, dessinés sur le scénario retenu de l'indice 1, avec un retour aux surfaces du programme. Mêmes bâtiments, mêmes noyaux, 60 logements dans tous les cas : seules les largeurs des logements changent, les bâtiments raccourcissent d'autant.</p></div>
<div class="cart">mgA · Mathias Giraud Architecture<br>Esquisse · 16/11/2026<br>Calcul BVE (plans régénérés)</div></header>
<table class="cmp"><thead><tr><th>Cas</th><th>Logements</th><th>SHAB des logements</th><th>Varangues</th><th>Surface de dalles<small>étages, coursives et varangues comprises</small></th><th>Longueur des 4 bâtiments</th><th>Séjour-cuisine du T1<small>variante sans entrée, p. 2</small></th></tr></thead>
<tbody>${['ref', 'p0', 's1', 's2', 's3'].map(ligne).join('')}</tbody></table>
<div class="cols">
<div class="bloc"><h2>Ce que montrent les plans</h2><ol>
<li><b>Revenir au programme suffit à passer sous le seuil des 20 m².</b> Les T1 du dessin font 20,5 m² (3,60 × 5,70 m) : ramenés à 3,30 m de large, ils font 18,8 m², les T1 bis 30,6 m². C'est −7 % de SHAB et −6 % de dalles, sans changer de typologie.</li>
<li><b>Sous 20 m², le T1 se dessine sans entrée</b> : porte palière directement dans le séjour, cuisine ouverte. Le séjour-cuisine garde 14,8 m² à 18,8 m² habitables. À 16 m² (2,70 m de large), il tombe à 12,3 m² : au-dessus du minimum de décence (9 m²), en dessous du repère de 14 m² que nous appliquons aux séjours.</li>
<li><b>Le scénario 2 ne gagne presque rien en surface</b> (−7 %, comme le retour au programme) et supprime les trois T2, seuls logements à pièce séparée pour un parent et son enfant.</li>
<li><b>Les surfaces bâties baissent un peu moins vite que la SHAB</b> : −16 % de dalles pour −18 % de SHAB au scénario 1, −22 % pour −25 % au scénario 3. Noyaux, escaliers, rez-de-chaussée, VRD, stationnement et foncier ne baissent pas : l'effet sur le coût, donc sur la redevance, sera plus faible que ces pourcentages.</li>
</ol></div>
<div class="bloc"><h2>Points à vérifier avant de retenir un scénario</h2><ul>
<li><b>Rez-de-chaussée.</b> Les communs du FJT, le pôle administratif et la micro-crèche sont sous les bâtiments A et B. En raccourcissant les étages, le rez de A et B passe de 605 m² (ind 1) à 460 m² (scénario 3) pour un programme inchangé : le rez devra rester plus long que les étages, ce qui réduit encore le gain.</li>
<li><b>Stationnement.</b> 33 places pour 33 à 34 requises dans les quatre cas : les bâtiments plus courts libèrent un peu de cour, sans place supplémentaire.</li>
<li><b>Salles d'eau adaptables.</b> À 2,70 m de large, la salle d'eau fait 1,60 × 1,90 m : le cercle de 1,50 m tient, sans marge. À confirmer avec le contrôleur technique.</li>
<li><b>Catégories de redevance.</b> Les surfaces retenues ici (T1 18,8 m², T1 bis 30,6 m², T2 46,2 m²) restent au-dessus des seuils de 30 et 46 m² ; le T1 passe de T1' à T1.</li>
</ul>
<p class="note">Surfaces mesurées sur les plans du moteur BVE (SHAB des logements, varangues de 3,00 m de profondeur). Les surfaces de dalles comptent tous les niveaux des quatre bâtiments, coursives et varangues comprises. Esquisse : chiffres à confirmer en phase de conception.</p></div>
</div></section>`;

// ---------- page 2 : T1 sans entrée ----------
function t1SansEntree(W, opts) {
  const D = 5.7, V = 3.0, s = 46, ox = 70, oy = 54, X = x => ox + x * s, Y = y => oy + y * s;
  const ws = opts.ws, ds = opts.ds, Lk = opts.lk, sdb = ws * ds, sej = W * D - sdb;
  const bed = opts.bed;
  let g = '';
  g += `<rect x="${X(0)}" y="${Y(D)}" width="${W * s}" height="${V * s}" fill="#dcebd3"/>`;
  g += `<rect x="${X(0)}" y="${Y(0)}" width="${W * s}" height="${D * s}" fill="#f6dfba"/>`;
  g += `<rect x="${X(0)}" y="${Y(0)}" width="${ws * s}" height="${ds * s}" fill="#c9d6df"/>`;
  // cuisine linéaire
  g += `<rect x="${X(W - 0.62)}" y="${Y(ds + 0.15)}" width="${0.62 * s}" height="${Lk * s}" fill="#fff" stroke="#555" stroke-width="1"/>`;
  g += `<rect x="${X(W - 0.5)}" y="${Y(ds + 0.35)}" width="${0.38 * s}" height="${0.5 * s}" fill="none" stroke="#555" stroke-width=".8" rx="3"/>`;
  g += `<circle cx="${X(W - 0.31)}" cy="${Y(ds + 0.15 + Lk - 0.4)}" r="${0.11 * s}" fill="none" stroke="#555" stroke-width=".8"/><circle cx="${X(W - 0.31)}" cy="${Y(ds + 0.15 + Lk - 0.75)}" r="${0.11 * s}" fill="none" stroke="#555" stroke-width=".8"/>`;
  // appareils salle d'eau : douche, lavabo, wc
  g += `<rect x="${X(0.08)}" y="${Y(0.08)}" width="${0.9 * s}" height="${0.9 * s}" fill="none" stroke="#555" stroke-width=".8"/><line x1="${X(0.08)}" y1="${Y(0.08)}" x2="${X(0.98)}" y2="${Y(0.98)}" stroke="#555" stroke-width=".6"/>`;
  g += `<rect x="${X(ws - 0.55)}" y="${Y(0.08)}" width="${0.45 * s}" height="${0.65 * s}" fill="none" stroke="#555" stroke-width=".8" rx="8"/>`;
  g += `<rect x="${X(0.12)}" y="${Y(ds - 0.5)}" width="${0.55 * s}" height="${0.4 * s}" fill="none" stroke="#555" stroke-width=".8" rx="6"/>`;
  g += `<circle cx="${X(ws / 2 + 0.15)}" cy="${Y(ds / 2 + 0.1)}" r="${0.75 * s}" fill="none" stroke="#2a74b8" stroke-width=".8" stroke-dasharray="4 3"/>`;
  // lit et table
  g += `<rect x="${X(0.05)}" y="${Y(D - 0.15 - bed[1])}" width="${bed[0] * s}" height="${bed[1] * s}" fill="#fff" stroke="#777" stroke-width=".8"/><rect x="${X(0.12)}" y="${Y(D - 0.15 - bed[1] + 0.08)}" width="${(bed[0] - 0.14) * s}" height="${0.35 * s}" fill="none" stroke="#999" stroke-width=".6" rx="4"/>`;
  g += `<rect x="${X(W - 0.95)}" y="${Y(D - 1.1)}" width="${0.75 * s}" height="${0.75 * s}" fill="#fff" stroke="#777" stroke-width=".8" rx="3"/>`;
  // cercle de giration du séjour
  // murs
  g += `<rect x="${X(0)}" y="${Y(0)}" width="${W * s}" height="${(D + V) * s}" fill="none" stroke="#1c1c1c" stroke-width="3.2"/>`;
  g += `<line x1="${X(0)}" y1="${Y(D)}" x2="${X(W)}" y2="${Y(D)}" stroke="#1c1c1c" stroke-width="2.4"/>`;
  g += `<path d="M${X(ws)} ${Y(0)} V${Y(ds)} H${X(0)}" fill="none" stroke="#1c1c1c" stroke-width="1.8"/>`;
  // porte de la salle d'eau (dans le séjour)
  const dx = Math.min(ws - 0.85, 0.75); g += `<line x1="${X(dx)}" y1="${Y(ds)}" x2="${X(dx + 0.8)}" y2="${Y(ds)}" stroke="#f6dfba" stroke-width="3"/><path d="M${X(dx)} ${Y(ds)} A${0.8 * s} ${0.8 * s} 0 0 0 ${X(dx + 0.8)} ${Y(ds + 0.8)} L${X(dx)} ${Y(ds + 0.8)}" fill="none" stroke="#666" stroke-width=".8"/>`;
  // porte palière 1,00 m (sur la coursive) ouvrant dans le séjour
  const px = ws + 0.05; g += `<line x1="${X(px)}" y1="${Y(0)}" x2="${X(px + 1.0)}" y2="${Y(0)}" stroke="#fff" stroke-width="4"/><path d="M${X(px)} ${Y(0)} L${X(px)} ${Y(1.0)} A${1.0 * s} ${1.0 * s} 0 0 0 ${X(px + 1.0)} ${Y(0)}" fill="none" stroke="#666" stroke-width=".8"/>`;
  g += `<rect x="${X(px)}" y="${Y(0) - 4}" width="${1.0 * s}" height="4" fill="#c0392b"/>`;
  // porte-fenêtre
  g += `<line x1="${X(0.45)}" y1="${Y(D)}" x2="${X(W - 0.45)}" y2="${Y(D)}" stroke="#1f6fb2" stroke-width="5"/>`;
  // textes
  const T = (x, y, t, o = {}) => `<text x="${x}" y="${y}" font-size="${o.fs || 13}" text-anchor="${o.a || 'middle'}" fill="${o.c || '#222'}" font-weight="${o.w || 400}">${esc(t)}</text>`;
  g += T(X(ws / 2), Y(ds / 2) - 2, 'SdE + WC', { fs: 11 }) + T(X(ws / 2), Y(ds / 2) + 12, f2(sdb) + ' m²', { fs: 11, c: '#444' });
  g += T(X((W - 0.62) / 2), Y(ds + 1.25), 'Séjour-cuisine', { fs: 13, w: 600 }) + T(X((W - 0.62) / 2), Y(ds + 1.25) + 16, f2(sej) + ' m²', { fs: 13 });
  g += T(X(W / 2), Y(D + V / 2), 'Varangue', { fs: 12 }) + T(X(W / 2), Y(D + V / 2) + 15, f2(W * V) + ' m²', { fs: 12, c: '#444' });
  g += T(X(px + 0.5), Y(0) - 10, 'porte palière 1,00', { fs: 10, c: '#c0392b' });
  g += `<text x="${X(W - 0.31)}" y="${Y(ds + 0.15 + Lk / 2)}" font-size="9.5" fill="#555" text-anchor="middle" transform="rotate(-90 ${X(W - 0.31)} ${Y(ds + 0.15 + Lk / 2)})" dy="-14">cuisine ${f2(Lk)} m</text>`;
  // cotes
  g += `<line x1="${X(0)}" y1="${Y(D + V) + 22}" x2="${X(W)}" y2="${Y(D + V) + 22}" stroke="#555"/>` + T(X(W / 2), Y(D + V) + 38, f2(W) + ' m', { fs: 13 });
  g += `<line x1="${X(0) - 22}" y1="${Y(0)}" x2="${X(0) - 22}" y2="${Y(D)}" stroke="#555"/>` + `<text x="${X(0) - 30}" y="${Y(D / 2)}" font-size="12" text-anchor="middle" transform="rotate(-90 ${X(0) - 30} ${Y(D / 2)})">5,70 m</text>`;
  g += T(X(W / 2), 22, 'coursive', { fs: 11, c: '#777' });
  const Wpx = ox + W * s + 40, H = oy + (D + V) * s + 50;
  return { svg: `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${Wpx} ${H}" width="${Wpx}" height="${H}" font-family="Inter, Arial, sans-serif">${g}</svg>`, sdb, sej, shab: W * D, W };
}
const cellules = [
  { titre: 'T1 actuel sans entrée', sous: 'largeur de l’ind 1', W: 3.6, o: { ws: 2.4, ds: 1.8, lk: 2.4, bed: [1.4, 1.9] } },
  { titre: 'T1 sous 20 m²', sous: 'retour au programme', W: 3.3, o: { ws: 2.2, ds: 1.8, lk: 2.4, bed: [1.4, 1.9] } },
  { titre: 'T1 de 16 m²', sous: 'scénarios 1 et 3', W: 2.7, o: { ws: 1.6, ds: 1.9, lk: 1.8, bed: [0.9, 1.9] } },
].map(c => ({ ...c, ...t1SansEntree(c.W, c.o) }));
const lireSvg = f => fs.readFileSync(f, 'utf8').replace(/<\?xml[^>]*>/, '');
const appRef = lireSvg(`${PL}/standre-bh513-fjt-surf-ref/pieces/appartement-T1s.svg`);
const appBis = lireSvg(`${PL}/standre-bh513-fjt-surf-s2/pieces/appartement-T1bis.svg`);
const page2 = `<section class="page">
<header><div><p class="sur">FJT Mille Roches · Simulation des surfaces · 2/3</p><h1>Le T1 sous 20 m² : sans entrée, cuisine ouverte</h1>
<p class="chapo">Dans le T1 de l'indice 1, l'entrée prend 2,16 m². Sans entrée, la porte palière ouvre dans le séjour et la cuisine est ouverte le long du mur : la surface de l'entrée revient au séjour. C'est ce qui permet de descendre sous 20 m² en gardant un séjour habitable.</p></div>
<div class="cart">Échelle 1/50 environ<br>Varangue de 3,00 m<br>Cercles de 1,50 m en tirets</div></header>
<div class="cells">
<figure class="eng"><figcaption><b>T1 de l'ind 1</b><span>avec entrée · 20,5 m²</span></figcaption>${appRef}</figure>
${cellules.map(c => `<figure><figcaption><b>${c.titre}</b><span>${c.sous} · ${f1(c.shab)} m² habitables</span></figcaption>${c.svg}
<table class="pc"><tr><td>Séjour-cuisine</td><td>${f2(c.sej)} m²</td><td class="${c.sej >= 14 ? 'ok' : 'ko'}">${c.sej >= 14 ? '≥ 14 m²' : 'sous 14 m²'}</td></tr><tr><td>Salle d'eau + WC</td><td>${f2(c.sdb)} m²</td><td class="ok">≥ 3 m²</td></tr><tr><td>Varangue</td><td>${f2(c.W * 3)} m²</td><td></td></tr></table></figure>`).join('')}
</div>
<div class="cols bas">
<div class="bloc"><h2>Lecture</h2><ul>
<li><b>18,8 m² (3,30 m)</b> : séjour-cuisine de 14,85 m², comparable à celui d'aujourd'hui (14,04 m² avec entrée). La perte d'usage est faible : c'est la piste que nous recommandons pour passer sous 20 m².</li>
<li><b>15,4 m² (2,70 m)</b> : séjour-cuisine de 12,35 m², lit d'une place, cuisine de 1,80 m, salle d'eau de 1,60 m de large. Habitable mais minimal pour des séjours de plusieurs mois.</li>
<li>Sans entrée, la porte palière donne directement sur le séjour : la vue depuis la coursive se règle par l'orientation de la porte et un écran au droit de la cuisine.</li></ul></div>
<figure class="eng petit"><figcaption><b>Ancien T2 ramené à 30 m²</b><span>scénario 2 · plan du moteur, conforme</span></figcaption>${appBis}</figure>
</div></section>`;

// ---------- page 3 : étages courants ----------
const COUL = { T1s: '#f6dfba', T1: '#f6dfba', T1bis: '#efc28f', T2: '#e2a06e' };
function plan(cas, ref) {
  const pts = [];
  const tf = (b) => { const a = b.az * Math.PI / 180, u = [Math.sin(a), -Math.cos(a)], v = [Math.cos(a), Math.sin(a)], P0 = [b.at.x - u[0] * b.len / 2 - v[0] * b.depth / 2, b.at.z - u[1] * b.len / 2 - v[1] * b.depth / 2];
    return (x, y) => [P0[0] + u[0] * x + v[0] * y, P0[1] + u[1] * x + v[1] * y]; };
  const poly = (T, x, y, w, d) => [T(x, y), T(x + w, y), T(x + w, y + d), T(x, y + d)];
  const items = [];
  const niv = b => b.niveaux[Math.min(2, b.niveaux.length - 1)];
  for (const b of ref.blocs) { const T = tf(b), n = niv(b); const xs = n.contour.map(p => p.x), ys = n.contour.map(p => p.y); const p = poly(T, Math.min(...xs), Math.min(...ys), Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys)); pts.push(...p); items.push({ p, k: 'ref' }); }
  for (const b of cas.blocs) { const T = tf(b), n = niv(b);
    for (const q of n.circs) { const p = poly(T, q.x, q.y, q.w, q.d); pts.push(...p); items.push({ p, k: q.type === 'escalier' ? 'esc' : 'circ' }); }
    for (const r of n.rooms) { const p = poly(T, r.x, r.y, r.w, r.d); pts.push(...p); items.push({ p, k: r.logt ? 'logt' : r.type === 'varangue' ? 'var' : 'autre', typo: r.typo }); }
    const xs = n.contour.map(p => p.x), ys = n.contour.map(p => p.y); items.push({ p: poly(T, Math.min(...xs), Math.min(...ys), Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys)), k: 'contour' });
    const c = T(b.len / 2, b.depth / 2); items.push({ t: f1(b.len) + ' m', c, az: b.az }); }
  return { items, pts };
}
const allPts = []; const plans = ['ref', 'p0', 's1', 's2', 's3'].map(k => { const p = plan(C[k], REF); allPts.push(...p.pts); return { k, ...p }; });
const minX = Math.min(...allPts.map(p => p[0])) - 3, maxX = Math.max(...allPts.map(p => p[0])) + 3, minY = Math.min(...allPts.map(p => p[1])) - 3, maxY = Math.max(...allPts.map(p => p[1])) + 3;
const sc = 7.2, Wv = (maxX - minX) * sc, Hv = (maxY - minY) * sc;
const svgPlan = pl => { const P = p => p.map(q => `${((q[0] - minX) * sc).toFixed(1)},${((q[1] - minY) * sc).toFixed(1)}`).join(' ');
  let g = '';
  for (const it of pl.items) {
    if (it.t) { const rot = ((it.az % 180) + 180) % 180 - 90; g += `<text x="${((it.c[0] - minX) * sc).toFixed(1)}" y="${((it.c[1] - minY) * sc).toFixed(1)}" font-size="11" font-weight="700" text-anchor="middle" dominant-baseline="middle" fill="#1c1c1c" stroke="#fff" stroke-width="3" paint-order="stroke" transform="rotate(${rot} ${((it.c[0] - minX) * sc).toFixed(1)} ${((it.c[1] - minY) * sc).toFixed(1)})">${it.t}</text>`; continue; }
    const st = { ref: 'fill="none" stroke="#c0392b" stroke-width="1.2" stroke-dasharray="4 3"', circ: 'fill="#e4e1db" stroke="none"', esc: 'fill="#9c948a" stroke="none"', var: 'fill="#d5e8cb" stroke="#fff" stroke-width=".6"', logt: `fill="${COUL[it.typo] || '#f6dfba'}" stroke="#fff" stroke-width=".8"`, autre: 'fill="#cfdbe4" stroke="#fff" stroke-width=".6"', contour: 'fill="none" stroke="#1c1c1c" stroke-width="1.4"' }[it.k];
    g += `<polygon points="${P(it.p)}" ${st}/>`;
  }
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${Wv.toFixed(0)} ${Hv.toFixed(0)}" font-family="Inter, Arial, sans-serif">${g}<g transform="translate(${(Wv - 22).toFixed(0)},18)"><path d="M0 -12 L6 6 L0 2 L-6 6 Z" fill="#1c1c1c"/><text y="20" font-size="10" text-anchor="middle">N</text></g></svg>`; };
const page3 = `<section class="page">
<header><div><p class="sur">FJT Mille Roches · Simulation des surfaces · 3/3</p><h1>Effet sur les bâtiments : étage R+2</h1>
<p class="chapo">Les noyaux et les raccords entre bâtiments restent en place ; les bâtiments raccourcissent par leurs bouts libres. En tirets rouges, le contour de l'indice 1. Longueur de chaque bâtiment indiquée sur son axe.</p></div>
<div class="cart"><span class="lg" style="background:#f6dfba"></span>T1 <span class="lg" style="background:#efc28f"></span>T1 bis <span class="lg" style="background:#e2a06e"></span>T2<br><span class="lg" style="background:#d5e8cb"></span>varangue <span class="lg" style="background:#e4e1db"></span>coursive <span class="lg" style="background:#9c948a"></span>escalier</div></header>
<div class="plans">${plans.map(pl => `<figure><figcaption><b>${DESC[pl.k].t}</b><span>${f1(C[pl.k].longueur)} m de bâtiments · ${f0(C[pl.k].construite)} m² de dalles</span></figcaption>${svgPlan(pl)}</figure>`).join('')}
<div class="bloc mini"><h2>Lecture</h2><p>Le scénario 3 raccourcit les bâtiments de 22 m au total (−22 %), mais le rez-de-chaussée garde son programme : il ne raccourcit pas d'autant.</p><p>Le retour au programme (−5,4 m) et le scénario 2 (−7,8 m) donnent un gain voisin ; seul le premier garde les trois T2.</p><p class="note">Scénario retenu de l'indice 1, niveau R+2. Bâtiments A et A' à l'est, B et B' à l'ouest.</p></div></div>
</section>`;

const css = `@page{size:420mm 297mm;margin:0}*{box-sizing:border-box}body{margin:0;font-family:Inter,Arial,sans-serif;color:#1c1c1c;background:#fff}
.page{width:420mm;height:297mm;padding:12mm 16mm 10mm;page-break-after:always;display:flex;flex-direction:column;gap:7mm;overflow:hidden}
header{display:flex;justify-content:space-between;gap:12mm;border-bottom:2px solid #1c1c1c;padding-bottom:5mm}
.sur{margin:0;font-size:11pt;color:#0f7a6d;font-weight:600;letter-spacing:.02em}h1{margin:1mm 0 2mm;font-size:24pt;line-height:1.1}
.chapo{margin:0;font-size:11.5pt;max-width:250mm;line-height:1.4;color:#333}.cart{font-size:9.5pt;text-align:right;color:#444;line-height:1.6;white-space:nowrap}
table.cmp{width:100%;border-collapse:collapse;font-size:11pt}table.cmp th,table.cmp td{padding:2.6mm 3mm;border-bottom:1px solid #d8d3cb;vertical-align:top;text-align:left}
table.cmp thead th{font-size:9.5pt;color:#555;font-weight:600;border-bottom:1.5px solid #1c1c1c}table.cmp thead small{display:block;font-weight:400;color:#777}
table.cmp tbody th b{display:block;font-size:11.5pt}table.cmp tbody th span{display:block;font-weight:400;color:#666;font-size:9.5pt}
td.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}td.n span{display:block;font-size:9.5pt;color:#0f7a6d}td.u{font-size:10pt;color:#333}
tr.ref{background:#f5f2ec}.ok{color:#2e7d32!important}.ko{color:#b3541e!important}
.cols{display:grid;grid-template-columns:1.15fr 1fr;gap:10mm;flex:1}.bloc h2{font-size:13pt;margin:0 0 2mm;color:#0f7a6d}.bloc ol,.bloc ul{margin:0;padding-left:5mm;font-size:10.5pt;line-height:1.45}.bloc li{margin-bottom:2mm}
.note{font-size:8.5pt;color:#777;line-height:1.4;margin-top:3mm}
.cells{display:grid;grid-template-columns:1.25fr 1fr 1fr 1fr;gap:6mm;align-items:start}
figure{margin:0}figcaption{margin-bottom:2mm}figcaption b{display:block;font-size:12pt}figcaption span{font-size:9.5pt;color:#666}
.cells figure svg{width:100%;height:auto;max-height:118mm}.cells figure.eng svg{max-height:120mm}
table.pc{width:100%;font-size:9.5pt;border-collapse:collapse;margin-top:2mm}table.pc td{padding:1mm 1.5mm;border-bottom:1px solid #e6e1d9}table.pc td:nth-child(2){text-align:right;font-variant-numeric:tabular-nums}table.pc td:last-child{text-align:right}
.bas{grid-template-columns:1.6fr 1fr;flex:1}.eng.petit svg{width:100%;height:auto;max-height:58mm}.cells figure.eng svg{max-height:none}
.plans{display:grid;grid-template-columns:repeat(3,1fr);gap:5mm 8mm;flex:1}.plans figure svg{width:100%;height:auto;max-height:92mm;border:1px solid #e6e1d9}
.lg{display:inline-block;width:10px;height:10px;margin:0 3px 0 10px;vertical-align:middle;border:1px solid #bbb}.mini p{font-size:10.5pt;line-height:1.45;margin:0 0 2mm}`;
const html = `<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>FJT Mille Roches · Simulation des surfaces</title><style>${css}</style></head><body>${page1}${page2}${page3}</body></html>`;
const fHtml = path.join(outDir, 'note-simulation-surfaces.html'); fs.writeFileSync(fHtml, html);
const { chromium } = require('C:/GITHUB/code-runner/node_modules/playwright');
const br = await chromium.launch({ channel: 'msedge' }); const pg = await br.newPage();
await pg.setContent(html, { waitUntil: 'load' }); await pg.pdf({ path: path.join(outDir, 'Note-simulation-surfaces-FJT-MilleRoches-2026-11-16.pdf'), width: '420mm', height: '297mm', printBackground: true, preferCSSPageSize: true });
await pg.setViewportSize({ width: 1587, height: 1123 });
const n = await pg.$$('section.page'); for (let i = 0; i < n.length; i++) await n[i].screenshot({ path: path.join(outDir, `apercu-p${i + 1}.png`) });
await br.close(); console.log('ok', outDir);
