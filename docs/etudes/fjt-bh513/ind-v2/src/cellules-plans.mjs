// FJT Mille Roches — indice V2 : plans cotés des cellules types (méthode « cellule dessinée ») + surfaces mesurées pièce par pièce.
// Sortie : <out>/cellule-<cellule>-<typo>.svg et <out>/cellules-dessinees.json
// Usage : node --no-warnings cellules-plans.mjs <out>
import fs from 'node:fs'; import path from 'node:path';
import { CELLULES, PROG_V2, MURS, largeurPour } from './cellules.mjs';
const APP = await import('file:///C:/GITHUB/houseg-speech/engine/mac/collectif/appareils.js');   // appareils sanitaires posés par houseg-speech, jamais à la main
const OUT = process.argv[2] || '.'; fs.mkdirSync(OUT, { recursive: true });
const r2 = v => Math.round(v * 100) / 100, f2 = v => r2(v).toFixed(2).replace('.', ',');
const CL = 0.07, PORTE = 1.00, BATI = 0.10;   // cloison, porte palière (décision 25/10 : 1,00 m), bâti de porte

/** Pièces nettes d'une cellule (repère intérieur : x de 0 à w, y de 0 côté coursive à d côté façade) */
function composer(cel, typo, W) {
  const w = r2(W - MURS.separatif), d = r2(cel.D - MURS.facades), P = [];
  const sdbD = typo === 'T1s' ? 2.00 : 2.10;
  if (!cel.sdbFacade) {
    // étroite : salle d'eau contre la coursive, à côté de la porte palière ; pièce à vivre traversante jusqu'à la façade
    const sdbW = r2(Math.min(2.40, w - PORTE - BATI - CL));
    P.push({ id: 'sdb', label: "Salle d'eau", x: 0, y: 0, w: sdbW, d: sdbD });
    P.push({ id: 'piece', label: 'Pièce à vivre', poly: [[sdbW + CL, 0], [w, 0], [w, d], [0, d], [0, sdbD + CL], [sdbW + CL, sdbD + CL]] });
    P.push({ id: 'porte', porte: true, x: r2(sdbW + CL + 0.05), y: 0, w: PORTE });
    P[1].lx = w / 2; P[1].ly = r2((sdbD + d) / 2);
    P.porteSdb = { x: sdbW, y: r2(Math.min(sdbD - 0.5, 1.3)), horiz: false, w: 0.8, relie: ['sdb', 'piece'], sens: -1, ouverte: false };
    P.mob = [
      { t: 'Kitchenette', x: r2(w - 0.62), y: r2(sdbD + 0.25), w: 0.60, d: 1.80 }, { t: 'Lit 90', x: 0.02, y: r2(d - 1.95), w: 0.90, d: 1.90 },
      { t: 'Table', x: r2(Math.min(w - 1.5, 1.25)), y: r2(d - 1.15), w: 0.70, d: 0.70 } ];
    if (w > 4) P.mob.push({ t: typo === 'T1bis' ? 'Coin nuit / lit 140' : 'Canapé', x: 1.1, y: r2(sdbD + 0.35), w: typo === 'T1bis' ? 1.40 : 1.80, d: typo === 'T1bis' ? 1.90 : 0.80 });
    P.baie = { x: r2(w - 1.40 - 0.35), w: 1.40 };
  } else {
    // Kairos : salle d'eau en façade (fenêtre sur la terrasse), pièce à vivre en L, porte palière directe depuis la coursive
    const sdbW = 2.20;
    P.push({ id: 'sdb', label: "Salle d'eau", x: 0, y: r2(d - sdbD), w: sdbW, d: sdbD });
    P.push({ id: 'piece', label: 'Pièce à vivre', poly: [[0, 0], [w, 0], [w, d], [sdbW + CL, d], [sdbW + CL, r2(d - sdbD - CL)], [0, r2(d - sdbD - CL)]] });
    P.push({ id: 'porte', porte: true, x: r2(w - PORTE - 0.15), y: 0, w: PORTE });
    P[1].lx = r2(w / 2 + 0.3); P[1].ly = r2((d - sdbD - CL) / 2 + 0.2);
    P.porteSdb = { x: 1.4, y: r2(d - sdbD), horiz: true, w: 0.8, relie: ['piece', 'sdb'], sens: 1, ouverte: false };
    P.mob = [
      { t: 'Kitchenette', x: 0.02, y: 0.02, w: 1.80, d: 0.60 }, { t: 'Lit 90', x: r2(w - 0.92), y: 1.15, w: 0.90, d: 1.90 },
      { t: 'Table', x: 0.25, y: r2(Math.min(1.0, d - sdbD - 0.9)), w: 0.70, d: 0.70 } ];
    if (w > 5) P.mob.push({ t: typo === 'T1bis' ? 'Coin nuit / lit 140' : 'Canapé', x: r2(sdbW + 0.3), y: 0.9, w: typo === 'T1bis' ? 1.40 : 1.80, d: typo === 'T1bis' ? 1.90 : 0.80 });
    P.baie = { x: r2(sdbW + CL + 0.1), w: r2(Math.min(1.40, w - sdbW - CL - 0.2)) };
    P.baieSdb = { x: 0.6, w: 0.6 };
  }
  const aire = p => p.poly ? Math.abs(p.poly.reduce((s, q, i) => { const n = p.poly[(i + 1) % p.poly.length]; return s + q[0] * n[1] - n[0] * q[1]; }, 0) / 2) : p.w * p.d;
  P.filter(p => !p.porte).forEach(p => { p.aire = r2(aire(p)); });
  const gaine = 0.25;   // gaine technique dans la salle d'eau (forfait)
  const shab = r2(P.filter(p => !p.porte).reduce((s, p) => s + p.aire, 0) - gaine);
  const sdbP = P.find(p => p.id === 'sdb'), pose = APP.poserAppareils({ id: 'sdb', type: 'sdb', x: sdbP.x, y: sdbP.y, w: sdbP.w, d: sdbP.d, equipements: ['douche', 'wc', 'lavabo'] }, { portes: P.porteSdb ? [P.porteSdb] : [], pieces: [{ id: 'sdb', type: 'sdb', x: sdbP.x, y: sdbP.y, w: sdbP.w, d: sdbP.d }], R: {} });
  const NOM = { douche: 'Douche', wc: 'WC', lavabo: 'Lavabo' };
  P.mob = (P.mob || []).concat(pose.appareils.map(a => ({ t: NOM[a.type] || a.type, x: a.x, y: a.y, w: a.w, d: a.d })));
  return { w, d, porteSdb: P.porteSdb, nonPoses: pose.nonPoses, pieces: P, mob: P.mob || [], baie: P.baie, baieSdb: P.baieSdb, shab, gaine, terrasse: { w, d: cel.terrasse, aire: r2(w * cel.terrasse) } };
}

function svg(cel, key, typo, W, c) {
  const S = 60, M = 70, Wpx = c.w * S, Dpx = (c.d + c.terrasse.d) * S, ep = MURS.separatif / 2 * S, ef = MURS.facades / 2 * S;
  const X = x => M + x * S, Y = y => M + 30 + y * S;
  let s = `<svg xmlns="http://www.w3.org/2000/svg" width="${Math.max(Wpx + 2 * M + 220, 640)}" height="${Dpx + 2 * M + 70}" font-family="Arial" font-size="12">`;
  s += `<rect width="100%" height="100%" fill="#fff"/>`;
  s += `<text x="${M}" y="24" font-size="15" font-weight="bold">${PROG_V2[typo].libelle} — cellule ${cel.titre}</text>`;
  s += `<text x="${M}" y="42" fill="#555">Largeur aux axes ${f2(W)} m · profondeur aux axes ${f2(cel.D)} m · murs : séparatif ${f2(MURS.separatif)}, façades ${f2(MURS.facades)}</text>`;
  // murs
  s += `<rect x="${X(0) - ep}" y="${Y(0) - ef}" width="${Wpx + 2 * ep}" height="${c.d * S + 2 * ef}" fill="#444"/>`;
  s += `<rect x="${X(0)}" y="${Y(0)}" width="${Wpx}" height="${c.d * S}" fill="#fff"/>`;
  // terrasse
  s += `<rect x="${X(0)}" y="${Y(c.d) + ef}" width="${Wpx}" height="${c.terrasse.d * S - ef}" fill="#f3ead8" stroke="#a88" stroke-dasharray="4 3"/>`;
  s += `<text x="${X(c.w / 2)}" y="${Y(c.d + c.terrasse.d / 2) + 4}" text-anchor="middle">Terrasse couverte ${f2(c.terrasse.aire)} m² (${f2(c.terrasse.w)} × ${f2(c.terrasse.d)})</text>`;
  s += `<text x="${X(c.w / 2)}" y="${Y(0) - ef - 8}" text-anchor="middle" fill="#555">coursive</text>`;
  for (const p of c.pieces) {
    if (p.porte) { s += `<rect x="${X(p.x)}" y="${Y(0) - ef - 1}" width="${p.w * S}" height="${2 * ef + 2}" fill="#fff"/><path d="M${X(p.x)} ${Y(0)} A ${p.w * S} ${p.w * S} 0 0 1 ${X(p.x + p.w)} ${Y(0) + 0} " fill="none"/><line x1="${X(p.x)}" y1="${Y(0)}" x2="${X(p.x)}" y2="${Y(p.w)}" stroke="#000"/><path d="M${X(p.x)} ${Y(p.w)} A ${p.w * S} ${p.w * S} 0 0 0 ${X(p.x + p.w)} ${Y(0)}" fill="none" stroke="#000" stroke-dasharray="3 3"/>`; continue; }
    if (p.poly) { s += `<polygon points="${p.poly.map(q => X(q[0]) + ',' + Y(q[1])).join(' ')}" fill="#eef5ff" stroke="#246" stroke-width="1"/>`;
      const cx = p.lx != null ? p.lx : p.poly.reduce((a, q) => a + q[0], 0) / p.poly.length, cy = p.ly != null ? p.ly : p.poly.reduce((a, q) => a + q[1], 0) / p.poly.length;
      s += `<text x="${X(cx)}" y="${Y(cy)}" text-anchor="middle" font-weight="bold">${p.label}</text><text x="${X(cx)}" y="${Y(cy) + 16}" text-anchor="middle">${f2(p.aire)} m²</text>`; }
    else { s += `<rect x="${X(p.x)}" y="${Y(p.y)}" width="${p.w * S}" height="${p.d * S}" fill="#e6f4ea" stroke="#264" stroke-width="1"/>`;
      s += `<text x="${X(p.x + p.w / 2)}" y="${Y(p.y + p.d / 2)}" text-anchor="middle" font-weight="bold">${p.label}</text><text x="${X(p.x + p.w / 2)}" y="${Y(p.y + p.d / 2) + 16}" text-anchor="middle">${f2(p.aire)} m² (${f2(p.w)} × ${f2(p.d)})</text>`; }
  }
  // baies (façade côté terrasse) et mobilier
  if (c.baie) s += `<rect x="${X(c.baie.x)}" y="${Y(c.d) - 2}" width="${c.baie.w * S}" height="${2 * ef + 4}" fill="#fff" stroke="#000"/><line x1="${X(c.baie.x)}" y1="${Y(c.d) + ef}" x2="${X(c.baie.x + c.baie.w)}" y2="${Y(c.d) + ef}" stroke="#4a90c2" stroke-width="2"/><text x="${X(c.baie.x + c.baie.w / 2)}" y="${Y(c.d) - 6}" text-anchor="middle" font-size="10" fill="#246">porte-fenêtre ${f2(c.baie.w)}</text>`;
  if (c.baieSdb) s += `<rect x="${X(c.baieSdb.x)}" y="${Y(c.d) - 2}" width="${c.baieSdb.w * S}" height="${2 * ef + 4}" fill="#fff" stroke="#000"/>`;
  if (c.porteSdb) { const q = c.porteSdb; s += q.horiz ? `<rect x="${X(q.x - q.w / 2)}" y="${Y(q.y) - 3}" width="${q.w * S}" height="${CL * S + 5}" fill="#fff"/><path d="M${X(q.x - q.w / 2)} ${Y(q.y)} L${X(q.x - q.w / 2)} ${Y(q.y + q.w * q.sens)} A ${q.w * S} ${q.w * S} 0 0 ${q.sens > 0 ? 0 : 1} ${X(q.x + q.w / 2)} ${Y(q.y)}" fill="none" stroke="#000" stroke-dasharray="3 3"/>` : `<rect x="${X(q.x) - 3}" y="${Y(q.y - q.w / 2)}" width="${CL * S + 5}" height="${q.w * S}" fill="#fff"/><path d="M${X(q.x)} ${Y(q.y - q.w / 2)} L${X(q.x + q.w * q.sens)} ${Y(q.y - q.w / 2)} A ${q.w * S} ${q.w * S} 0 0 ${q.sens > 0 ? 1 : 0} ${X(q.x)} ${Y(q.y + q.w / 2)}" fill="none" stroke="#000" stroke-dasharray="3 3"/>`; }
  if (c.nonPoses && c.nonPoses.length) s += `<text x="${M}" y="${Y(c.d + c.terrasse.d) + 56}" fill="#c00">appareils non posés : ${c.nonPoses.join(', ')}</text>`;
  for (const m of c.mob) s += `<rect x="${X(m.x)}" y="${Y(m.y)}" width="${m.w * S}" height="${m.d * S}" fill="none" stroke="#777" stroke-dasharray="3 2"/><text x="${X(m.x + m.w / 2)}" y="${Y(m.y + m.d / 2) + 4}" text-anchor="middle" font-size="9" fill="#666">${m.t}</text>`;
  // cotes
  s += `<line x1="${X(0)}" y1="${Y(c.d + c.terrasse.d) + 22}" x2="${X(c.w)}" y2="${Y(c.d + c.terrasse.d) + 22}" stroke="#000"/><text x="${X(c.w / 2)}" y="${Y(c.d + c.terrasse.d) + 38}" text-anchor="middle">${f2(c.w)} net</text>`;
  s += `<line x1="${X(c.w) + 22}" y1="${Y(0)}" x2="${X(c.w) + 22}" y2="${Y(c.d)}" stroke="#000"/><text x="${X(c.w) + 28}" y="${Y(c.d / 2)}">${f2(c.d)} net</text>`;
  // tableau
  const tx = X(c.w) + 80; let ty = Y(0) + 10;
  s += `<text x="${tx}" y="${ty}" font-weight="bold">Surfaces mesurées</text>`;
  for (const p of c.pieces.filter(p => !p.porte)) { ty += 18; s += `<text x="${tx}" y="${ty}">${p.label} : ${f2(p.aire)} m²</text>`; }
  ty += 18; s += `<text x="${tx}" y="${ty}">Gaine (déduite) : −${f2(c.gaine)} m²</text>`;
  ty += 20; s += `<text x="${tx}" y="${ty}" font-weight="bold" fill="${c.shab >= PROG_V2[typo].shab ? '#2e7d32' : '#c00'}">SHAB ${f2(c.shab)} m² (cible ${PROG_V2[typo].shab})</text>`;
  ty += 18; s += `<text x="${tx}" y="${ty}">Terrasse : ${f2(c.terrasse.aire)} m²</text>`;
  return s + '</svg>';
}

const res = {};
for (const [key, cel] of Object.entries(CELLULES)) for (const typo of Object.keys(PROG_V2)) {
  const W = largeurPour(cel, PROG_V2[typo].shab, typo), c = composer(cel, typo, W);
  fs.writeFileSync(path.join(OUT, `cellule-${key}-${typo}.svg`), svg(cel, key, typo, W, c));
  res[key + '/' + typo] = { cellule: key, typo, largeurAxes: W, profondeurAxes: cel.D, net: [c.w, c.d], pieces: c.pieces.filter(p => !p.porte).map(p => ({ id: p.id, aire: p.aire })), shab: c.shab, terrasse: c.terrasse.aire, piece: c.pieces.find(p => p.id === 'piece').aire };
  console.log(key.padEnd(8), PROG_V2[typo].libelle.padEnd(14), 'W', W, '| pièce', res[key + '/' + typo].piece, '| SdB', c.pieces[0].aire, '| SHAB dessinée', c.shab, '| terrasse', c.terrasse.aire);
}
fs.writeFileSync(path.join(OUT, 'cellules-dessinees.json'), JSON.stringify(res, null, 1));
