// plans_lotissement.mjs — Grand Canal · scénario 4 « lotissement dense » : PLANS DE NIVEAU composés par les moteurs de houseg-speech.
// Chaque maison est un duplex de MAISON (houseg engine/mac/collectif/cellule-composition.js, `duplex.maison` : étage en enfilade rue /
// jardin, évolution du 30/11/2026, sonde tools/probe-maison-etroite.mjs) ; chaque logement de plot est une cellule de collectif
// (accès par la coursive centrale, façade sur la rue ou sur la cour, pignons libres). Baies : baies-regle.js#poserBaies.
// Lit report/lotissement/geometrie.json (src/lotissement.py) ; écrit report/lotissement/niveaux/niveau-{0,1,2}.svg et plans.json.
// Usage : node src/plans_lotissement.mjs [--houseg=C:/GITHUB/houseg-speech]
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const ICI = path.dirname(fileURLToPath(import.meta.url));
const arg = (k, d) => { const a = process.argv.find((x) => x.startsWith('--' + k + '=')); return a ? a.slice(k.length + 3) : d; };
const HG = arg('houseg', 'C:/GITHUB/houseg-speech').replace(/\\/g, '/');
const U_ = (p) => 'file:///' + HG + '/' + p;
const { chargerRegles } = await import(U_('engine/mac/collectif/regles.js'));
const { composerCellule } = await import(U_('engine/mac/collectif/cellule-composition.js'));
const { poserBaies } = await import(U_('engine/mac/collectif/baies-regle.js'));
const R = await chargerRegles(async (p) => JSON.parse(fs.readFileSync(HG + '/' + p, 'utf8')));
// le MOTEUR D'ESCALIER de houseg (le même que la page poc-creation-collectif : escalierDe + tracé, nez numérotés, coupe à 1,20 m, foulée, trémie)
const ESC = await import(U_('engine/mac/collectif/escaliers.js'));
ESC.configurerEscaliers(JSON.parse(fs.readFileSync(HG + '/data/stair-norms.master.json', 'utf8')));
const H_ETAGE = 2.7, H_PLOT = 2.8;       // plancher à plancher : maisons (master collectif hauteur_etage_m) ; plots au-dessus du parking

const G = JSON.parse(fs.readFileSync(path.join(ICI, '..', 'report', 'lotissement', 'geometrie.json'), 'utf8'));
const OUT = path.join(ICI, '..', 'report', 'lotissement', 'niveaux'); fs.mkdirSync(OUT, { recursive: true });

// ───────── composition ─────────
// volée droite CONFORME de 1,20 × 4,40 m le long du mitoyen (escalierDe : « volée droite », conforme et logée à 2,70 m) ; l'ancienne cage
// 1,00-1,20 × 3,00-3,20 m ne recevait qu'un pas-de-loup non conforme (2h+g 0,52 m, girons de 12 cm)
const ESC_CAGE = { w: 1.4, d: 3.6 };   // (repli ; la cage vient de geometrie.json : m.esc) quarts tournants aux deux bouts
function maison(m) {
  // varangue au rez côté jardin : 'saillie' (sous auvent, l'étage garde la profondeur du corps) ou 'sous' (rentrée sous l'étage)
  const typo = m.t, W = Math.round(m.w * 100) / 100, D = Math.round(m.d * 100) / 100, dv = m.var || 0;
  const esc = { x: 0, y: 0, ...(m.esc || ESC_CAGE) };
  const base = (niveau, DD, dvv) => ({ id: `m-${niveau}`, unit: '1', code: `1-${typo}`, typo, niveau, x: 0, y: 0, rot: 0, W, D: DD, dv: dvv, forme: 'lame',
    cotes: { acces: 'rue', facade: dvv > 0 ? 'varangue' : 'jardin', gauche: 'mitoyen', droite: 'mitoyen' }, traversant: true, entree: 'palier' });
  const bas = base(1, D, dv), haut = base(2, m.var_mode === 'saillie' ? Math.round((D - dv) * 100) / 100 : D, 0);
  // maison sous combles (m.combles : toit à deux pans parallèle à la rue) ; varangue au rez seulement (duplex.varangueRez, houseg 30/11)
  const extra = { maison: true, ...(m.combles ? { combles: m.combles } : {}), ...(m.var_mode === 'saillie' && dv > 0 ? { varangueRez: dv } : {}) };
  bas.duplex = { role: 'bas', avec: haut.id, jour: 'bas', escalier: { ...esc }, ...extra };
  haut.duplex = { role: 'haut', avec: bas.id, jour: 'bas', escalier: { ...esc }, ...extra };
  haut.porteX = null; haut.entree = undefined;
  return { bas: poserBaies(composerCellule(bas, R, {}), bas, R), haut: poserBaies(composerCellule(haut, R, {}), haut, R) };
}
function cellulePlot(typo, W, D, gauche = 'libre', droite = 'libre') {
  const t = { id: 'p', unit: '1', code: '1-' + typo, typo, niveau: 1, x: 0, y: 0, rot: 0, W, D, dv: 1.5, forme: 'lame',
    cotes: { acces: 'coursive', facade: 'varangue', gauche, droite }, traversant: true, entree: 'palier' };
  return poserBaies(composerCellule(t, R, {}), t, R);
}

// repère d'une cellule : origine F (angle avant), x le long de u, y vers l'intérieur (sens s)
const pt = (F, u, v, x, y) => [F[0] + u[0] * x + v[0] * y, F[1] + u[1] * x + v[1] * y];
const POSES = { 0: [], 1: [], 2: [] };      // { cel, F, u, v, typo, nom }
const ALERTES = [];
G.maisons.forEach((m, i) => {
  const { bas, haut } = maison(m);
  const sens = orienterVolee(bas, haut);
  const F = [m.p0[0] + m.n[0] * m.d, m.p0[1] + m.n[1] * m.d];          // façade avant (rue / cheminement)
  const v = [-m.n[0], -m.n[1]];                                       // y canonique : de l'accès vers le jardin
  POSES[0].push({ cel: bas, F, u: m.u, v, typo: m.t, nom: 'M' + (i + 1), sens });
  POSES[1].push({ cel: haut, F, u: m.u, v, typo: m.t, nom: 'M' + (i + 1), niveauHaut: true, sens });
  for (const c of [bas, haut]) for (const a of c.alertes || []) if (/IMPOSSIBLE|SOUPLE|REDUIT|MANQU/.test(a.code)) ALERTES.push(`M${i + 1} ${m.t} ${m.w} m : ${a.code}`);
});
const U = G.U, N = G.N, a0 = G.a0;
const P = (s, d) => [a0[0] + U[0] * s + N[0] * d, a0[1] + U[1] * s + N[1] * d];
// plot : côté rue (profondeur Dr) | coursive | côté cour (Dc) ; un côté = une cellule de 10,5 m ou deux cellules mitoyennes
G.plots.forEach((p) => {
  for (const k of [1, 2]) {
    for (const [cote, cells, D, d, v] of [['rue', p.rue[k - 1], p.Dr, p.d0 + p.Dr, [-N[0], -N[1]]], ['cour', p.cour[k - 1], p.Dc, p.d0 + p.Dr + p.coursive, N]]) {
      let off = 0;
      cells.forEach(([typo, W], j) => {
        const c = cellulePlot(typo, W, D, j > 0 ? 'mitoyen' : 'libre', j < cells.length - 1 ? 'mitoyen' : 'libre');
        POSES[k].push({ cel: c, F: P(p.s0 + off, d), u: U, v, typo, nom: `${p.nom} ${cote}${cells.length > 1 ? ' ' + (j + 1) : ''}`, plot: true });
        for (const a of c.alertes || []) if (/IMPOSSIBLE|SOUPLE|REDUIT|MANQU/.test(a.code)) ALERTES.push(`plot ${p.nom} N${k} ${cote} ${typo} : ${a.code}`);
        off += W;
      });
    }
  }
});

// ───────── dessin (SVG en mètres, repère du site : x est, z sud) ─────────
const X0 = -38, Z0 = -82, WX = 95, WZ = 92;     // 92 m de haut : 368 mm au 1/250 (A2)
const FOND = { sejour: '#fdf1d8', chambre: '#e4eefb', cuisine: '#eef6e3', sdb: '#dff2f0', wc: '#dff2f0', cellier: '#eceff1', degagement: '#f3f3f1', entree: '#f3f3f1', varangue: '#e6f2e0', loggia: '#e6f2e0', rangement: '#ecebe6', escalier: '#ffffff', placard: '#ecebe6' };
const LIB = { sejour: 'Séjour', chambre: 'Ch.', cuisine: 'Cuis.', sdb: 'SdB', wc: 'WC', cellier: 'Cel.', degagement: 'Dég.', entree: 'Ent.', varangue: 'Var.', rangement: 'Rgt', escalier: '' };
const TEINTE = { T1: '#f7d9a6', T2: '#cfe1f6', T3: '#f4c6c0', T4: '#d9ccf0' };
const f2 = (v) => (Math.round(v * 100) / 100).toString();
const poly = (pts, attrs) => `<path d="M${pts.map((q) => f2(q[0]) + ' ' + f2(q[1])).join(' L')} Z" ${attrs}/>`;
const ligne = (a, b, attrs) => `<line x1="${f2(a[0])}" y1="${f2(a[1])}" x2="${f2(b[0])}" y2="${f2(b[1])}" ${attrs}/>`;
const lisible = (ang) => { while (ang > 90) ang -= 180; while (ang < -90) ang += 180; return ang; };
const texte = (p, s, size, ang, attrs = '') => `<text x="${f2(p[0])}" y="${f2(p[1])}" font-size="${size}" text-anchor="middle" dominant-baseline="middle" transform="rotate(${f2(ang)} ${f2(p[0])} ${f2(p[1])})" ${attrs}>${s}</text>`;

function fond(niveau) {
  const o = [];
  for (const r of G.routes) {
    const pts = r.pts; for (let i = 0; i + 1 < pts.length; i++) o.push(ligne(pts[i], pts[i + 1], `stroke="#e7e7e7" stroke-width="${r.w}" stroke-linecap="round"`));
  }
  for (const b of G.voisins) o.push(poly(b, 'fill="#ecebe5" stroke="#b9b6ad" stroke-width="0.08"'));
  o.push(poly(G.lot, 'fill="#f5f8ef" stroke="none"'));
  for (const g of G.r1) o.push(poly(g, 'fill="#d6e9c9" stroke="none"'));
  for (const t of G.arbres_lidar) o.push(`<circle cx="${f2(t.x)}" cy="${f2(t.z)}" r="${f2(t.r * 0.75)}" fill="#bcd9a9" fill-opacity="0.55" stroke="#8fb87d" stroke-width="0.06"/>`);
  for (const m of G.maisons) for (const j of m.jardin) o.push(poly(j, 'fill="#e6f1da" stroke="#9cbf8a" stroke-width="0.08"'));
  for (const g of G.chemins) o.push(poly(g, 'fill="#efe5d1" stroke="#d1bf9b" stroke-width="0.06"'));
  for (const g of [...G.allees, ...G.acces]) o.push(poly(g, 'fill="#dadada" stroke="none"'));
  for (const g of G.vert || []) o.push(poly(g, 'fill="#cfe6b8" stroke="#8fb87d" stroke-width="0.06"'));
  for (const g of G.placette || []) o.push(poly(g, 'fill="#efe2c4" stroke="#c9a96e" stroke-width="0.08"'));
  for (const g of G.entree || []) o.push(poly(g, 'fill="#e9dcc0" stroke="#5f9a46" stroke-width="0.35"'));
  for (const g of G.artere || []) o.push(poly(g, 'fill="#e9dcc0" stroke="#5f9a46" stroke-width="0.35"'));
  for (const g of G.locaux || []) { o.push(poly(g, 'fill="#3f5a99" fill-opacity="0.85" stroke="#1f2f5a" stroke-width="0.12"')); const c = g.reduce((a, q) => [a[0] + q[0] / g.length, a[1] + q[1] / g.length], [0, 0]); o.push(texte(c, 'Locaux', 0.55, lisible(Math.atan2(G.U[1], G.U[0]) * 180 / Math.PI), 'fill="#fff" font-weight="bold"')); }
  if (niveau === 0) {
    for (const g of G.places) o.push(poly(g, 'fill="#fff" stroke="#8a96b0" stroke-width="0.06"'));
    for (const pm of G.pmr || []) for (const g of pm) { o.push(poly(g, 'fill="#dbe7fb" stroke="#1c4f9c" stroke-width="0.08"')); const c = g.reduce((a, q) => [a[0] + q[0] / g.length, a[1] + q[1] / g.length], [0, 0]); o.push(texte(c, 'PMR', 0.6, lisible(Math.atan2(G.N[1], G.N[0]) * 180 / Math.PI), 'fill="#1c4f9c" font-weight="bold"')); }
    for (const c of G.arbres) o.push(`<circle cx="${f2(c[0])}" cy="${f2(c[1])}" r="1.6" fill="#7fb56a" stroke="#4f8a3c" stroke-width="0.08"/>`);
    for (const p of G.plots) {
      o.push(poly(p.poly, 'fill="none" stroke="#5b2c83" stroke-width="0.14" stroke-dasharray="0.8 0.4"'));
      o.push(poly(p.escalier, 'fill="#fff" stroke="#222" stroke-width="0.12"'));
    }
    for (const g of G.dalle) o.push(poly(g, 'fill="none" stroke="#5b2c83" stroke-width="0.08" stroke-dasharray="0.3 0.3"'));
  } else {
    for (const g of G.places) o.push(poly(g, 'fill="#f4f4f4" stroke="#c7cbd6" stroke-width="0.04"'));
    if (niveau === 1) for (const g of G.dalle) o.push(poly(g, 'fill="#cfe5c0" stroke="#5b2c83" stroke-width="0.1"'));
  }
  return o.join('');
}

// Une volée dessinée par le moteur d'escalier de houseg dans sa cage (w en travers, d dans la fuite) ; P0(x, y) : repère local → plan.
// Rez : nez sous le plan de coupe (1,20 m) en trait plein, coupe en zigzag, flèche de montée depuis le pied ; étage : la volée vue d'en haut,
// la trémie en tirets, flèche jusqu'à l'arrivée. Signale ce que le moteur juge non conforme ou débordant.
const ESC_NOTES = [];
function volee(w, d, hauteur, inverser) {
  let e = null;
  for (const dd of [0, 0.1, 0.2, 0.3]) for (const ww of [0, 0.1]) {
    if (e && e.conforme && e.loge) break;
    const r = ESC.escalierDe({ w: w - ww, d: d - dd }, { hauteur, usage: 'habitation', inverser: !!inverser });
    if (r && r.ok && r.trace && (!e || (r.conforme && r.loge))) e = r;
  }
  return e;
}
// SENS DE LA VOLÉE d'une maison : le départ tourné vers l'entrée (rez), l'arrivée tournée vers le dégagement (étage) — on essaie les quatre
// orientations (miroir en travers, pied à l'un ou l'autre bout) et on garde celle dont la foulée part le plus près de l'entrée et arrive le
// plus près du dégagement (Mathias, 30/11 : « palier de départ, palier d'arrivée qui tourne pour aller vers les dégagements »)
function orienterVolee(bas, haut) {
  const pe = bas.pieces.find((q) => q.type === 'escalier'); if (!pe) return {};
  const ctr = (q) => q ? [q.x + q.w / 2, q.y + q.d / 2] : null;
  const ent = ctr(bas.pieces.find((q) => q.type === 'entree') || bas.pieces.find((q) => q.type === 'sejour'));
  const deg = ctr(haut.pieces.find((q) => q.type === 'degagement') || haut.pieces.find((q) => q.type === 'chambre'));
  const along = pe.d >= pe.w, w = along ? pe.w : pe.d, d = along ? pe.d : pe.w;
  let best = null;
  for (const inverser of [false, true]) {
    const e = volee(w, d, H_ETAGE, inverser); if (!e || !e.trace || !(e.trace.foulee || []).length) continue;
    for (const miroir of [false, true]) {
      const loc = (q) => { const x = miroir ? w - q.x : q.x; return along ? [pe.x + x, pe.y + q.y] : [pe.x + q.y, pe.y + x]; };
      const F = e.trace.foulee, a = loc(F[0]), b = loc(F[F.length - 1]);
      const sc = (ent ? Math.hypot(a[0] - ent[0], a[1] - ent[1]) : 0) + (deg ? Math.hypot(b[0] - deg[0], b[1] - deg[1]) : 0);
      if (!best || sc < best.sc) best = { sc, inverser, miroir };
    }
  }
  return best || {};
}
function escalierHouseg(w, d, P0, o = {}) {
  // la cage de la pièce est arrondie à la trame (4,40 → 4,50 m) : la volée retenue est la première conforme ET logée, de la cage entière à 30 cm de moins
  const e = volee(w, d, o.hauteur || H_ETAGE, o.inverser);
  if (!e || !e.ok || !e.trace) { ESC_NOTES.push(`${o.nom || '?'} : pas d'escalier dans ${w} × ${d} m (${e && e.raison})`); return ''; }
  if (!e.conforme || !e.loge) ESC_NOTES.push(`${o.nom || '?'} : ${e.typologie} ${e.conforme ? '' : 'NON CONFORME '}${e.loge ? '' : 'débord ' + (e.debordMax || 0).toFixed(2) + ' m'}`);
  const ew = e.cfg && e.cfg.width ? w : w, T = e.trace, mx = (x) => (o.miroir ? w - x : x), Q = (q) => P0(mx(q.x), q.y), out = [];
  const L = (a, b, st) => out.push(ligne(a, b, st));
  const FIN = 'stroke="#222" stroke-width="0.04"', NEZ = 'stroke="#444" stroke-width="0.03"', NEZH = 'stroke="#999" stroke-width="0.02"';
  for (let i = 0; i < T.contour.length; i++) L(Q(T.contour[i]), Q(T.contour[(i + 1) % T.contour.length]), FIN);
  const kC = o.haut ? T.nez.length : Math.min(e.kCoupe, T.nez.length);
  T.nez.forEach(([a, b], k) => L(Q(a), Q(b), k < kC ? NEZ : NEZH));
  if (!o.haut && kC < T.nez.length) {
    const [a0, b0] = T.nez[kC], A = Q(a0), B = Q(b0), m = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2], dx = B[0] - A[0], dy = B[1] - A[1], l = Math.hypot(dx, dy) || 1, nx = -dy / l * 0.14, ny = dx / l * 0.14;
    L([A[0] + nx, A[1] + ny], [m[0] - nx, m[1] - ny], FIN); L([m[0] - nx, m[1] - ny], [B[0] + nx, B[1] + ny], FIN);
  }
  if (o.haut && T.tremie) { const t = T.tremie, c = [[t.x, t.y], [t.x + t.w, t.y], [t.x + t.w, t.y + t.h], [t.x, t.y + t.h]].map((q) => P0(mx(q[0]), q[1])); out.push(poly(c, 'fill="none" stroke="#c0392b" stroke-width="0.04" stroke-dasharray="0.2 0.12"')); }
  const Fo = T.foulee || [];
  if (Fo.length >= 2) {
    const kf = o.haut ? Fo.length : Math.max(2, Math.min(Fo.length, Math.round(Fo.length * (kC + 0.5) / (T.nez.length + 1))));
    const pts = Fo.slice(0, kf).map(Q);
    for (let i = 1; i < pts.length; i++) L(pts[i - 1], pts[i], 'stroke="#1a1a1a" stroke-width="0.035"');
    const z = pts[pts.length - 1], y = pts[pts.length - 2], dx = z[0] - y[0], dy = z[1] - y[1], l = Math.hypot(dx, dy) || 1, ux = dx / l, uy = dy / l;
    L(z, [z[0] - ux * 0.28 - uy * 0.16, z[1] - uy * 0.28 + ux * 0.16], 'stroke="#1a1a1a" stroke-width="0.035"'); L(z, [z[0] - ux * 0.28 + uy * 0.16, z[1] - uy * 0.28 - ux * 0.16], 'stroke="#1a1a1a" stroke-width="0.035"');
    out.push(`<circle cx="${f2(pts[0][0])}" cy="${f2(pts[0][1])}" r="0.09" fill="#1a1a1a"/>`);
  }
  return out.join('');
}

function cellule(pose) {
  const { cel, F, u, v } = pose, o = [];
  const R4 = (x, y, w, d) => [pt(F, u, v, x, y), pt(F, u, v, x + w, y), pt(F, u, v, x + w, y + d), pt(F, u, v, x, y + d)];
  const ang = lisible(Math.atan2(u[1], u[0]) * 180 / Math.PI);
  // enveloppe (murs)
  o.push(poly(R4(0, 0, cel.W, cel.D), `fill="${TEINTE[pose.typo] || '#eee'}" fill-opacity="0.35" stroke="#111" stroke-width="0.22"`));
  for (const p of cel.pieces) {
    const est = p.type === 'varangue' || p.type === 'loggia';
    o.push(poly(R4(p.x, p.y, p.w, p.d), `fill="${FOND[p.type] || '#f4f4f4'}" stroke="#333" stroke-width="${est ? 0.04 : 0.08}"${est ? ' stroke-dasharray="0.25 0.15"' : ''}`));
    if (p.type === 'escalier') {
      // pied côté entrée (y = 0), arrivée au bout de la cage, là où l'étage pose son palier
      const along = p.d >= p.w, P0 = along ? (a, b) => pt(F, u, v, p.x + a, p.y + b) : (a, b) => pt(F, u, v, p.x + b, p.y + a);
      o.push(escalierHouseg(along ? p.w : p.d, along ? p.d : p.w, P0, { haut: pose.niveauHaut, hauteur: H_ETAGE, nom: pose.nom, ...(pose.sens || {}) }));
    }
    const lib = LIB[p.type] ?? p.type;
    if (lib && p.w * p.d > 2.2 && Math.min(p.w, p.d) > 0.9) {
      const c = pt(F, u, v, p.x + p.w / 2, p.y + p.d / 2);
      o.push(texte([c[0], c[1] - 0.22], lib, 0.42, ang, 'font-weight="bold" fill="#333"'));
      if (!/varangue|loggia/.test(p.type)) o.push(texte([c[0], c[1] + 0.3], (Math.round(p.w * p.d * 10) / 10).toString().replace('.', ',') + ' m²', 0.32, ang, 'fill="#555"'));
    }
  }
  for (const d of cel.portes || []) {
    const ent = d.palière || d.entree, w = d.w || 0.9;
    const a = d.horiz ? pt(F, u, v, d.x - w / 2, d.y) : pt(F, u, v, d.x, d.y - w / 2), b = d.horiz ? pt(F, u, v, d.x + w / 2, d.y) : pt(F, u, v, d.x, d.y + w / 2);
    o.push(ligne(a, b, 'stroke="#fff" stroke-width="0.18"')); o.push(ligne(a, b, `stroke="${ent ? '#b3261e' : '#8d6e63'}" stroke-width="${ent ? 0.14 : 0.07}"`));
  }
  for (const q of (cel.baies || []).filter((x) => x.facade !== 'toit')) {
    const L = q.largeur || 1;
    const a = q.horiz ? pt(F, u, v, q.x - L / 2, q.y) : pt(F, u, v, q.x, q.y - L / 2), b = q.horiz ? pt(F, u, v, q.x + L / 2, q.y) : pt(F, u, v, q.x, q.y + L / 2);
    o.push(ligne(a, b, 'stroke="#fff" stroke-width="0.24"')); o.push(ligne(a, b, 'stroke="#1c7ed6" stroke-width="0.16"'));
  }
  // fenêtres de toit (en plan : le châssis projeté, largeur × hauteur × cos de la pente)
  for (const q of (cel.baies || []).filter((x) => x.facade === 'toit')) {
    const L = q.largeur || 0.78, H = (q.hauteur || 0.98) * Math.cos(((q.inclinaison || 35) * Math.PI) / 180);
    o.push(poly(R4(q.x - L / 2, q.y - H / 2, L, H), 'fill="none" stroke="#1c7ed6" stroke-width="0.05" stroke-dasharray="0.12 0.08"'));
  }
  // sous combles : limites où la hauteur sous rampant atteint 1,80 m (tirets)
  if (cel.combles && cel.combles.zoneHabitable) {
    const z = cel.combles.zoneHabitable;
    for (const y of [z.y0, z.y1]) if (y > 0.05 && y < cel.D - 0.05) o.push(ligne(pt(F, u, v, 0, y), pt(F, u, v, cel.W, y), 'stroke="#c0392b" stroke-width="0.05" stroke-dasharray="0.3 0.2"'));
  }
  // repère du logement
  const c0 = pt(F, u, v, cel.W / 2, -0.55);
  if (!pose.plot) o.push(texte(c0, `${pose.nom} · ${pose.typo}`, 0.42, ang, 'font-weight="bold" fill="#3b1c5a"'));
  return o.join('');
}

function svgNiveau(niveau, o = {}) {
  const corps = [fond(niveau), ...POSES[niveau].map(cellule)];
  // passerelles des plots (niveaux 1 et 2) : palier commun entre les deux plots, des coursives à l'arrivée de la cage partagée
  if (niveau > 0) for (const g of G.passerelles || []) corps.push(poly(g, 'fill="#d9d4cc" stroke="#5b2c83" stroke-width="0.1"'));
  const vusEsc = new Set();
  // escaliers extérieurs des plots (2,60 × 5,40 m, deux volées superposées : sol → N1, N1 → N2), dessinés par le moteur d'escalier ;
  // l'arrivée du côté de la coursive
  for (const p of G.plots) {
    const cle = p.escalier.map((q) => q.join(',')).join(';'); if (vusEsc.has(cle)) continue; vusEsc.add(cle);   // cage partagée : dessinée une fois
    const c0 = p.escalier[0], dS = (c0[0] - a0[0]) * N[0] + (c0[1] - a0[1]) * N[1], dc = p.d0 + p.Dr + p.coursive / 2;
    const wE = Math.hypot(p.escalier[1][0] - c0[0], p.escalier[1][1] - c0[1]), dE = Math.hypot(p.escalier[3][0] - c0[0], p.escalier[3][1] - c0[1]);
    const inverser = Math.abs(dS - dc) < Math.abs(dS + dE - dc);
    const P0 = (x, y) => [c0[0] + U[0] * x + N[0] * y, c0[1] + U[1] * x + N[1] * y];
    corps.push(poly(p.escalier, 'fill="#fff" stroke="#222" stroke-width="0.1"'));
    corps.push(escalierHouseg(wE, dE, P0, { haut: niveau === 2, hauteur: H_PLOT, inverser, nom: `escalier du plot ${p.nom}` }));
  }
  if (niveau === 0) for (const p of G.plots) {
    const c = p.poly.reduce((s, q) => [s[0] + q[0] / 4, s[1] + q[1] / 4], [0, 0]);
    corps.push(texte(c, `plot ${p.nom} · stationnement couvert`, 0.5, lisible(Math.atan2(U[1], U[0]) * 180 / Math.PI), 'fill="#5b2c83" font-weight="bold"'));
  }
  if (niveau === 2) for (const m of G.maisons) {
    const sa = m.var_mode === 'saillie' ? m.var : 0, F = [m.p0[0] + m.n[0] * sa, m.p0[1] + m.n[1] * sa], dd = m.d - sa;
    const pts = [F, [F[0] + m.u[0] * m.w, F[1] + m.u[1] * m.w], [F[0] + m.u[0] * m.w + m.n[0] * dd, F[1] + m.u[1] * m.w + m.n[1] * dd], [F[0] + m.n[0] * dd, F[1] + m.n[1] * dd]];
    corps.push(poly(pts, 'fill="#e2e2dc" stroke="#666" stroke-width="0.08"'));
  }
  // tracés de circulation (feuille « circulations ») : véhicules en brun depuis les deux accès, piétons en magenta depuis l'entrée commune
  if (o.circ && G.circulations) {
    const C = G.circulations, pl = (pts, st) => pts.length > 1 ? `<polyline points="${pts.map((q) => f2(q[0]) + ',' + f2(q[1])).join(' ')}" fill="none" ${st}/>` : '';
    corps.push(`<rect x="${X0}" y="${Z0}" width="${WX}" height="${WZ}" fill="#fff" fill-opacity="0.45"/>`);
    for (const v of C.vehicules) corps.push(pl(v.pts, 'stroke="#8b5a2b" stroke-width="0.9" stroke-opacity="0.85" stroke-linecap="round"'));
    for (const q of C.pietons) corps.push(pl(q.pts, 'stroke="#e0218a" stroke-width="0.45" stroke-opacity="0.8" stroke-linejoin="round" stroke-linecap="round"'));
    for (const q of C.pietons) if (q.pts.length) { const e = q.pts[q.pts.length - 1]; corps.push(`<circle cx="${f2(e[0])}" cy="${f2(e[1])}" r="0.35" fill="#e0218a"/>`); }
    const ent = C.entree; corps.push(`<circle cx="${f2(ent[0])}" cy="${f2(ent[1])}" r="1.4" fill="#e0218a"/>` + texte([ent[0], ent[1] - 2.2], 'entrée piétonne', 1.1, 0, 'fill="#e0218a" font-weight="bold"'));
    for (const a of C.acces_vehicules) corps.push(`<circle cx="${f2(a[0])}" cy="${f2(a[1])}" r="1.2" fill="#8b5a2b"/>` + texte([a[0] + 3.5, a[1]], 'accès véhicules', 1.0, 0, 'fill="#8b5a2b" font-weight="bold"'));
  }
  corps.push(poly(G.lot, 'fill="none" stroke="#d0021b" stroke-width="0.3" stroke-dasharray="2.4 0.8 0.5 0.8"'));
  corps.push(`<g transform="translate(${X0 + 5} ${Z0 + 7})"><polygon points="0,-4 1.4,1.6 0,0.6 -1.4,1.6" fill="#111"/><text x="0" y="-5" font-size="2" text-anchor="middle">N</text></g>`);
  corps.push(`<g transform="translate(${X0 + 4} ${Z0 + WZ - 6})"><rect width="10" height="0.6" fill="#111"/><rect x="10" width="10" height="0.6" fill="#fff" stroke="#111" stroke-width="0.12"/><text x="0" y="2.6" font-size="1.4">0</text><text x="10" y="2.6" font-size="1.4" text-anchor="middle">10</text><text x="20" y="2.6" font-size="1.4" text-anchor="middle">20 m</text></g>`);
  const ech = 250;
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${X0} ${Z0} ${WX} ${WZ}" width="${WX * 1000 / ech}mm" height="${WZ * 1000 / ech}mm" font-family="Arial">${corps.join('')}</svg>`;
}

for (const k of [0, 1, 2]) fs.writeFileSync(path.join(OUT, `niveau-${k}.svg`), svgNiveau(k));
fs.writeFileSync(path.join(OUT, 'circulations.svg'), svgNiveau(0, { circ: true }));
const shab = { 0: 0, 1: 0, 2: 0 };
for (const k of [0, 1, 2]) for (const p of POSES[k]) shab[k] += p.cel.shab || 0;
fs.writeFileSync(path.join(OUT, 'plans.json'), JSON.stringify({ alertes: ALERTES, escaliers: [...new Set(ESC_NOTES)], shab, poses: Object.fromEntries([0, 1, 2].map((k) => [k, POSES[k].map((p) => ({ nom: p.nom, typo: p.typo, shab: Math.round((p.cel.shab || 0) * 10) / 10, pieces: p.cel.pieces.map((q) => q.type) }))])) }, null, 1));
console.log('escaliers :', [...new Set(ESC_NOTES)].join(' ; ') || 'tous conformes et logés');
console.log('niveaux écrits dans', OUT, '| alertes :', ALERTES.length ? ALERTES.join(' ; ') : 'aucune', '| SHAB par niveau', JSON.stringify(shab));
