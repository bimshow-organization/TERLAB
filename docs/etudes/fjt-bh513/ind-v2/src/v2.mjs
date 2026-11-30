// FJT Mille Roches — indice V2 (programme v2 SEMAC du 30/11/2026)
// Part du scénario retenu de l'ind 1 (p_fjtbh513final) et réécrit les compositions figées :
//  · longueur : chaque logement prend la largeur AUX AXES qui donne sa SHAB NETTE cible (cellules.mjs), autour du noyau, bouts raccordés fixes ;
//  · retypage : T1 (T1s) → T1 16 m², T1 bis → T1 25 m² (code T1), T2 → T1 bis 30 m² ;
//  · profondeur : logement ramené à la profondeur de la cellule, varangue 3,00 → terrasse 1,50 ; la face de la coursive reste fixe.
// Usage (depuis C:\GITHUB\code-runner) : node --no-warnings <ici>/v2.mjs <cellule: etroite|kairos> [rapport.json]
import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL } from 'node:url';
import { CELLULES, PROG_V2, largeurPour } from './cellules.mjs';
const ROOT = 'C:/GITHUB/code-runner'; globalThis.window = globalThis;
const imp = p => import(pathToFileURL(path.join(ROOT, p)).href).then(m => m.default || m);
const C = await imp('src/bve/bve-collectif.mjs'), CC = await imp('src/bve/bve-collectif-composition.mjs');
const r2 = v => Math.round(v * 100) / 100, clone = o => JSON.parse(JSON.stringify(o));

const KEY = process.argv[2] || 'etroite';
const RETYPE = { T1s: 'T1s', T1bis: 'T1', T2: 'T1bis' };          // typo de l'ind 1 → typo v2
// mode « mixte » (décision de Mathias, 30/11) : T1 16 m² en cellule hybride H2 (4,20 × 6,49 aux axes, terrasse DANS l'enveloppe),
// T1 25 et T1 bis 30 en cellule étroite calée sur la même profondeur (4,99 m + terrasse 1,50 m en saillie) ; lame de 6,49 m depuis la coursive
const H2 = { W: 4.20, D: 7.13 }, MIXTE = KEY === 'mixte';
const CEL = MIXTE ? { titre: 'mixte : T1 hybrides H2, T1 25 et T1 bis en cellule étroite', D: H2.D, terrasse: 0 } : CELLULES[KEY]; if (!CEL) throw new Error('cellule inconnue ' + KEY);
const L = {}; for (const [old, neu] of Object.entries(RETYPE)) L[old] = MIXTE ? (neu === 'T1s' ? H2.W : largeurPour(CELLULES.etroiteLoggia, PROG_V2[neu].shab, neu)) : largeurPour(CEL, PROG_V2[neu].shab);
const RDC_LOGTS = MIXTE && !process.argv.includes('--sans-rdc');   // logements H2 au rez, en bout de lame, après les locaux
const GARDE = { 'Bât. A': 'fin', 'Bât. B': 'debut', 'Bât. A’ (sur parking)': 'debut', 'Bât. B’ (sur parking)': 'fin' };
const DT = CEL.terrasse;   // profondeur de la terrasse (0 en mixte : la bande de varangue disparaît, les terrasses sont reposées par logement)

function mapperX(units, N) {   // units [{a,b,w2}], N ancre (axe du noyau) : l'ancre ne bouge pas, chaque logement prend sa nouvelle largeur
  const R = units.filter(u => u.a >= N - 0.01).sort((p, q) => p.a - q.a), Lf = units.filter(u => u.b <= N + 0.01).sort((p, q) => q.b - p.b);
  return x => { let s = 0;
    if (x >= N) { for (const u of R) { const d = (u.b - u.a) - u.w2; if (u.b <= x + 1e-6) s += d; else if (u.a < x) s += (x - u.a) * (d / (u.b - u.a)); } return r2(x - s); }
    for (const u of Lf) { const d = (u.b - u.a) - u.w2; if (u.a >= x - 1e-6) s += d; else if (u.b > x) s += (u.b - x) * (d / (u.b - u.a)); } return r2(x + s); };
}
function mapperY(yA, dLog, dVar) {   // bande logement [yA, yA+dLog] → CEL.D ; bande varangue → DT ; au-delà, translation
  const yL = yA + dLog, yV = yL + dVar, k1 = CEL.D / dLog, k2 = dVar > 0 ? DT / dVar : 1;
  return y => y <= yA + 1e-6 ? y : y <= yL + 1e-6 ? r2(yA + (y - yA) * k1) : y <= yV + 1e-6 ? r2(yA + CEL.D + (y - yL) * k2) : r2(yA + CEL.D + DT + (y - yV));
}
const NOYAU = c => /escalier|palier|ascenseur|gaine|GT|AEP|compteurs|CS/i.test((c.id || '') + ' ' + (c.label || '')) && !/^coursive/i.test(c.id || '');

const src = JSON.parse(fs.readFileSync(ROOT + '/data/projets/p_fjtbh513final.json', 'utf8'));
const P = clone(src); P.id = 'p_fjtbh513v2' + KEY[0];
P.fiche = Object.assign({}, P.fiche, { titre: 'FJT Mille Roches — indice V2 (programme SEMAC du 30/11, cellule ' + CEL.titre + ')', notes: (P.fiche.notes || '') + ' · Indice V2 : programme v2 SEMAC (mail Nessus 30/11/2026), sans pôle MLE ni micro-crèche, terrasses 1,50 m.' });
const TRANSFOS = [];
const CFG_V2 = JSON.parse(fs.readFileSync(ROOT + '/tools/city/sonde-bve-collectif.fjt-bh513-v2.json', 'utf8'));
const ops = P.delta.scenarios.v1.ops, rapport = { cellule: KEY, titre: CEL.titre, largeurs: L, profondeurCellule: CEL.D, terrasse: DT, blocs: [], alertes: [] };
for (const o of ops.filter(o => o.type === 'build')) {
  const b = o.block, len = b.len, depth0 = b.depth;
  let comp = b.composition;
  if (!comp) { const fb = C.forBlock(Object.assign({}, b), { typo: b.typo || 'lame', mix: b.mix || 'foyer', varangue: true, largeurs: b.largeurs }); comp = CC.figer(fb.levels.map((l, i) => ({ level: l.level, niveau: i, plan: l.plan })), { source: 'indice-v2' }); delete b.travees; }
  comp = clone(comp);
  // --- longueur
  const lv = comp.levels.map(l => { const pl = l.plan, esc = pl.circs.find(c => c.type === 'escalier' || /^escalier$/i.test(c.id) || c.label === 'Escalier'); const W = Math.max(...pl.contour.map(p => p.x));
    const N = esc ? esc.x + esc.w / 2 : (b.noyauCote === 'fin' ? W : 0);
    const units = pl.rooms.filter(r => r.logt).map(r => ({ a: r.x, b: r.x + r.w, w2: L[r.typo] != null ? L[r.typo] : r.w }));
    const lg = pl.rooms.filter(r => r.logt), vr = pl.rooms.filter(r => r.type === 'varangue');
    const yA = lg.length ? Math.min(...lg.map(r => r.y)) : null, dLog = lg.length ? Math.max(...lg.map(r => r.y + r.d)) - yA : null;
    const dVar = vr.length ? Math.max(...vr.map(r => Math.min(r.d, r.w))) : 0;
    return { mx: units.length ? mapperX(units, N) : null, my: lg.length ? mapperY(yA, dLog, dVar) : null, yA, dLog, dVar }; });
  const ref = lv.find(m => m.mx);
  let profNew = null;
  comp.levels.forEach((l, i) => { const m = lv[i].mx ? lv[i] : ref, pl = l.plan;
    const mr = r => { const x1 = m.mx(r.x), x2 = m.mx(r.x + r.w); r.x = x1; r.w = r2(x2 - x1); };
    const my = r => { const y1 = m.my(r.y), y2 = m.my(r.y + r.d); r.y = y1; r.d = r2(y2 - y1); };
    const myNoyau = c => { const y1 = m.my(c.y); c.y = y1; };   // le noyau garde ses dimensions (escalier réglementaire)
    pl.rooms.forEach(r => { mr(r); my(r); if (r.type === 'varangue') { r.label = 'terrasse'; r.terrasse = true; }
      if (r.logt && RETYPE[r.typo]) { const t = RETYPE[r.typo]; r.typo = t; if (r.code) r.code = r.code.replace(/-[^-]+$/, '-' + t); if (r.label) r.label = r.code || r.label; } });
    // le noyau (palier, escalier, ascenseur, gaines) se déplace d'un bloc : translation de son bord haut, dimensions et contacts conservés
    const nyy = pl.circs.filter(NOYAU), y0n = nyy.length ? Math.min(...nyy.map(c => c.y)) : 0, dyN = nyy.length ? r2(m.my(y0n) - y0n) : 0;
    pl.circs.forEach(c => { mr(c); if (NOYAU(c)) c.y = r2(c.y + dyN); else my(c); });
    pl.contour.forEach(p => { p.x = m.mx(p.x); p.y = m.my(p.y); });
    if (MIXTE) {   // terrasses : dans l'enveloppe pour les T1 H2, en saillie de 1,50 m pour les cellules étroites
      pl.rooms = pl.rooms.filter(r => !(r.type === 'varangue' && r.d < 0.05));
      for (const r of pl.rooms.filter(r => r.logt)) {
        if (r.typo === 'T1s') { r.cellule = 'hybride-H2'; r.recette = 'studio-hybride'; continue; }
        r.cellule = 'etroite-loggia'; r.recette = 'studio-loggia'; r.loggia = CELLULES.etroiteLoggia.loggia;   // loggia de 4 m² dans la profondeur de la lame (plus de varangue, programme v2)
      }
    }
    const ymax = Math.max(...pl.contour.map(p => p.y));
    pl.circs.filter(NOYAU).forEach(c => { if (c.y + c.d > ymax + 0.05) rapport.alertes.push({ bloc: b.name, niveau: l.level, code: 'NOYAU_DEPASSE', message: (c.label || c.id) + ' dépasse la nouvelle profondeur de ' + r2(c.y + c.d - ymax) + ' m' }); });
    profNew = Math.max(profNew || 0, ymax); });
  // --- aplomb du noyau : palier, ascenseur, escalier et gaines de chaque niveau reprennent l'emprise du premier niveau de logements
  //     (l'ind 1 avait le noyau du rez de Bât. A décalé de 4,50 m, et la remise à l'échelle des x comprimait celui du rez :
  //     bve-circulations#ecartsAplomb, tolérance 1 cm) ; les coursives du niveau sont recoupées autour du palier déplacé
  { const iRef = comp.levels.findIndex(l => l.plan.rooms.some(r => r.logt)), refN = iRef >= 0 ? comp.levels[iRef].plan.circs.filter(NOYAU) : [];
    comp.levels.forEach((l, i) => { if (i === iRef || !refN.length) return; const pl = l.plan;
      let bouge = 0;
      for (const c of pl.circs.filter(NOYAU)) { const r = refN.find(q => q.id === c.id); if (!r) continue;
        const e = Math.max(Math.abs(c.x - r.x), Math.abs(c.y - r.y), Math.abs(c.w - r.w), Math.abs(c.d - r.d));
        if (e > 0.01) { bouge = Math.max(bouge, e); Object.assign(c, { x: r.x, y: r.y, w: r.w, d: r.d }); } }
      if (!bouge) return;
      const pal = pl.circs.find(c => c.id === 'palier'), cs = pl.circs.filter(c => /^coursive/i.test(c.id || '')).sort((a, c) => a.x - c.x);
      if (pal && cs.length === 2) { const x0 = Math.min(cs[0].x, pal.x), x1 = Math.max(cs[1].x + cs[1].w, pal.x + pal.w);
        cs[0].x = r2(x0); cs[0].w = r2(pal.x - x0); cs[1].x = r2(pal.x + pal.w); cs[1].w = r2(x1 - cs[1].x); }
      else rapport.alertes.push({ bloc: b.name, niveau: l.level, code: 'APLOMB_COURSIVES', message: 'noyau recalé mais ' + cs.length + ' tronçon(s) de coursive : à recouper à la main' });
      const gene = pl.rooms.filter(r => !r.logt && r.type !== 'varangue' && pl.circs.filter(NOYAU).some(c => Math.min(r.x + r.w, c.x + c.w) - Math.max(r.x, c.x) > 0.05 && Math.min(r.y + r.d, c.y + c.d) - Math.max(r.y, c.y) > 0.05));
      if (gene.length || pl.rooms.some(r => r.logt && pl.circs.filter(NOYAU).some(c => Math.min(r.x + r.w, c.x + c.w) - Math.max(r.x, c.x) > 0.05 && Math.min(r.y + r.d, c.y + c.d) - Math.max(r.y, c.y) > 0.05)))
        rapport.alertes.push({ bloc: b.name, niveau: l.level, code: 'APLOMB_CONFLIT', message: 'le noyau recalé chevauche ' + (gene.map(r => r.label || r.id).join(', ') || 'un logement') });
      rapport.aplomb = (rapport.aplomb || []).concat([{ bloc: b.name, niveau: l.level, ecart: r2(bouge) }]); }); }
  // --- colonne de logements retirée (--retirer=<nom du bâtiment>) : une travée de T1 présente à TOUS les étages, la plus proche du bout libre ; tout ce qui suit recule
  const nRet = (process.argv.find(a => a.startsWith('--retirer=')) || '').slice(10).split(',').filter(x => x && b.name.startsWith(x)).length;
  for (let it = 0; it < nRet; it++) {
    const et = comp.levels.filter(l => l.plan.rooms.some(r => r.logt));
    const cols = et[0].plan.rooms.filter(r => r.logt && r.typo === 'T1s').map(r => [r.x, r.x + r.w]).filter(([a, c]) => et.every(l => l.plan.rooms.some(r => r.logt && r.typo === 'T1s' && Math.abs(r.x - a) < 0.02 && Math.abs(r.x + r.w - c) < 0.02)));
    if (!cols.length) { rapport.alertes.push({ bloc: b.name, code: 'COLONNE_INTROUVABLE', message: 'aucune travée de T1 commune à tous les étages' }); break; }
    const xsC = comp.levels[0].plan.contour.map(p => p.x), libreFin = GARDE[b.name] !== 'fin';
    const [a, c] = cols.sort((p, q) => libreFin ? q[0] - p[0] : p[0] - q[0])[0], w = r2(c - a);
    comp.levels.forEach(l => { const pl = l.plan;
      pl.rooms = pl.rooms.filter(r => !(r.x >= a - 0.02 && r.x + r.w <= c + 0.02 && (r.logt || r.type === 'varangue')));
      const sh = x => x >= c - 0.02 ? r2(x - w) : x > a ? r2(a) : x;
      pl.rooms.forEach(r => { const x1 = sh(r.x), x2 = sh(r.x + r.w); r.x = x1; r.w = r2(x2 - x1); });
      pl.circs.forEach(q => { const x1 = sh(q.x), x2 = sh(q.x + q.w); q.x = x1; q.w = r2(x2 - x1); });
      pl.contour.forEach(p => { p.x = sh(p.x); }); });
    rapport.colonnes = (rapport.colonnes || []).concat([{ bloc: b.name, x: [a, c], largeur: w, logements: et.length }]);
  }
  // --- noyau en saillie : si l'escalier dépasse la nouvelle profondeur, le contour (rectangle) reçoit un redent autour du noyau
  comp.levels.forEach(l => { const pl = l.plan, ymax = Math.max(...pl.contour.map(p => p.y)), es = pl.circs.filter(NOYAU).filter(q => q.y + q.d > ymax + 0.05);
    if (!es.length || pl.contour.length !== 4) return;
    const ex0 = Math.min(...es.map(q => q.x)) - 0.2, ex1 = Math.max(...es.map(q => q.x + q.w)) + 0.2, ey = r2(Math.max(...es.map(q => q.y + q.d)) + 0.2);
    const xs = pl.contour.map(p => p.x), X0 = Math.min(...xs), X1 = Math.max(...xs), ys = pl.contour.map(p => p.y), Y0 = Math.min(...ys);
    const e0 = r2(Math.max(X0, ex0)), e1 = r2(Math.min(X1, ex1));
    pl.contour = [{ x: X0, y: Y0 }, { x: X1, y: Y0 }, { x: X1, y: ymax }, { x: e1, y: ymax }, { x: e1, y: ey }, { x: e0, y: ey }, { x: e0, y: ymax }, { x: X0, y: ymax }].filter((p, i, A) => !(i > 0 && p.x === A[i - 1].x && p.y === A[i - 1].y));
    rapport.alertes.push({ bloc: b.name, niveau: l.level, code: 'NOYAU_EN_SAILLIE', message: 'escalier en saillie de ' + r2(ey - 0.2 - ymax) + ' m sur la façade (redent du contour)' }); });
  rapport.alertes = rapport.alertes.filter(x => !(x.bloc === b.name && x.code === 'NOYAU_DEPASSE' && comp.levels.some(l => l.plan.contour.length > 4)));
  // --- logements H2 au rez, en bout de lame (les locaux sont posés en bandes depuis le début de la lame, noyau évité : bve-dessin-collectif#bandesAnnexes)
  if (RDC_LOGTS && !b.rdc && /^Bât\. [AB]$/.test(b.name)) {
    const l0 = comp.levels[0].plan, an = CFG_V2.programme.annexes.filter(a => a.bloc === b.name && a.level === 'rdc'), su = an.reduce((m, a) => m + a.su, 0);
    const xs0 = l0.contour.map(p => p.x), x0 = Math.min(...xs0), x1 = Math.max(...xs0), ya = Math.max(...l0.circs.filter(c => /^coursive/i.test(c.id || '')).map(c => c.y + c.d), 1.8);
    const cores = l0.circs.filter(NOYAU).map(c => [c.x, c.x + c.w]), coreL = cores.length ? Math.max(...cores.map(c => c[1])) - Math.min(...cores.map(c => c[0])) : 0;
    const lAnn = su * 1.10 / Math.max(1, CEL.D), libre = x1 - x0 - lAnn - coreL - 0.40, k = Math.max(0, Math.floor(libre / H2.W));
    for (let i = 0; i < k; i++) l0.rooms.push({ id: 'rdc-h2-' + i, logt: true, typo: 'T1s', cellule: 'hybride-H2', recette: 'studio-hybride', code: 'RDC-' + (i + 1) + '-T1s', label: 'RDC-' + (i + 1) + '-T1s', x: r2(x1 - (i + 1) * H2.W), y: r2(ya), w: H2.W, d: H2.D });
    rapport.rdc = rapport.rdc || []; rapport.rdc.push({ bloc: b.name, annexes: su, longueurAnnexes: r2(lAnn), noyau: r2(coreL), libre: r2(libre), logements: k });
  }
  // --- recadrage en x (bout raccordé fixe) et en y (face de coursive fixe)
  const xs = comp.levels.flatMap(l => l.plan.contour.map(p => p.x)), minL = Math.min(...xs), maxR = Math.max(...xs);
  profNew = Math.max(...comp.levels.flatMap(l => l.plan.contour.map(p => p.y)).filter(y => y <= profNew + 1e-6));   // la profondeur de la lame ignore le redent du noyau
  const shift = GARDE[b.name] === 'fin' ? len - maxR : -minL;
  comp.levels.forEach(l => { const pl = l.plan, z = x => r2(x - minL); pl.rooms.forEach(r => r.x = z(r.x)); pl.circs.forEach(c => c.x = z(c.x)); pl.contour.forEach(p => p.x = z(p.x)); });
  const newLen = r2(maxR - minL), newDepth = r2(profNew), az = b.az * Math.PI / 180, u = [Math.sin(az), -Math.cos(az)], v = [Math.cos(az), Math.sin(az)];
  const dc = (minL + maxR) / 2 + shift - len / 2, dd = (depth0 - newDepth) / 2;
  // transformation monde → monde des points posés sur ce bâtiment (extrémités de clôtures) : repère du plan avant → après
  const o0 = [o.at.x - u[0] * len / 2 - v[0] * depth0 / 2, o.at.z - u[1] * len / 2 - v[1] * depth0 / 2];
  const at1 = { x: o.at.x + u[0] * dc - v[0] * dd, z: o.at.z + u[1] * dc - v[1] * dd }, o1 = [at1.x - u[0] * newLen / 2 - v[0] * newDepth / 2, at1.z - u[1] * newLen / 2 - v[1] * newDepth / 2];
  TRANSFOS.push({ nom: b.name, f: p => { const dx = p[0] - o0[0], dz = p[1] - o0[1], x = dx * u[0] + dz * u[1], y = dx * v[0] + dz * v[1];
    if (x < -0.3 || x > len + 0.3 || y < -0.3 || y > depth0 + 0.3) return null;
    const onEdge = Math.min(Math.abs(x), Math.abs(x - len), Math.abs(y), Math.abs(y - depth0)) < 0.3; if (!onEdge) return null;
    const X = ref.mx(Math.min(Math.max(x, 0), len)) - minL, Y = ref.my(Math.min(Math.max(y, 0), depth0));
    return [r2(o1[0] + u[0] * X + v[0] * Y), r2(o1[1] + u[1] * X + v[1] * Y)]; } });
  o.at = { x: r2(o.at.x + u[0] * dc - v[0] * dd), z: r2(o.at.z + u[1] * dc - v[1] * dd) }; if (o.block.at) o.block.at = o.at;
  comp.date = new Date().toISOString(); comp.source = 'indice-v2-' + KEY; if (comp.largeur != null) comp.largeur = newLen; if (comp.profondeur != null) comp.profondeur = newDepth;
  b.composition = comp; b.len = newLen; b.depth = newDepth; b.largeurs = Object.assign({}, b.largeurs || {}, L); if (b.profondeurCompo != null) b.profondeurCompo = newDepth;
  if (b.noyauX != null) b.noyauX = r2(ref.mx(b.noyauX) - minL);
  delete b.unitesProgramme;
  const lg = comp.levels.flatMap(l => l.plan.rooms.filter(r => r.logt)), te = comp.levels.flatMap(l => l.plan.rooms.filter(r => r.type === 'varangue'));
  rapport.blocs.push({ nom: b.name, lenAvant: len, lenApres: newLen, depthAvant: depth0, depthApres: newDepth, deplacement: r2(dc), logements: lg.length,
    axes: r2(lg.reduce((s, r) => s + r.w * r.d, 0)), terrasses: r2(te.reduce((s, r) => s + r.w * r.d, 0)),
    parType: lg.reduce((a, r) => { const t = r.typo + ' ' + r.w + '×' + r.d; a[t] = (a[t] || 0) + 1; return a; }, {}) });
}
// plafond de logements (--total=N) : les logements du rez en trop sont retirés, en commençant par le dernier posé (les lames ne changent pas)
{ const tot = +((process.argv.find(x => x.startsWith('--total=')) || '').slice(8)); if (tot) {
  const blocsB = ops.filter(o => o.type === 'build').map(o => o.block);
  let n = blocsB.reduce((m, b) => m + b.composition.levels.reduce((k, l) => k + l.plan.rooms.filter(r => r.logt).length, 0), 0);
  for (const b of blocsB.slice().reverse()) { const pl = b.composition.levels[0].plan;
    while (n > tot && pl.rooms.some(r => /^rdc-h2-/.test(r.id))) { const i = pl.rooms.map(r => r.id).lastIndexOf(pl.rooms.filter(r => /^rdc-h2-/.test(r.id)).slice(-1)[0].id); pl.rooms.splice(i, 1); n--;
      const rb = (rapport.rdc || []).find(x => x.bloc === b.name); if (rb) rb.logements--; const bl = rapport.blocs.find(x => x.nom === b.name); if (bl) bl.logements--; } }
  rapport.total = n; } }
// clôtures et accès : programme v2 sans crèche ; extrémités posées sur une façade recalées sur la lame transformée
const sansCreche = o => !(o.type === 'access' && o.usage === 'crèche') && !(o.type === 'fence' && o.attach === 'cour-creche');
P.delta.scenarios.v1.ops = ops.filter(sansCreche);
for (const o of P.delta.scenarios.v1.ops.filter(o => o.type === 'fence' && !o.closed && o.pts.length === 2)) {
  if (o.zone && o.zone.gauche === 'cour-enfants') o.zone.gauche = 'cour-residents';
  o.pts = o.pts.map(p => { for (const t of TRANSFOS) { const q = t.f(p); if (q) { rapport.alertes.push({ bloc: t.nom, code: 'CLOTURE_RECALEE', message: (o.attach || o.id) + ' : ' + JSON.stringify(p) + ' → ' + JSON.stringify(q) }); return q; } } return p; });
}
P.delta.collectif = Object.assign({}, P.delta.collectif || {}, { cibles: { T1s: MIXTE ? 20 : 16, T1: 25, T1bis: 30 }, typeMap: { T1s: 'T1', T1: 'T1', T1bis: 'T1' } });
fs.writeFileSync(ROOT + '/data/projets/' + P.id + '.json', JSON.stringify(P));
fs.writeFileSync(process.argv[3] || 'rapport-v2-' + KEY + '.json', JSON.stringify(rapport, null, 1));
console.log('==', P.id, CEL.titre, 'largeurs aux axes', JSON.stringify(L), 'profondeur cellule', CEL.D, 'terrasse', DT);
let n = 0, s = 0; for (const bl of rapport.blocs) { n += bl.logements; s += bl.axes; console.log('  ', bl.nom, bl.lenAvant, '→', bl.lenApres, '| prof', bl.depthAvant, '→', bl.depthApres, '|', bl.logements, 'lgts', JSON.stringify(bl.parType)); }
console.log('   total', n, 'logements,', r2(s), 'm² aux axes'); if (rapport.colonnes) console.log('   colonnes retirées :', JSON.stringify(rapport.colonnes)); if (rapport.rdc) console.log('   rez :', JSON.stringify(rapport.rdc)); rapport.alertes.forEach(a => console.log('   !', a.bloc, a.niveau, a.message));
process.exit(0);
