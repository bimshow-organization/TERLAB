// FJT Mille Roches — cellule HYBRIDE (idée de Mathias, 30/11/2026) : les pièces de vie dans un rectangle (ou un carré) côté coursive,
// et en façade une bande qui porte la salle d'eau ET la terrasse côte à côte (terrasse dans l'enveloppe, comme la varangue de Kairos 2).
// Deux calages : H1 = SHAB totale à la cible du programme (16 / 25 / 30 m²) ; H2 = pièces de vie carrées de 16 m² (T1), SHAB au-delà.
// Usage : node --no-warnings hybride.mjs <out>   → cellule-hybride-*.svg, hybride.json, comparaison avec les cellules étroite et Kairos
import fs from 'node:fs'; import path from 'node:path';
import { MURS, PROG_V2, CELLULES, largeurPour } from './cellules.mjs';
// appareils sanitaires : moteur houseg-speech (débattement des portes, passage 0,60, espaces d'usage) — jamais placés à la main (30/11, Mathias)
const APP = await import('file:///C:/GITHUB/houseg-speech/engine/mac/collectif/appareils.js');
const OUT = process.argv[2] || '.'; fs.mkdirSync(OUT, { recursive: true });
const r2 = v => Math.round(v * 100) / 100, f2 = v => r2(v).toFixed(2).replace('.', ','), up = (v, t = 0.30) => r2(Math.ceil(v / t - 1e-6) * t);
// terrasse : cahier SEMAC 2023 (T1, T1 bis, T2) ≥ 6 m², plus petite dimension ≥ 1,80 m, en continuité du séjour (30/11 : « 4 m² n'est pas la meilleure solution »)
const CL = 0.07, EP_TERR = 0.20, GAINE = 0.25, TERR_MIN = 6.0, TERR_PROF = 1.80;
const SDB = { T1s: [1.70, 1.70], T1: [2.20, 1.70], T1bis: [2.40, 1.70] };   // T1 H2 : salle d'eau de 1,70 m de large (douche, WC, lavabo posés par appareils.js), la terrasse prend le reste   // salle d'eau dans la bande de façade (largeur, profondeur)

/** Cellule hybride. bande = profondeur de la bande de façade (≥ salle d'eau, ≥ 1,50 pour la terrasse). a = profondeur nette des pièces de vie. */
function hybride(typo, { cibleShab, vieCarree, a: aImpose, bandeMin }) {
  const [sw, sd] = SDB[typo];
  let bande = Math.max(sd, TERR_PROF, bandeMin || 0), terrW = r2(TERR_MIN / bande);
  let w, a;
  if (vieCarree) { w = vieCarree; a = vieCarree; const tw = w - sw - EP_TERR; if (tw * bande < TERR_MIN) { bande = r2(TERR_MIN / tw); } terrW = r2(tw); }
  else { w = r2(sw + EP_TERR + terrW); a = aImpose != null ? aImpose : r2((cibleShab + GAINE - sw * bande) / w);
    if (aImpose != null) { w = r2(Math.max(w, (cibleShab + GAINE - sw * bande) / a)); terrW = r2(w - sw - EP_TERR); } }
  const W = up(w + MURS.separatif), wN = r2(W - MURS.separatif);   // largeur aux axes sur la trame, le surplus va aux pièces de vie et à la terrasse
  terrW = r2(wN - sw - EP_TERR);
  const dN = r2(a + CL + bande), D = r2(dN + MURS.facades);
  const vie = r2(wN * a), sdb = r2(sw * bande), shab = r2(vie + sdb - GAINE), terr = r2(terrW * bande);
  return { typo, W, D, wN, dN, a, bande, sdbW: sw, terrW, vie, sdb, shab, terr };
}

function svg(c, titre) {
  const S = 60, M = 70, X = x => M + x * S, Y = y => M + 40 + y * S, ep = MURS.separatif / 2 * S, ef = MURS.facades / 2 * S, yb = c.a + CL;
  let s = `<svg xmlns="http://www.w3.org/2000/svg" width="${Math.max(c.wN * S + 2 * M + 240, 860)}" height="${c.dN * S + 2 * M + 90}" font-family="Arial" font-size="12"><rect width="100%" height="100%" fill="#fff"/>`;
  s += `<text x="${M}" y="24" font-size="15" font-weight="bold">${titre}</text><text x="${M}" y="42" fill="#555">Largeur aux axes ${f2(c.W)} m · profondeur aux axes ${f2(c.D)} m (coursive → façade, terrasse comprise) · murs : séparatif 0,18, façades 0,20</text>`;
  s += `<rect x="${X(0) - ep}" y="${Y(0) - ef}" width="${c.wN * S + 2 * ep}" height="${c.dN * S + 2 * ef}" fill="#444"/>`;
  // pièces de vie
  s += `<rect x="${X(0)}" y="${Y(0)}" width="${c.wN * S}" height="${c.a * S}" fill="#eef5ff" stroke="#246"/>`;
  // salle d'eau
  s += `<rect x="${X(0)}" y="${Y(yb)}" width="${c.sdbW * S}" height="${c.bande * S}" fill="#e6f4ea" stroke="#264"/>`;
  // mur entre salle d'eau et terrasse, terrasse (extérieure, dans l'enveloppe)
  s += `<rect x="${X(c.sdbW)}" y="${Y(yb)}" width="${EP_TERR * S}" height="${c.bande * S}" fill="#444"/>`;
  s += `<rect x="${X(c.sdbW + EP_TERR)}" y="${Y(yb)}" width="${c.terrW * S}" height="${(c.bande + MURS.facades / 2) * S}" fill="#f3ead8" stroke="#a88" stroke-dasharray="4 3"/>`;
  // baie pièces de vie → terrasse, garde-corps
  s += `<line x1="${X(c.sdbW + EP_TERR + 0.2)}" y1="${Y(c.a + CL / 2)}" x2="${X(c.wN - 0.2)}" y2="${Y(c.a + CL / 2)}" stroke="#4a90c2" stroke-width="3"/>`;
  s += `<line x1="${X(c.sdbW + EP_TERR)}" y1="${Y(c.dN) + ef}" x2="${X(c.wN)}" y2="${Y(c.dN) + ef}" stroke="#a33" stroke-width="2"/>`;
  s += `<rect x="${X(0.4)}" y="${Y(c.dN) - 2}" width="${0.6 * S}" height="${2 * ef + 4}" fill="#fff" stroke="#000"/>`;   // fenêtre de la salle d'eau
  // porte palière (1,00) côté coursive, à droite
  const px = r2(c.wN - 1.0 - 0.15);
  s += `<rect x="${X(px)}" y="${Y(0) - ef - 1}" width="${1.0 * S}" height="${2 * ef + 2}" fill="#fff"/><path d="M${X(px)} ${Y(0)} L${X(px)} ${Y(Math.min(1.0, c.a))} A ${S} ${S} 0 0 0 ${X(px + 1.0)} ${Y(0)}" fill="none" stroke="#000" stroke-dasharray="3 3"/>`;
  // porte de la salle d'eau (0,80) dans la cloison, depuis les pièces de vie
  s += `<rect x="${X(1.0)}" y="${Y(c.a) - 2}" width="${0.8 * S}" height="${CL * S + 4}" fill="#fff"/><path d="M${X(1.0)} ${Y(yb)} L${X(1.0)} ${Y(yb + 0.8)} A ${0.8 * S} ${0.8 * S} 0 0 0 ${X(1.8)} ${Y(yb)}" fill="none" stroke="#000" stroke-dasharray="3 3"/>`;
  // mobilier
  const mob = [['Kitchenette', 0.02, 0.02, 1.80, 0.60], ['Lit 90', 0.02, 0.68, 0.90, 1.90], ['Table', r2(Math.min(c.wN - 1.9, 2.1)), r2(c.a - 1.0), 0.70, 0.70],
  ];
  const sdbP = { id: 'sdb', type: 'sdb', x: 0, y: yb, w: c.sdbW, d: c.bande, equipements: ['douche', 'wc', 'lavabo'] }, vieP = { id: 'vie', type: 'sejour', x: 0, y: 0, w: c.wN, d: c.a };
  const pose = APP.poserAppareils(sdbP, { portes: [{ x: 1.4, y: yb, horiz: true, w: 0.8, relie: ['vie', 'sdb'], sens: 1, ouverte: false }], pieces: [sdbP, vieP], R: {} });
  c.appareils = pose.appareils; c.nonPoses = pose.nonPoses;
  const NOM = { douche: 'Douche', wc: 'WC', lavabo: 'Lavabo' };
  for (const a of pose.appareils) mob.push([NOM[a.type] || a.type, a.x, a.y, a.w, a.d]);
  if (pose.nonPoses.length) s += `<text x="${X(0)}" y="${Y(c.dN) + 52}" fill="#c00">appareils non posés : ${pose.nonPoses.join(', ')}</text>`;
  if (c.typo !== 'T1s' || c.wN > 5) mob.push([c.typo === 'T1bis' ? 'Coin nuit / lit 140' : 'Canapé', r2(c.wN - 2.2), 0.75, c.typo === 'T1bis' ? 1.90 : 1.80, c.typo === 'T1bis' ? 1.40 : 0.80]);
  for (const [t, x, y, w, d] of mob) s += `<rect x="${X(x)}" y="${Y(y)}" width="${w * S}" height="${d * S}" fill="none" stroke="#777" stroke-dasharray="3 2"/><text x="${X(x + w / 2)}" y="${Y(y + d / 2) + 4}" text-anchor="middle" font-size="9" fill="#666">${t}</text>`;
  // textes
  s += `<text x="${X(c.wN / 2 + 0.6)}" y="${Y(c.a / 2) - 4}" text-anchor="middle" font-weight="bold">Pièces de vie</text><text x="${X(c.wN / 2 + 0.6)}" y="${Y(c.a / 2) + 12}" text-anchor="middle">${f2(c.vie)} m² (${f2(c.wN)} × ${f2(c.a)})</text>`;
  s += `<text x="${X(c.sdbW / 2)}" y="${Y(yb + c.bande / 2) + 18}" text-anchor="middle" font-weight="bold">Salle d'eau ${f2(c.sdb)} m²</text>`;
  s += `<text x="${X(c.sdbW + EP_TERR + c.terrW / 2)}" y="${Y(yb + c.bande / 2) + 4}" text-anchor="middle">Terrasse ${f2(c.terr)} m²</text><text x="${X(c.sdbW + EP_TERR + c.terrW / 2)}" y="${Y(yb + c.bande / 2) + 18}" text-anchor="middle" font-size="10">(${f2(c.terrW)} × ${f2(c.bande)})</text>`;
  s += `<text x="${X(c.wN / 2)}" y="${Y(0) - ef - 8}" text-anchor="middle" fill="#555">coursive</text><text x="${X(c.wN / 2)}" y="${Y(c.dN) + 34}" text-anchor="middle" fill="#555">façade (jardin)</text>`;
  const tx = X(c.wN) + 40; let ty = Y(0) + 10;
  for (const [l, v, b] of [['Surfaces mesurées', '', 1], ['Pièces de vie', f2(c.vie) + ' m²'], ["Salle d'eau", f2(c.sdb) + ' m²'], ['Gaine (déduite)', '−' + f2(GAINE) + ' m²'], ['SHAB', f2(c.shab) + ' m²', 1], ['Terrasse (dans l’enveloppe)', f2(c.terr) + ' m²']]) {
    s += `<text x="${tx}" y="${ty}"${b ? ' font-weight="bold"' : ''}>${l}${v ? ' : ' + v : ''}</text>`; ty += 18; }
  return s + '</svg>';
}

const res = { H1: {}, H2: {} };
// H1 : SHAB à la cible ; profondeur des pièces de vie COMMUNE à toute la lame (celle du T1 16 m²), les grands logements s'élargissent
const h1t1 = hybride('T1s', { cibleShab: 16 }); res.H1.T1s = h1t1;
res.H1.T1 = hybride('T1', { cibleShab: 25, a: h1t1.a }); res.H1.T1bis = hybride('T1bis', { cibleShab: 30, a: h1t1.a });
// H2 : pièces de vie carrées de 16 m² (4,00 × 4,00) ; T1 25 et T1 bis 30 à la même profondeur
const h2t1 = hybride('T1s', { vieCarree: 4.0 }); res.H2.T1s = h2t1;
res.H2.T1 = hybride('T1', { cibleShab: 25, a: h2t1.a, bandeMin: h2t1.bande }); res.H2.T1bis = hybride('T1bis', { cibleShab: 30, a: h2t1.a, bandeMin: h2t1.bande });
const LIB = { T1s: 'T1 16 m²', T1: 'T1 25 m²', T1bis: 'T1 bis 30 m²' };
for (const [k, set] of Object.entries(res)) for (const [t, c] of Object.entries(set))
  fs.writeFileSync(path.join(OUT, `cellule-hybride-${k}-${t}.svg`), svg(c, `${LIB[t]} — cellule hybride ${k} (${k === 'H1' ? 'SHAB à la cible' : 'pièces de vie carrées de 16 m²'})`));
// comparaison à l'échelle de l'opération (60 logements, coursive 1,80)
const N = { T1s: 50, T1: 7, T1bis: 3 }, COURS = 1.80;
const ligne = (nom, Wt, D, terrasse, shab, extra = 0) => { const front = Object.entries(N).reduce((s, [t, n]) => s + n * Wt[t], 0); const prof = r2(COURS + D + extra);
  return { nom, facadeCumulee: r2(front), profondeurLame: prof, empriseLogements: r2(front * prof / 3), shab: r2(shab), terrasses: r2(terrasse) }; };
const cmp = [];
for (const k of ['etroite', 'kairos']) { const cel = CELLULES[k], Wt = Object.fromEntries(Object.entries(PROG_V2).map(([t, p]) => [t, largeurPour(cel, p.shab, t)]));
  cmp.push(ligne(k === 'etroite' ? 'Étroite (ind V2)' : 'Kairos compacte', Wt, cel.D, Object.entries(N).reduce((s, [t, n]) => s + n * (Wt[t] - MURS.separatif) * cel.terrasse, 0), 0, cel.terrasse)); }
for (const k of ['H1', 'H2']) { const set = res[k]; cmp.push(ligne('Hybride ' + k, Object.fromEntries(Object.entries(set).map(([t, c]) => [t, c.W])), set.T1s.D, Object.entries(N).reduce((s, [t, n]) => s + n * set[t].terr, 0), Object.entries(N).reduce((s, [t, n]) => s + n * set[t].shab, 0))); }
fs.writeFileSync(path.join(OUT, 'hybride.json'), JSON.stringify({ cellules: res, comparaison: cmp }, null, 1));
for (const [k, set] of Object.entries(res)) for (const [t, c] of Object.entries(set)) console.log(k, LIB[t].padEnd(13), 'axes', c.W, '×', c.D, '| vie', c.vie, `(${c.wN} × ${c.a})`, '| sdb', c.sdb, '| SHAB', c.shab, '| terrasse', c.terr, `(${c.terrW} × ${c.bande})`);
console.log('— opération : façade cumulée sur 3 niveaux / profondeur de lame (coursive comprise) / emprise des logements ≈ façade × profondeur / 3');
for (const l of cmp) console.log('  ', l.nom.padEnd(18), l.facadeCumulee, 'm |', l.profondeurLame, 'm |', l.empriseLogements, 'm² | terrasses', l.terrasses, 'm²', l.shab ? '| SHAB ' + l.shab : '');
