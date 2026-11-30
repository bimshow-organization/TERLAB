// types_poc.mjs — plans de « logements types » au tracé du POC « création collectif » de houseg-speech,
// calculés à partir des MÊMES données que le projet BVE : les exports `logements-v1-<bât>.bimshow-house.json` de la planche
// code-runner/docs/bve-pro/planches/grandcanal-v47r-rapport (composition BVE.Logements.composerBloc → exportBimshow).
//
// Réutilisé de houseg-speech (lecture seule, importé tel quel, jamais modifié) :
//   - engine/furnish/furnish-house.js + furniture-groups.js : le meublage de l'hôte (lits, armoires, séjour, cuisine séparée…)
//     = ce que le POC met dans « Copier le JSON » (modelePourHote) ; engine/furnish/furniture-symbols.js : les symboles de détail 2D
//     (oreillers, vasque, cuvette…), dessinés sur un faux canvas qui enregistre des tracés SVG ;
//   - engine/mac/collectif/flux-rtaa.js : les chemins d'air (alizé) d'une cellule, appelés sur une cellule reconstruite depuis l'export.
//   - la palette, les classes et la logique de tracé (poché, baies, abréviations, cotes, carrelage 30×30, lames de varangue,
//     appareils sanitaires de dessinerAppareils) sont portés de doc/poc-creation-collectif/poc-creation-collectif.{html,js}.
// Ce qui n'existe PAS dans l'export : voir README en fin de ce fichier (« ÉCARTS AU POC »).
//
// Usage : node types_poc.mjs [--out=<dossier>] [--houseg=C:/GITHUB/houseg-speech] [--planche=<dossier planche>]
import fs from 'fs';
import path from 'path';

const arg = (k, d) => { const a = process.argv.find(x => x.startsWith('--' + k + '=')); return a ? a.slice(k.length + 3) : d; };
const HG = arg('houseg', 'C:/GITHUB/houseg-speech').replace(/\\/g, '/');
const PLANCHE = arg('planche', 'C:/GITHUB/code-runner/docs/bve-pro/planches/grandcanal-v47r-rapport').replace(/\\/g, '/');
const OUT = arg('out', 'C:/GITHUB/TERLAB/docs/etudes/grandcanal-sidr/report/assets-types').replace(/\\/g, '/');
const RESULT = JSON.parse(fs.readFileSync(PLANCHE + '/sonde/result.json', 'utf8'));
fs.mkdirSync(OUT, { recursive: true });

// ───────────────────────── moteurs houseg (lecture seule) ─────────────────────────
const U = p => 'file:///' + HG + '/' + p;
const { furnishHouse } = await import(U('engine/furnish/furnish-house.js'));
const { chargerGroupes } = await import(U('engine/furnish/furniture-groups.js'));
const { drawFurnitureSymbol } = await import(U('engine/furnish/furniture-symbols.js'));
const { fluxCellule } = await import(U('engine/mac/collectif/flux-rtaa.js'));
chargerGroupes(JSON.parse(fs.readFileSync(HG + '/data/furniture-groups.master.json', 'utf8')));

// ───────────────────────── paramètres de l'étude ─────────────────────────
const PCMI = JSON.parse(fs.readFileSync(PLANCHE + '/pcmi.json', 'utf8'));
const AZ_LAME = +arg('az', PCMI.blocks[0].az);                       // azimut de l'axe de la lame (pcmi.json blocks[].az) : x local de l'export
const ORIENT_DEG = AZ_LAME - 90;             // rotation de la cellule canonique (accès au nord) vers le site, en degrés horaires
const VENT_DEG = 110;                        // alizé d'ESE, valeur par défaut de flux-rtaa.js (« d'où il vient »)
// cibles SIDR : lues dans le master du projet (--projet=<id> : delta.collectif.masters[...].surfaces_cibles.sidr) ; à défaut les valeurs de la demande SIDR du 20/10/2026. Jamais les cibles par défaut du moteur.
let CIBLES_SIDR = { T1: 35, T2: 54, T3: 68, T4: 81 };
if (arg('projet', '')) { const pj = JSON.parse(fs.readFileSync(arg('projet', ''), 'utf8')); const ms = pj.delta?.collectif?.masters || {}; for (const k of Object.keys(ms)) { const c = ms[k]?.surfaces_cibles?.sidr; if (c) CIBLES_SIDR = { T1: c.T1, T2: c.T2, T3: c.T3, T4: c.T4 }; } }
// choix des logements : { bâtiment, code, rôle }
const CHOIX = arg('choix', '') ? JSON.parse(fs.readFileSync(arg('choix', ''), 'utf8')) : [
  { id: 'T1-ext', bat: 1, code: '101-T1', type: 'T1', role: 'extrémité (pignon ouest)' },
  { id: 'T2-cou', bat: 2, code: '103-T2', type: 'T2', role: 'courant, entre deux voisins' },
  { id: 'T2-ext', bat: 1, code: '104-T2', type: 'T2', role: 'extrémité (pignon est)' },
  { id: 'T3-cou', bat: 1, code: '103-T3', type: 'T3', role: 'courant, entre deux voisins' },
  { id: 'T3-ext', bat: 2, code: '101-T3', type: 'T3', role: 'extrémité (pignon ouest)' },
  { id: 'T4-cou', bat: 1, code: '102-T4', type: 'T4', role: 'courant, entre deux voisins' },
];

// ───────────────────────── outils ─────────────────────────
const fr = (n, d = 2) => Number(n).toFixed(d).replace('.', ',');
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const F = n => (Math.round(n * 100) / 100).toString();
const TEINTE = { T1: 'var(--tT1)', T2: 'var(--tT2)', T3: 'var(--tT3)', T4: 'var(--tT4)' };

const EXPORTS = {}, FURN = {};
function chargerBat(b) {
  if (EXPORTS[b]) return EXPORTS[b];
  const f = PLANCHE + '/logements-v1-BtB' + b + '.bimshow-house.json';
  const m = JSON.parse(fs.readFileSync(f, 'utf8'));
  const maison = { ...m, rooms: m.rooms.filter(r => r.unit != null && r.polygon?.length >= 3) };   // comme modelePourHote du POC
  const res = furnishHouse(maison);
  EXPORTS[b] = m; FURN[b] = new Map((Array.isArray(res.rooms) ? res.rooms : Object.values(res.rooms)).map(r => [r.roomId, r]));
  return m;
}

// ───────────────────────── dessin des appareils sanitaires : port de dessinerAppareils (POC) ─────────────────────────
// entrée : fixture de l'export { type, polygon[4], face } ; sortie primitives { rects, lignes, ronds } en mètres
function fixturePrimitives(fx) {
  const xs = fx.polygon.map(p => p.x), ys = fx.polygon.map(p => p.y);
  const x = Math.min(...xs), y = Math.min(...ys), w = Math.max(...xs) - x, d = Math.max(...ys) - y;
  const out = { rects: [], lignes: [], ronds: [] };
  const t = fx.type;
  if (t === 'wc') {
    const f = fx.face || 'S', dos = 0.18;
    out.rects.push(f === 'S' ? [x, y, w, dos] : f === 'N' ? [x, y + d - dos, w, dos] : f === 'E' ? [x, y, dos, d] : [x + w - dos, y, dos, d]);
    const along = f === 'S' || f === 'N';
    const c0 = f === 'S' ? [x + w / 2, y + dos + 0.25] : f === 'N' ? [x + w / 2, y + d - dos - 0.25] : f === 'E' ? [x + dos + 0.25, y + d / 2] : [x + w - dos - 0.25, y + d / 2];
    const ra = along ? Math.min(0.18, w / 2) : 0.25, rb = along ? 0.25 : Math.min(0.18, d / 2);
    for (let i = 0; i < 16; i++) { const a = i / 16 * 2 * Math.PI, b = (i + 1) / 16 * 2 * Math.PI; out.lignes.push([c0[0] + ra * Math.cos(a), c0[1] + rb * Math.sin(a), c0[0] + ra * Math.cos(b), c0[1] + rb * Math.sin(b)]); }
  } else if (t === 'douche') { out.rects.push([x, y, w, d]); out.lignes.push([x, y, x + w, y + d]); }
  else if (t === 'baignoire') out.rects.push([x, y, w, d], [x + 0.08, y + 0.08, w - 0.16, d - 0.16]);
  else if (t === 'double-vasque') { out.rects.push([x, y, w, d]); const enX = w >= d; out.ronds.push(enX ? [x + w * 0.27, y + d / 2, Math.min(d, w) * 0.28] : [x + w / 2, y + d * 0.27, Math.min(d, w) * 0.28], enX ? [x + w * 0.73, y + d / 2, Math.min(d, w) * 0.28] : [x + w / 2, y + d * 0.73, Math.min(d, w) * 0.28]); }
  else { out.rects.push([x, y, w, d]); out.ronds.push([x + w / 2, y + d / 2, Math.min(w, d) * (t === 'lave-linge' ? 0.36 : 0.3)]); }
  return out;
}

// ───────────────────────── faux canvas : enregistre les symboles de furniture-symbols.js en SVG ─────────────────────────
function fauxCanvas(k, sortie) {
  let d = '', fill = null, stroke = null, lw = 1, dash = null;
  const mapC = c => {
    if (!c) return null;
    let m = /^rgba\(15,23,42,([\d.]+)\)$/.exec(c); if (m) return { c: 'var(--sInk)', o: +m[1] };
    m = /^#ffffff([0-9a-f]{2})$/i.exec(c); if (m) return { c: 'var(--sSheet)', o: parseInt(m[1], 16) / 255 };
    if (c === '#ffffffcc') return { c: 'var(--sSheet)', o: 0.8 };
    return { c, o: 1 };
  };
  const cx = {
    save() { }, restore() { dash = null; }, setLineDash(a) { dash = a; },
    beginPath() { d = ''; }, moveTo(x, y) { d += 'M' + F(x) + ' ' + F(y); }, lineTo(x, y) { d += 'L' + F(x) + ' ' + F(y); }, closePath() { d += 'Z'; },
    set fillStyle(v) { fill = v; }, set strokeStyle(v) { stroke = v; }, set lineWidth(v) { lw = v; },
    fill() { const m = mapC(fill); if (m) sortie.push('<path d="' + d + '" fill="' + m.c + '" fill-opacity="' + F(m.o) + '" stroke="none"/>'); },
    stroke() { const m = mapC(stroke); if (m) sortie.push('<path d="' + d + '" fill="none" stroke="' + m.c + '" stroke-opacity="' + F(m.o) + '" stroke-width="' + F(lw * k / 55) + '"' + (dash ? ' stroke-dasharray="' + dash.map(v => F(v * k / 55)).join(' ') + '"' : '') + ' stroke-linejoin="round"/>'); },
  };
  return cx;
}

// ───────────────────────── extraction d'un logement ─────────────────────────
function logementDe(choix) {
  const m = chargerBat(choix.bat);
  const unit = m.units.find(u => u.code === choix.code);
  if (!unit) throw new Error('logement introuvable : ' + choix.code);
  const ids = new Set(unit.rooms), rooms = m.rooms.filter(r => ids.has(r.id));
  const floor = rooms[0].floor;
  const walls = m.walls.filter(w => w.floor === floor && (ids.has(w.room_left) || ids.has(w.room_right)));
  const xs = rooms.flatMap(r => r.polygon.map(p => p.x)), ys = rooms.flatMap(r => r.polygon.map(p => p.y));
  const bb = { x0: Math.min(...xs), y0: Math.min(...ys), x1: Math.max(...xs), y1: Math.max(...ys) };
  const meubles = [];
  for (const r of rooms) { const fr_ = FURN[choix.bat].get(r.id); if (fr_) for (const p of fr_.placements || []) meubles.push({ room: r, p }); }
  const resBloc = RESULT.logements.blocs.find(b => b.name === 'Bât. B' + choix.bat);
  const axeSomme = rooms.filter(r => r.type !== 'varangue').reduce((s, r) => s + r.areaAxe, 0);
  return { choix, unit, rooms, walls, bb, meubles, bloc: 'Bât. B' + choix.bat, niveau: floor === 0 ? 'RDC' : 'R+' + floor, shabAxe: Math.round(axeSomme * 100) / 100, shabNet: unit.shab, m };
}

// ───────────────────────── flux d'air (flux-rtaa.js) sur une cellule reconstruite depuis l'export ─────────────────────────
// repère canonique de la cellule : origine = coin nord-ouest de l'enveloppe (axes des murs), x vers l'est de la lame, y vers la varangue.
function fluxDe(L) {
  const ox = L.cell.x0, oy = L.cell.y0;
  const idLocal = id => id;
  const pieces = L.rooms.filter(r => r.type !== 'varangue').map(r => {
    const xs = r.polygon.map(p => p.x), ys = r.polygon.map(p => p.y);
    const x0 = Math.min(...xs) - ox, y0 = Math.min(...ys) - oy, x1 = Math.max(...xs) - ox, y1 = Math.max(...ys) - oy;
    return { id: r.id, type: r.type === 'rangement' ? 'placard' : r.type === 'entree' ? 'entree' : r.type, label: r.label, x: x0, y: y0, w: x1 - x0, d: y1 - y0, equipements: r.equipements || [] };
  });
  const parId = new Map(pieces.map(p => [p.id, p]));
  const baies = [], portes = [];
  const cote = (w, horiz, c) => horiz ? (Math.abs(c - (L.cell.y1 - oy)) < 0.25 ? 'facade' : 'acces') : (Math.abs(c - (L.cell.x0 - ox)) < 0.25 ? 'gauche' : 'droite');
  for (const w of L.walls) {
    const horiz = w.axis === 'H', len = Math.hypot(w.p2.x - w.p1.x, w.p2.y - w.p1.y);
    for (const o of w.openings) {
      const t = o.position_along, px = w.p1.x + (w.p2.x - w.p1.x) * t - ox, py = w.p1.y + (w.p2.y - w.p1.y) * t - oy;
      const left = w.room_left, right = w.room_right;
      if (o.type === 'window' || o.type === 'slider') {
        const piece = o.room;
        if (!parId.has(piece)) { if (!L.rooms.find(r => r.id === piece && r.type === 'varangue')) continue; }
        const rr = L.rooms.find(r => r.id === piece); if (!rr || rr.type === 'varangue') continue;
        const f = cote(w, horiz, horiz ? py : px), N = { acces: [0, -1], facade: [0, 1], gauche: [-1, 0], droite: [1, 0] }[f];
        const pm = o.menuiserie === 'jalousie' ? 0.65 : o.menuiserie === 'coulissant' ? 0.5 : 0.9;   // porosité forfaitaire : l'export ne la porte pas
        baies.push({ x: px, y: py, horiz, largeur: o.width, hauteur: o.height, piece, facade: f, normale: N, aireLibre: o.width * o.height * pm, menuiserie: o.menuiserie || 'battant' });
      } else if (o.type === 'door' || o.type === 'front_door') {
        if (o.type === 'front_door') {
          const piece = [left, right].find(i => parId.has(i));
          if (piece) portes.push({ x: px, y: py, horiz, w: o.width, relie: ['acces', piece], 'palière': true, entree: true });
        } else if (parId.has(left) && parId.has(right)) portes.push({ x: px, y: py, horiz, w: o.width, relie: [left, right] });
      }
    }
  }
  // l'accès par la porte palière n'est pas un passage d'air permanent (grille de protection inconnue) : flux-rtaa l'écarte comme le POC par défaut
  const cellule = { pieces, baies, portes, cotes: { acces: 'coursive' }, bilan: { art9: [] } };
  const R = { rtaa: { ouvertureInterne: 0.5 }, baies: { portes: { porte_interieure: { hauteur_m: 2.04 } }, acces_ouverts: ['coursive', 'rue', 'palier'] } };
  try {
    const f = fluxCellule(cellule, { rot: 0 }, R, { vent: VENT_DEG, orientationDeg: ORIENT_DEG });
    return { f, ox, oy, baies };
  } catch (e) { return { erreur: String(e && e.message || e), ox, oy, baies }; }
}

// ───────────────────────── rendu SVG d'un logement ─────────────────────────
const ABREV = p => {
  const n = String(p.label || '').match(/\d+/);
  switch (p.type) {
    case 'sejour': return /cuisine/i.test(p.label || '') ? 'Séj.-cuis.' : 'Séj.';
    case 'cuisine': return 'Cuis.';
    case 'chambre': return 'Ch.' + (n ? ' ' + n[0] : /parent/i.test(p.label || '') ? ' 1' : '');
    case 'sdb': return /wc/i.test(p.label || '') || (p.equipements || []).includes('wc') ? 'SdE·WC' : 'SdE';
    case 'wc': return 'WC'; case 'degagement': return 'Dgt'; case 'entree': return 'Ent.'; case 'cellier': return 'Cel.';
    case 'rangement': return 'Plac.'; case 'varangue': return 'Var.'; default: return '';
  }
};
const MENUI = o => o.menuiserie === 'coulissant' ? 'C' : o.menuiserie === 'jalousie' ? 'J' : 'B';

// k = pixels par mètre ; opts = { flux:true, theme }. Retourne { svg (fragment <g>), w, h } en px, origine (0,0) = coin haut gauche du cadre.
export function dessinerLogement(L, k, opts = {}) {
  const cadre = 1.7;                                   // marge (m) autour de l'enveloppe pour cotes, nord, textes
  const mg = opts.compact ? { l: 1.55, t: 1.5, r: 0.45, b: 2.55 } : { l: 2.2, t: 2.3, r: 2.7, b: 3.4 };      // marges gauche / haut / droite / bas (m) : cotes à l'extérieur
  const E = L.walls.reduce((e, w) => { const hw = w.thickness / 2; return { x0: Math.min(e.x0, w.p1.x - hw, w.p2.x - hw), y0: Math.min(e.y0, w.p1.y - hw, w.p2.y - hw), x1: Math.max(e.x1, w.p1.x + hw, w.p2.x + hw), y1: Math.max(e.y1, w.p1.y + hw, w.p2.y + hw) }; }, { x0: 1e9, y0: 1e9, x1: -1e9, y1: -1e9 });
  // enveloppe « cellule » = axes des murs de façade/séparatifs qui bornent le logement (hors varangue)
  const nonV = L.rooms.filter(r => r.type !== 'varangue');
  const vx = L.rooms.filter(r => r.type === 'varangue')[0];
  const sx = nonV.flatMap(r => r.polygon.map(p => p.x)), sy = nonV.flatMap(r => r.polygon.map(p => p.y));
  const wallsH = L.walls.filter(w => w.axis === 'H'), wallsV = L.walls.filter(w => w.axis === 'V');
  const yAcces = Math.min(...wallsH.filter(w => w.kind === 'acces').map(w => w.p1.y)), yFacade = Math.max(...wallsH.filter(w => w.kind === 'facade').map(w => w.p1.y));
  const xG = Math.min(...wallsV.filter(w => w.kind !== 'garde-corps').map(w => w.p1.x)), xD = Math.max(...wallsV.filter(w => w.kind !== 'garde-corps').map(w => w.p1.x));
  const yGC = Math.max(...L.walls.filter(w => w.kind === 'garde-corps').map(w => Math.max(w.p1.y, w.p2.y)), yFacade);
  L.cell = { x0: xG, y0: yAcces, x1: xD, y1: yFacade, yGC };
  const X0 = E.x0 - mg.l, Y0 = E.y0 - mg.t, X1 = E.x1 + mg.r, Y1 = Math.max(E.y1, yGC + 0.05) + mg.b;
  const W = (X1 - X0) * k, H = (Y1 - Y0) * k;
  const S = (x, y) => [(x - X0) * k, (y - Y0) * k], sx_ = x => (x - X0) * k, sy_ = y => (y - Y0) * k, m = v => v * k;
  const fs = 0.27 * (opts.fsMul || 1), fN = fs, fC = fs * 0.82;            // tailles de texte (m)
  const g = { fonds: [], sols: [], meubles: [], murs: [], baies: [], arcs: [], textes: [], cotes: [], flux: [], rep: [] };
  const rectPx = (x, y, w, d, cls, extra = '') => `<rect class="${cls}" x="${F(sx_(x))}" y="${F(sy_(y))}" width="${F(m(w))}" height="${F(m(d))}" ${extra}/>`;
  const line = (x0, y0, x1, y1, cls, extra = '') => `<line class="${cls}" x1="${F(sx_(x0))}" y1="${F(sy_(y0))}" x2="${F(sx_(x1))}" y2="${F(sy_(y1))}" ${extra}/>`;
  const txt = (x, y, s, f, cls, anchor = 'middle', extra = '') => `<text class="${cls}" x="${F(sx_(x))}" y="${F(sy_(y))}" font-size="${F(m(f))}" text-anchor="${anchor}" ${extra}>${esc(s)}</text>`;

  // 1. fonds des pièces ----------------------------------------------------------------
  const tint = TEINTE[L.unit.typo] || 'var(--tT2)';
  for (const r of L.rooms) {
    const xs = r.polygon.map(p => p.x), ys = r.polygon.map(p => p.y), x0 = Math.min(...xs), y0 = Math.min(...ys), w = Math.max(...xs) - x0, d = Math.max(...ys) - y0;
    const circ = r.type === 'degagement' || r.type === 'entree';
    const fill = circ ? 'var(--cCirc)' : r.type === 'varangue' ? 'color-mix(in srgb,' + tint + ' 55%, var(--sSheet))' : r.type === 'sdb' || r.type === 'wc' ? 'color-mix(in srgb,' + tint + ' 70%, var(--sCarre))' : r.type === 'cellier' || r.type === 'rangement' ? 'color-mix(in srgb,' + tint + ' 55%, var(--sPaper))' : tint;
    g.fonds.push(rectPx(x0, y0, w, d, 'piece', `fill="${fill}"`));
    // carrelage 30 × 30 (sdb, wc) et lames de la varangue : traits fins comme le POC
    if (r.type === 'sdb' || r.type === 'wc') { for (let x = x0 + 0.3; x < x0 + w - 0.01; x += 0.3) g.sols.push(line(x, y0, x, y0 + d, 't-hach')); for (let y = y0 + 0.3; y < y0 + d - 0.01; y += 0.3) g.sols.push(line(x0, y, x0 + w, y, 't-hach')); }
    if (r.type === 'varangue') for (let y = y0 + 0.15; y < y0 + d - 0.01; y += 0.15) g.sols.push(line(x0, y, x0 + w, y, 't-hach'));
  }

  // 2. mobilier : appareils sanitaires de l'export (fixtures), meublage de l'hôte pour le reste -------------
  const SKIP = new Set(['railing', 'mirror', 'hood', 'wallcab', 'plant', 'rug']);
  const withFixtures = new Set(L.rooms.filter(r => (r.fixtures || []).length).map(r => r.id));
  const placeNote = [];
  for (const r of L.rooms) for (const fx of r.fixtures || []) {
    const P = fixturePrimitives(fx);
    for (const [x, y, w, d] of P.rects) g.meubles.push(rectPx(x, y, w, d, 'meuble'));
    for (const [a, b, c, d] of P.lignes) g.meubles.push(line(a, b, c, d, 't-fin'));
    for (const [x, y, rr] of P.ronds) g.meubles.push(`<circle class="t-fin" cx="${F(sx_(x))}" cy="${F(sy_(y))}" r="${F(m(rr))}" fill="none"/>`);
  }
  for (const { room, p } of L.meubles) {
    if (SKIP.has(p.furnitureType)) continue;
    if (withFixtures.has(room.id) && ['shower', 'toilet', 'vanity', 'bathroom_sink', 'bathtub', 'washer'].includes(p.furnitureType)) continue;   // les appareils de l'export priment
    if (room.type === 'varangue' && p.furnitureType === 'railing') continue;
    const fp = p.footprint; if (!fp || fp.length < 4) continue;
    g.meubles.push(`<path class="meuble" d="M${fp.map(q => F(sx_(q.x)) + ' ' + F(sy_(q.y))).join('L')}Z"/>`);
    const cx = fauxCanvas(k, g.meubles);
    drawFurnitureSymbol(cx, p, (wx, wy) => ({ x: sx_(wx), y: sy_(wy) }), k);
  }

  // 3. murs : poché des axes épaissis ; garde-corps plus fin ------------------------------------------
  for (const w of L.walls) {
    const t = w.thickness, h = t / 2, hor = w.axis === 'H';
    const x0 = Math.min(w.p1.x, w.p2.x) - (hor ? h : h), x1 = Math.max(w.p1.x, w.p2.x) + h, y0 = Math.min(w.p1.y, w.p2.y) - h, y1 = Math.max(w.p1.y, w.p2.y) + h;
    const xa = hor ? x0 : w.p1.x - h, xb = hor ? x1 : w.p1.x + h, ya = hor ? w.p1.y - h : y0, yb = hor ? w.p1.y + h : y1;
    g.murs.push(rectPx(xa, ya, xb - xa, yb - ya, w.kind === 'garde-corps' ? 'poche gc' : 'poche'));
  }
  // 4. baies et portes : réserve papier, vitrage, hachures, arc d'ouverture ---------------------------------
  const portes = [];
  for (const w of L.walls) {
    const len = Math.hypot(w.p2.x - w.p1.x, w.p2.y - w.p1.y), ux = (w.p2.x - w.p1.x) / len, uy = (w.p2.y - w.p1.y) / len, nx = -uy, ny = ux, t = w.thickness;
    for (const o of w.openings) {
      const cx = w.p1.x + ux * len * o.position_along, cy = w.p1.y + uy * len * o.position_along, hw = o.width / 2, ht = t / 2 + 0.005;
      const corner = [[cx - ux * hw + nx * ht, cy - uy * hw + ny * ht], [cx + ux * hw + nx * ht, cy + uy * hw + ny * ht], [cx + ux * hw - nx * ht, cy + uy * hw - ny * ht], [cx - ux * hw - nx * ht, cy - uy * hw - ny * ht]];
      const poly = corner.map(([a, b]) => F(sx_(a)) + ' ' + F(sy_(b))).join('L');
      g.baies.push(`<path class="reserve" d="M${poly}Z"/>`);
      if (o.type === 'window' || o.type === 'slider') {
        // vitrage : deux traits dans l'épaisseur, hachures de la baie (le POC hachure la baie), coulissant : deux vantaux décalés
        g.baies.push(`<path class="t-baie" d="M${poly}Z" fill="url(#hbaie)"/>`);
        const a = [cx - ux * hw, cy - uy * hw], b = [cx + ux * hw, cy + uy * hw];
        g.baies.push(line(a[0], a[1], b[0], b[1], 't-baie-m'));
        if (o.type === 'slider') { const q = 0.035; g.baies.push(line(a[0] + nx * q, a[1] + ny * q, cx + nx * q, cy + ny * q, 't-baie-m'), line(cx - nx * q, cy - ny * q, b[0] - nx * q, b[1] - ny * q, 't-baie-m')); }
        if (o.menuiserie === 'jalousie') for (let s = -hw + 0.12; s < hw - 0.05; s += 0.12) g.baies.push(line(cx + ux * s - nx * ht * 0.6, cy + uy * s - ny * ht * 0.6, cx + ux * s + nx * ht * 0.6, cy + uy * s + ny * ht * 0.6, 't-baie-fin'));
      } else {
        // porte : vantail ouvert à 90° dans la pièce de `o.room`, charnière côté coin de la pièce, arc en tireté
        const r = L.rooms.find(q => q.id === o.room) || L.rooms.find(q => q.id === w.room_left) || L.rooms[0];
        const rxs = r.polygon.map(p => p.x), rys = r.polygon.map(p => p.y), rc = [(Math.min(...rxs) + Math.max(...rxs)) / 2, (Math.min(...rys) + Math.max(...rys)) / 2];
        let sg = (rc[0] - cx) * nx + (rc[1] - cy) * ny >= 0 ? 1 : -1;                   // côté de la pièce d'ouverture
        if (o.type === 'front_door') sg = (rc[0] - cx) * nx + (rc[1] - cy) * ny >= 0 ? 1 : -1;
        // charnière : le jambage le plus proche d'un mur perpendiculaire de cette pièce
        const dA = Math.abs(((cx - ux * hw) - Math.min(...rxs)) * Math.abs(ux) + ((cy - uy * hw) - Math.min(...rys)) * Math.abs(uy)), dB = Math.abs(((cx + ux * hw) - Math.max(...rxs)) * Math.abs(ux) + ((cy + uy * hw) - Math.max(...rys)) * Math.abs(uy));
        const hing = (dA <= dB) ? -1 : 1;
        const H0 = [cx + ux * hw * hing, cy + uy * hw * hing], tip = [H0[0] + nx * sg * o.width, H0[1] + ny * sg * o.width], free = [cx - ux * hw * hing, cy - uy * hw * hing];
        g.baies.push(line(H0[0], H0[1], tip[0], tip[1], 't-vantail'));
        // arc de la pointe du vantail (tip) au jambage libre
        const steps = 10, pts = []; for (let i = 0; i <= steps; i++) { const a = (i / steps) * Math.PI / 2; const dirT = [nx * sg, ny * sg], dirF = [-ux * hing, -uy * hing]; pts.push([H0[0] + (dirT[0] * Math.cos(a) + dirF[0] * Math.sin(a)) * o.width, H0[1] + (dirT[1] * Math.cos(a) + dirF[1] * Math.sin(a)) * o.width]); }
        g.arcs.push(`<path class="t-arc" d="M${pts.map(([a, b]) => F(sx_(a)) + ' ' + F(sy_(b))).join('L')}" fill="none"/>`);
        portes.push({ cx, cy, w: o.width, front: o.type === 'front_door', sg, nx, ny });
      }
    }
  }

  // 5. noms, surfaces, dimensions de chaque pièce -----------------------------------------------------------------
  const larg = (s, f) => s.length * 0.6 * f;
  for (const r of L.rooms) {
    const xs = r.polygon.map(p => p.x), ys = r.polygon.map(p => p.y), x0 = Math.min(...xs), y0 = Math.min(...ys), w = Math.max(...xs) - x0, d = Math.max(...ys) - y0;
    const cxm = x0 + w / 2, cym = y0 + d * (r.type === 'varangue' ? 0.62 : 0.5);
    const aire = fr(r.areaAxe, 2) + ' m²', dims = fr(w, 2) + ' × ' + fr(d, 2);
    const choix = [r.label, ABREV(r)].find(s => s && larg(s, fN) <= w - 0.2 && fN * 1.15 <= d);
    if (!choix) continue;
    const lig = [[choix, fN, 'nom']];
    if (larg(aire, fC) <= w - 0.2 && fN * 1.15 + fC * 1.25 <= d) lig.push([aire, fC, 'cote']);
    if (lig.length === 2 && larg(dims, fC) <= w - 0.2 && fN * 1.15 + fC * 2.5 <= d) lig.push([dims, fC, 'cote']);
    const Ht = lig.reduce((a, l) => a + l[1] * 1.2, 0); let y = cym - Ht / 2;
    for (const [s, f, cl] of lig) { y += f; g.textes.push(txt(cxm, y, s, f, cl)); y += f * 0.2; }
  }

  // 6. cotes (extérieures) : baies par façade, chaîne des pièces, total, profondeurs ------------------------------
  const cotes = [];
  const cote = (x0, y0, x1, y1, off, label, f, nrmSide) => {
    // ligne de cote parallèle au segment, décalée de `off` m du côté (nx, ny) ; traits d'attache et texte au milieu
    const L_ = Math.hypot(x1 - x0, y1 - y0), ux = (x1 - x0) / L_, uy = (y1 - y0) / L_, nx = nrmSide[0], ny = nrmSide[1];
    const a = [x0 + nx * off, y0 + ny * off], b = [x1 + nx * off, y1 + ny * off];
    cotes.push(line(a[0], a[1], b[0], b[1], 't-cote'));
    for (const [p, q] of [[a, [x0, y0]], [b, [x1, y1]]]) cotes.push(line(q[0] + nx * 0.12, q[1] + ny * 0.12, p[0] + nx * 0.1, p[1] + ny * 0.1, 't-cote'));
    for (const p of [a, b]) cotes.push(line(p[0] - ux * 0.08 - nx * 0.08, p[1] - uy * 0.08 - ny * 0.08, p[0] + ux * 0.08 + nx * 0.08, p[1] + uy * 0.08 + ny * 0.08, 't-cote-tick'));
    const horiz = Math.abs(uy) < 0.5, mx = (a[0] + b[0]) / 2 + nx * f * 0.55, my = (a[1] + b[1]) / 2 + ny * f * 0.55 + (horiz ? (ny > 0 ? f * 0.75 : 0) : 0);
    if (horiz) cotes.push(txt(mx, my + (ny < 0 ? 0 : 0), label, f, 'cote'));
    else cotes.push(`<text class="cote" transform="translate(${F(sx_((a[0] + b[0]) / 2 + nx * f * 0.3))} ${F(sy_((a[1] + b[1]) / 2))}) rotate(-90)" font-size="${F(m(f))}" text-anchor="middle">${esc(label)}</text>`);
  };
  // baies de la façade (sud de la cellule, y = yFacade) et de l'accès (y = yAcces)
  const baiesSur = (yy, pred) => L.walls.filter(w => w.axis === 'H' && Math.abs(w.p1.y - yy) < 0.01 && w.kind !== 'garde-corps').flatMap(w => w.openings.filter(pred).map(o => ({ o, c: w.p1.x + (w.p2.x - w.p1.x) * o.position_along })));
  const chBaies = (yy, sens) => { for (const { o, c } of baiesSur(yy, q => q.type === 'window' || q.type === 'slider')) cote(c - o.width / 2, yy, c + o.width / 2, yy, sens > 0 ? 0.55 : 0.55, `${MENUI(o)} ${Math.round(o.width * 100)}×${Math.round(o.height * 100)}`, fs * 0.72, [0, sens]); };
  chBaies(yAcces, -1);
  // chaîne des pièces côté façade : coupures = axes des murs verticaux qui touchent la façade
  const coupures = [...new Set([xG, xD, ...wallsV.filter(w => Math.abs(Math.max(w.p1.y, w.p2.y) - yFacade) < 0.01 && w.kind !== 'garde-corps').map(w => w.p1.x)].map(v => Math.round(v * 100) / 100))].sort((a, b) => a - b);
  const yb = Math.max(E.y1, yGC + 0.05);
  for (let i = 0; i + 1 < coupures.length; i++) if (coupures[i + 1] - coupures[i] > 0.9) cote(coupures[i], yb, coupures[i + 1], yb, 0.5, fr(coupures[i + 1] - coupures[i], 2), fs * 0.8, [0, 1]);
  if (coupures.length > 2) cote(xG, yb, xD, yb, 1.15, fr(xD - xG, 2), fs * 0.95, [0, 1]);
  // profondeurs : logement (accès → façade), varangue (façade → garde-corps)
  cote(xG, yAcces, xG, yFacade, 0.85, fr(yFacade - yAcces, 2), fs * 0.85, [-1, 0]);
  if (yGC > yFacade + 0.1) cote(xG, yFacade, xG, yGC, 0.85, fr(yGC - yFacade, 2), fs * 0.85, [-1, 0]);
  // numéro d'unité devant la porte palière, côté coursive
  const fd = portes.find(p => p.front);
  if (fd) g.textes.push(txt(fd.cx, fd.cy - 0.62, L.unit.unit + ' ' + L.unit.typo, fs * 1.05, 'nom-u'));

  // 7. flux d'air (flux-rtaa.js) : chemins de l'alizé, entrée (bleu) et sortie (orange) -----------------------
  let fluxInfo = null;
  if (opts.flux !== false) {
    const FX = fluxDe(L); fluxInfo = FX;
    if (FX.f) {
      // les chemins d'air sont bornés au gabarit de la cellule + 1,8 m (varangue comprise) : un pignon ouvert ne fait plus partir le chemin hors du plan (signalé dans les notes de la planche)
      const CM = 1.8, bx0 = L.cell.x0 - CM, bx1 = L.cell.x1 + CM, by0 = L.cell.y0 - CM, by1 = L.cell.y1 + CM;
      const P = pt => [Math.min(bx1, Math.max(bx0, pt[0] + FX.ox)), Math.min(by1, Math.max(by0, pt[1] + FX.oy))];
      for (const ch of FX.f.chemins || []) {
        const cls = ch.type === 'traversant' ? 'trav' : ch.type === 'balayage' ? 'bal' : ch.type === 'mono' ? 'mono' : 'tir';
        const pts = (ch.courbe && ch.courbe.length >= 4 && (ch.courbe.length - 1) % 3 === 0 ? bezier(ch.courbe) : ch.points).map(P);
        if (pts.length < 2) continue;
        const ext = ch.exterieur || null;
        g.flux.push(`<path class="fx fx-${cls}" d="M${pts.map(p => F(sx_(p[0])) + ' ' + F(sy_(p[1]))).join('L')}" fill="none" stroke-width="${F(m(0.05 + 0.04 * Math.min(1, ch.debit || 0.5)))}"/>`);
        const a = pts[pts.length - 1], b = pts[Math.max(0, pts.length - 3)], dx = a[0] - b[0], dy = a[1] - b[1], Ln = Math.hypot(dx, dy) || 1, ux = dx / Ln, uy = dy / Ln, hh = 0.22;
        g.flux.push(`<path class="fxp fp-${cls}" d="M${F(sx_(a[0] + ux * hh * 0.35))} ${F(sy_(a[1] + uy * hh * 0.35))}L${F(sx_(a[0] - ux * hh - uy * hh * 0.55))} ${F(sy_(a[1] - uy * hh + ux * hh * 0.55))}L${F(sx_(a[0] - ux * hh + uy * hh * 0.55))} ${F(sy_(a[1] - uy * hh - ux * hh * 0.55))}Z"/>`);
      }
      for (const e of FX.f.extractions || []) { const b = e.baie, p = P([b.x, b.y]); g.flux.push(`<circle class="fx-extr" cx="${F(sx_(p[0]))}" cy="${F(sy_(p[1]))}" r="${F(m(0.16))}" fill="none"/>`); }
      // points d'entrée / de sortie de l'air sur les baies
      const ent = new Set(), sor = new Set();
      for (const ch of FX.f.chemins || []) { if (ch.points?.length) { ent.add(ch.points[0].map(r3).join(',')); sor.add(ch.points[ch.points.length - 1].map(r3).join(',')); } }
      for (const s of ent) { const [x, y] = s.split(',').map(Number), p = P([x, y]); g.flux.push(`<circle class="fx-ent" cx="${F(sx_(p[0]))}" cy="${F(sy_(p[1]))}" r="${F(m(0.11))}"/>`); }
      for (const s of sor) { const [x, y] = s.split(',').map(Number), p = P([x, y]); g.flux.push(`<circle class="fx-sor" cx="${F(sx_(p[0]))}" cy="${F(sy_(p[1]))}" r="${F(m(0.11))}"/>`); }
    }
  }
  // 8. repères : nord (tourné de ORIENT) et alizé --------------------------------------------------------------------------
  if (!opts.compact) {
    const cx0 = E.x1 + 1.45, cy0 = E.y0 + 0.2, r0 = 0.5, a = -ORIENT_DEG * Math.PI / 180;   // le nord est tourné de −(az − 90)° vis-à-vis du haut du plan
    const nxv = Math.sin(a), nyv = -Math.cos(a);
    const tip = [cx0 + nxv * r0, cy0 + nyv * r0], bk = [cx0 - nxv * r0, cy0 - nyv * r0], pn = [-nyv, nxv];
    g.rep.push(`<circle class="t-cote" cx="${F(sx_(cx0))}" cy="${F(sy_(cy0))}" r="${F(m(r0))}" fill="none"/>`);
    g.rep.push(`<path class="nord" d="M${F(sx_(tip[0]))} ${F(sy_(tip[1]))}L${F(sx_(cx0 + pn[0] * r0 * 0.3))} ${F(sy_(cy0 + pn[1] * r0 * 0.3))}L${F(sx_(cx0 - pn[0] * r0 * 0.3))} ${F(sy_(cy0 - pn[1] * r0 * 0.3))}Z"/>`);
    g.rep.push(txt(cx0 + nxv * (r0 + 0.35), cy0 + nyv * (r0 + 0.35) + 0.1, 'N', fs, 'nom'));
    // alizé ESE (110°) : bearing → vecteur dans le plan (haut = azimut 333°…)
    const brg = (VENT_DEG + 180 - 0) * Math.PI / 180;                         // il VA vers VENT+180
    const rot = (brg - (AZ_LAME - 90 + 270 - 360 + 0) * Math.PI / 180);     // relatif au haut du plan (= azimut AZ_LAME − 90)
    const haut = (AZ_LAME - 90) * Math.PI / 180;                              // azimut du haut du plan
    const rel = brg - haut;                                                    // angle horaire par rapport au haut
    const vx2 = Math.sin(rel), vy2 = -Math.cos(rel);
    const wx0 = E.x1 + 1.45, wy0 = E.y0 + 2.55;
    g.rep.push(`<path class="fx-vent" d="M${F(sx_(wx0 - vx2 * 0.7))} ${F(sy_(wy0 - vy2 * 0.7))}L${F(sx_(wx0 + vx2 * 0.7))} ${F(sy_(wy0 + vy2 * 0.7))}" fill="none" stroke-width="${F(m(0.06))}"/>`);
    const ax = wx0 + vx2 * 0.7, ay = wy0 + vy2 * 0.7, hx = 0.2;
    g.rep.push(`<path class="fx-vent-p" d="M${F(sx_(ax + vx2 * 0.12))} ${F(sy_(ay + vy2 * 0.12))}L${F(sx_(ax - vx2 * hx - vy2 * hx * 0.55))} ${F(sy_(ay - vy2 * hx + vx2 * hx * 0.55))}L${F(sx_(ax - vx2 * hx + vy2 * hx * 0.55))} ${F(sy_(ay - vy2 * hx - vx2 * hx * 0.55))}Z"/>`);
    g.rep.push(txt(wx0, wy0 + 1.0, 'alizé', fs * 0.8, 'cote'), txt(wx0, wy0 + 1.25, 'ESE 110°', fs * 0.8, 'cote'));
    // échelle graphique 0-1-2 m, sous la chaîne de cotes
    const sbx = E.x0, sby = Y1 - 0.45;
    g.rep.push(line(sbx, sby, sbx + 2, sby, 't-fin', 'stroke-width="' + F(m(0.05)) + '"'), ...[0, 1, 2].map(i => line(sbx + i, sby - 0.12, sbx + i, sby + 0.12, 't-fin')), txt(sbx, sby + 0.42, '0', fs * 0.75, 'cote'), txt(sbx + 1, sby + 0.42, '1', fs * 0.75, 'cote'), txt(sbx + 2, sby + 0.42, '2 m', fs * 0.75, 'cote'));
  }
  // fond de la cellule : pas de fond (la feuille) — assemblage dans l'ordre du POC
  const svg = g.fonds.join('') + g.sols.join('') + g.meubles.join('') + g.murs.join('') + g.baies.join('') + g.arcs.join('') + g.flux.join('') + g.cotes.concat(cotes).join('') + g.textes.join('') + g.rep.join('');
  return { svg, w: W, h: H, fluxInfo, cell: L.cell, X0, Y0, k, mg };
}
const r3 = v => Math.round(v * 1000) / 1000;
function bezier(C, pas = 10) {
  const out = [C[0]];
  for (let i = 0; i + 3 < C.length; i += 3) { const [a, b, c, d] = [C[i], C[i + 1], C[i + 2], C[i + 3]]; for (let s = 1; s <= pas; s++) { const t = s / pas, u = 1 - t; out.push([0, 1].map(j => u * u * u * a[j] + 3 * u * u * t * b[j] + 3 * u * t * t * c[j] + t * t * t * d[j])); } }
  return out;
}

// ───────────────────────── thèmes (variables du POC) ─────────────────────────
export const CSS = {
  light: `--sPaper:#eae8e2;--sSheet:#f7f6f2;--sInk:#0d0d0d;--sHairline:#c9c6bd;--sMuted:#5a5a5a;--sAccent:#ff3b1f;--cCirc:#e7e2d3;--cBaie:#2f8fd0;--sCarre:#cfe0f5;--tT1:#efd9a2;--tT2:#cfe2bf;--tT3:#bcd5ea;--tT4:#ecc3bd;--fxEntree:#1f86e0;--fxSortie:#e06a1a;--fxTrav:#1f9f80;--fxBal:#8a62d8;--fxMono:#8a8a8a;--fxVent:#0d0d0d;--fxExtr:#9a8fb5;--fxTirage:#c99a1e;--eOk:#2f9f58;--eKo:#d23e33`,
  dark: `--sPaper:#050505;--sSheet:#121212;--sInk:#f2f0ea;--sHairline:#3a3a3a;--sMuted:#9a9a9a;--sAccent:#ff3b1f;--cCirc:#232120;--cBaie:#5bb4f0;--sCarre:#1d3550;--tT1:#4a3d1e;--tT2:#2b4126;--tT3:#1f3a50;--tT4:#4d2a26;--fxEntree:#3aa0ff;--fxSortie:#ff8a3a;--fxTrav:#35c2a0;--fxBal:#b08aff;--fxMono:#9a9a9a;--fxVent:#f2f0ea;--fxExtr:#a99cc8;--fxTirage:#e8c23a;--eOk:#3fbf6f;--eKo:#e2554a`,
};
export function styleSvg(theme, k) {
  const s = k / 100;   // les épaisseurs de trait de la feuille sont calées sur 100 px/m
  return `<style>
svg{${CSS[theme]}}
text{font-family:Consolas,'IBM Plex Mono','Courier New',monospace;fill:var(--sInk);paint-order:stroke;stroke:var(--sSheet);stroke-width:${F(3.2 * s)};stroke-linejoin:round}
text.nom{font-weight:700} text.nom-u{font-weight:700;fill:var(--sAccent)} text.cote{fill:var(--sMuted)} text.titre{font-family:'Arial Narrow',Arial,sans-serif;font-weight:700;letter-spacing:.04em}
.piece{stroke:none} .poche{fill:var(--sInk)} .poche.gc{opacity:.75} .reserve{fill:var(--sSheet)}
.meuble{fill:var(--sSheet);stroke:var(--sInk);stroke-width:${F(1.1 * s)};stroke-opacity:.7}
.t-fin{stroke:var(--sInk);stroke-width:${F(1.1 * s)};stroke-opacity:.7;fill:none}
.t-hach{stroke:var(--sMuted);stroke-width:${F(0.8 * s)};opacity:.55}
.t-baie{stroke:var(--cBaie);stroke-width:${F(1.2 * s)}} .t-baie-m{stroke:var(--cBaie);stroke-width:${F(2.0 * s)}} .t-baie-fin{stroke:var(--cBaie);stroke-width:${F(0.8 * s)}}
.t-vantail{stroke:var(--sInk);stroke-width:${F(2 * s)}} .t-arc{stroke:var(--sMuted);stroke-width:${F(1.1 * s)};stroke-dasharray:${F(4 * s)} ${F(4 * s)}}
.t-cote{stroke:var(--sMuted);stroke-width:${F(1 * s)}} .t-cote-tick{stroke:var(--sMuted);stroke-width:${F(1.6 * s)}}
.fx{stroke-linecap:round;stroke-linejoin:round;opacity:.8;fill:none} .fx-trav{stroke:var(--fxTrav)} .fx-bal{stroke:var(--fxBal)} .fx-mono{stroke:var(--fxMono)} .fx-tir{stroke:var(--fxTirage)}
.fxp{stroke:none;opacity:.95} .fp-trav{fill:var(--fxTrav)} .fp-bal{fill:var(--fxBal)} .fp-mono{fill:var(--fxMono)} .fp-tir{fill:var(--fxTirage)} .fx-ent{fill:var(--fxEntree)} .fx-sor{fill:var(--fxSortie)} .fx-extr{stroke:var(--fxExtr);stroke-width:${F(2 * s)}} .fx-vent{stroke:var(--fxVent)} .fx-vent-p{fill:var(--fxVent)} .nord{fill:var(--sAccent)}
</style>
<defs><pattern id="hbaie" width="${F(7 * s)}" height="${F(7 * s)}" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="${F(7 * s)}" stroke="var(--cBaie)" stroke-width="${F(1.2 * s)}" opacity=".75"/></pattern></defs>`;
}

// ───────────────────────── fiche (tableau des pièces et surfaces) ─────────────────────────
export function ficheLogement(L, x, y, wpx, k) {
  const fs = Math.max(11, k * 0.15), row = fs * 1.6;
  let s = '', yy = y;
  const T = (xx, yy_, str, o = '') => `<text x="${F(xx)}" y="${F(yy_)}" font-size="${F(fs)}" ${o}>${esc(str)}</text>`;
  const cA = x + wpx * 0.57, cN = x + wpx * 0.71, cD = x + wpx;
  s += T(x, yy, 'pièce', 'class="nom"') + T(cA, yy, 'm² axe', 'class="nom" text-anchor="end"') + T(cN, yy, 'm² nu', 'class="nom" text-anchor="end"') + T(cD, yy, 'dim. nu (m)', 'class="nom" text-anchor="end"');
  yy += row * 0.4; s += `<line x1="${x}" y1="${F(yy)}" x2="${x + wpx}" y2="${F(yy)}" stroke="var(--sHairline)" stroke-width="1"/>`;
  for (const r of L.rooms) {
    yy += row; const xs = r.polygon.map(p => p.x), ys = r.polygon.map(p => p.y), w = Math.max(...xs) - Math.min(...xs), d = Math.max(...ys) - Math.min(...ys);
    s += T(x, yy, r.label + (r.type === 'varangue' ? ' *' : ''), r.type === 'varangue' ? 'class="cote"' : '') + T(cA, yy, fr(r.areaAxe, 2), 'text-anchor="end"') + T(cN, yy, fr(r.area, 2), 'text-anchor="end" class="cote"') + T(cD, yy, fr(w, 2) + ' × ' + fr(d, 2), 'text-anchor="end" class="cote"');
  }
  yy += row * 0.4; s += `<line x1="${x}" y1="${F(yy)}" x2="${x + wpx}" y2="${F(yy)}" stroke="var(--sInk)" stroke-width="1.2"/>`;
  yy += row; const cible = CIBLES_SIDR[L.unit.typo], ec = L.shabAxe - cible;
  s += T(x, yy, 'SHAB du projet', 'class="nom"') + T(cA, yy, fr(L.shabAxe, 2), 'class="nom" text-anchor="end"') + T(cN, yy, fr(L.shabNet, 2), 'class="nom cote" text-anchor="end"');
  yy += row; s += T(x, yy, 'cible SIDR ' + L.unit.typo + ' : ' + cible + ' m²', 'class="nom"') + T(cD, yy, (ec >= 0 ? '+' : '') + fr(ec, 1) + ' m² (' + (ec >= 0 ? '+' : '') + fr(100 * ec / cible, 1) + ' %)', 'class="nom" text-anchor="end"');
  const va = L.rooms.find(r => r.type === 'varangue');
  if (va) { yy += row; s += T(x, yy, "* varangue : " + fr(va.areaAxe, 2) + " m² à l'axe, hors SHAB", 'class="cote"'); }
  return { svg: s, h: yy - y + row };
}

// ───────────────────────── export des fichiers ─────────────────────────
function feuilleLogement(L, k, theme) {
  const D = dessinerLogement(L, k);
  const pad = 20, titreH = 62, fw = 600;
  const fiche = ficheLogement(L, 0, 0, fw, k);
  const W = D.w + fw + pad * 3, H = Math.max(D.h, fiche.h + 40) + titreH + pad * 2;
  const tit = `${L.choix.type} · ${L.unit.code} · ${L.bloc} · ${L.niveau} — logement ${L.choix.role}`;
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${F(W)}" height="${F(H)}" viewBox="0 0 ${F(W)} ${F(H)}">${styleSvg(theme, k)}
<rect width="100%" height="100%" fill="var(--sSheet)"/>
<text class="titre" x="${pad}" y="${pad + 26}" font-size="26">${esc(tit.toUpperCase())}</text>
<text class="cote" x="${pad}" y="${pad + 48}" font-size="14">Plan issu de l'export bimshow-house du projet BVE (V47R) · ${k} px par mètre · mobilier : meublage houseg · flux : flux-rtaa (alizé ESE)</text>
<g transform="translate(${pad} ${titreH + pad})">${D.svg}</g>
<g transform="translate(${D.w + pad * 2} ${titreH + pad + 20})">${fiche.svg}</g>
</svg>`;
  return { svg, W, H, D, L };
}

// ───────────────────────── planche A3 « Logements types » (420 × 297 mm, unité = 0,1 mm, échelle 1/110) ─────────────────────────
const ECH = 125;
const UNITE_PAR_M = 10000 / ECH;                     // 90,9 unités (dixièmes de mm) par mètre à l'échelle 1/ECH
function legende(x, y, w) {
  const f = 21, row = 34; let yy = y, o = '';
  const T = (xx, yy_, str, cl = '') => `<text x="${F(xx)}" y="${F(yy_)}" font-size="${f}" class="${cl}">${esc(str)}</text>`;
  const sw = (cx, cy, inner) => `<g transform="translate(${F(cx)} ${F(cy)})">${inner}</g>`;
  o += `<text x="${x}" y="${yy}" font-size="26" class="titre">LÉGENDE</text>`; yy += row * 0.9;
  const items = [
    [`<rect x="0" y="-10" width="30" height="11" class="poche"/>`, 'Mur (poché) · garde-corps plus fin'],
    [`<rect x="0" y="-12" width="30" height="12" class="reserve"/><rect x="0" y="-12" width="30" height="12" fill="url(#hbaie)" stroke="var(--cBaie)" stroke-width="1"/>`, 'Baie hachurée · J jalousie, C coulissant, B battant (larg. × haut. en cm)'],
    [`<line x1="2" y1="0" x2="2" y2="-24" class="t-vantail"/><path d="M2 -24 A24 24 0 0 1 26 0" class="t-arc" fill="none"/>`, 'Porte et arc d\'ouverture (charnière par convention)'],
    [`<rect x="0" y="-12" width="30" height="12" fill="color-mix(in srgb,var(--tT2) 70%, var(--sCarre))"/><path d="M10 -12V0M20 -12V0M0 -6H30" class="t-hach"/>`, 'Pièce d\'eau (carrelage 30 × 30) · varangue (lames)'],
    [`<rect x="2" y="-14" width="26" height="14" class="meuble"/><path d="M5 -9h20" class="t-fin"/>`, 'Mobilier (meublage houseg) · appareils sanitaires de l\'export'],
    [`<circle cx="8" cy="-6" r="6" class="fx-ent"/><circle cx="26" cy="-6" r="6" class="fx-sor"/>`, 'Alizé : entrée (bleu) · sortie (orange)'],
    [`<path d="M0 -6 H12" class="fx fx-trav" stroke-width="6"/><path d="M16 -6 H30" class="fx fx-bal" stroke-width="6"/>`, 'Chemin d\'air traversant (vert) · balayage (violet)'],
    [`<circle cx="14" cy="-6" r="7" class="fx-extr" fill="none"/>`, 'Extraction (pièce avec WC, hors du flux)'],
  ];
  for (const [g, t] of items) { o += sw(x, yy, g) + T(x + 44, yy - 2, t, 'cote'); yy += row; }
  return { svg: o, h: yy - y };
}
function tableauShab(x, y, w) {
  const f = 21, row = 33; let yy = y, o = '';
  const T = (xx, yy_, str, cl = '', an = 'end') => `<text x="${F(xx)}" y="${F(yy_)}" font-size="${f}" class="${cl}" text-anchor="${an}">${esc(str)}</text>`;
  o += `<text x="${x}" y="${yy}" font-size="26" class="titre">SURFACES HABITABLES DU PROJET (m²)</text>`; yy += row * 1.1;
  const cols = [x, x + w * 0.4, x + w * 0.7, x + w * 1.0];
  ['type (n)', 'cible SIDR', 'SHAB moy.', 'écart'].forEach((h, i) => { o += T(cols[i], yy, h, 'nom', i === 0 ? 'start' : 'end'); });
  yy += 6; o += `<line x1="${x}" y1="${yy}" x2="${x + w}" y2="${yy}" stroke="var(--sInk)" stroke-width="1"/>`;
  const TY = RESULT.logements.types;
  for (const t of ['T1', 'T2', 'T3', 'T4']) {
    yy += row; const moy = TY[t].shabMoy, c = CIBLES_SIDR[t], n = TY[t].n, motor = TY[t].cible;
    o += T(cols[0], yy, `${t} (${n})`, '', 'start') + T(cols[1], yy, String(c)) + T(cols[2], yy, fr(moy, 1), 'nom') + T(cols[3], yy, (moy - c >= 0 ? '+' : '') + fr(moy - c, 1));
  }
  yy += row * 0.95; o += `<text x="${x}" y="${F(yy)}" font-size="18" class="cote">SHAB à l'axe des murs, varangue exclue (BVE.Logements, result.json).</text>`;
  return { svg: o, h: yy - y };
}
function notes(x, y) {
  const lignes = [
    'LIMITES DE CETTE PLANCHE (écarts au POC « création collectif »)',
    '• Mobilier = meublage houseg de l\'export (lits, armoires, séjour, cuisine séparée, sanitaires). Le POC dessine aussi le plan de travail de la cuisine ouverte : l\'export BVE ne le porte pas,',
    '   donc le séjour-cuisine des T1, T3 et T4 n\'a pas de cuisine dessinée et le T1 pas de lit. Rien n\'est inventé.',
    '• Chemins d’air bornés au gabarit du logement + 1,8 m (un pignon ouvert faisait sortir le chemin du plan). • Flux : chemins calculés par flux-rtaa.js de houseg sur les baies de l\'export, alizé ESE 110° ; porosité des baies forfaitaire (jalousie 0,65 · coulissant 0,5 · battant 0,9) ;',
    '   l\'état RTAA par pièce (Art. 9 et 10) n\'est PAS recalculé ici.  • Sens d\'ouverture des portes : non porté par l\'export, charnière placée par convention.',
    '• Surfaces des pièces à l\'axe des murs (comptées dans la SHAB du projet) ; dimensions affichées au nu intérieur (l\'export ne donne que le nu).',
  ];
  return { svg: lignes.map((l, i) => `<text x="${x}" y="${F(y + i * 27)}" font-size="${i === 0 ? 22 : 18}" class="${i === 0 ? 'titre' : 'cote'}">${esc(l)}</text>`).join(''), h: lignes.length * 27 };
}
function reperesNordVent(cx0, cy0, r0, L2) {
  let o = '';
  const a = -ORIENT_DEG * Math.PI / 180, nx = Math.sin(a), ny = -Math.cos(a), pn = [-ny, nx];
  o += `<circle class="t-cote" cx="${F(cx0)}" cy="${F(cy0)}" r="${r0}" fill="none"/><path class="nord" d="M${F(cx0 + nx * r0)} ${F(cy0 + ny * r0)}L${F(cx0 + pn[0] * r0 * 0.3)} ${F(cy0 + pn[1] * r0 * 0.3)}L${F(cx0 - pn[0] * r0 * 0.3)} ${F(cy0 - pn[1] * r0 * 0.3)}Z"/><text x="${F(cx0 + nx * (r0 + 22))}" y="${F(cy0 + ny * (r0 + 22) + 7)}" font-size="20" class="nom" text-anchor="middle">N</text>`;
  const brg = (VENT_DEG + 180) * Math.PI / 180, haut = (AZ_LAME - 90) * Math.PI / 180, rel = brg - haut, vx = Math.sin(rel), vy = -Math.cos(rel), wx = cx0 - 190, wy = cy0;
  o += `<path class="fx-vent" d="M${F(wx - vx * L2)} ${F(wy - vy * L2)}L${F(wx + vx * L2)} ${F(wy + vy * L2)}" fill="none" stroke-width="5"/><path class="fx-vent-p" d="M${F(wx + vx * (L2 + 12))} ${F(wy + vy * (L2 + 12))}L${F(wx + vx * (L2 - 14) - vy * 16)} ${F(wy + vy * (L2 - 14) + vx * 16)}L${F(wx + vx * (L2 - 14) + vy * 16)} ${F(wy + vy * (L2 - 14) - vx * 16)}Z"/><text x="${F(wx)}" y="${F(wy + 100)}" font-size="16" class="cote" text-anchor="middle">alizé ESE 110°</text>`;
  o += `<text x="${F(cx0)}" y="${F(cy0 + 100)}" font-size="16" class="cote" text-anchor="middle">haut du plan = côté coursive</text>`;
  return o;
}
export function planche(theme, ids = ['T1-ext', 'T2-cou', 'T3-cou', 'T4-cou'], ids2 = ['T2-ext', 'T3-ext']) {
  const W = 4200, H = 2970, M = 90, K = UNITE_PAR_M;
  const style = styleSvg(theme, K);
  let o = '';
  o += `<text class="titre" x="${M}" y="130" font-size="46">LOGEMENTS TYPES — OPÉRATION GRAND CANAL · SAINT-ANDRÉ</text>`;
  o += `<text class="cote" x="${M}" y="172" font-size="21">Étude de capacité SIDR · ${Object.values(RESULT.logements.types).reduce((a, t) => a + t.n, 0)} logements, style unique · plans issus des exports bimshow-house de BVE.Logements (Bât. B1, B2, B3) · échelle 1/${ECH} · tracé du POC « création collectif » houseg-speech</text>`;
  const place = (id, x0, y0) => {
    const L = LOGEMENTS.find(l => l.choix.id === id), D = dessinerLogement(L, K, { compact: true, fsMul: 1.75 });
    o += `<g transform="translate(${F(x0)} ${F(y0)})">${D.svg}</g>`;
    o += `<text class="titre" x="${F(x0 + 6)}" y="${F(y0 - 62)}" font-size="44">${esc(`${L.choix.type} — ${L.unit.code} · ${L.bloc} ${L.niveau}`)}</text>`;
    o += `<text class="cote" x="${F(x0 + 6)}" y="${F(y0 - 24)}" font-size="25">${esc(L.choix.role)} · SHAB ${fr(L.shabAxe, 2)} m² (cible ${CIBLES_SIDR[L.unit.typo]})</text>`;
    return D;
  };
  let x = M, y1 = 350, h1 = 0;
  for (const id of ids) { const D = place(id, x, y1); x += D.w + 50; h1 = Math.max(h1, D.h); }
  let x2 = M; const y2 = y1 + h1 + 130;
  for (const id of ids2) { const D = place(id, x2, y2); x2 += D.w + 50; }
  const colx = Math.max(x2 + 40, 2300), colw = W - M - colx;
  const lg = legende(colx, y2 + 20, colw), tb = tableauShab(colx, y2 + 20 + lg.h + 40, colw), nt = notes(M, H - 190);
  o += lg.svg + tb.svg + reperesNordVent(colx + colw - 150, y2 + 20 + lg.h + 40 + tb.h + 140, 55, 55) + nt.svg;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">${style}<rect width="100%" height="100%" fill="var(--sSheet)"/>${o}</svg>`;
}

// insertion pour la page A.11 du rapport : 2 × 2 plans (T1, T2, T3, T4) à l'échelle commune qui fait tenir la ligne la plus large dans wMm millimètres
export function insertA11(theme, wMm = 196, ids = ['T1-ext', 'T2-cou', 'T3-cou', 'T4-cou']) {
  const sets = ids.map(id => LOGEMENTS.find(l => l.choix.id === id));
  const wm = L => { const xs = L.walls.flatMap(w => [w.p1.x, w.p2.x]); return Math.max(...xs) - Math.min(...xs) + 0.4 + 2.0; };
  const gap = 0.5, Wm = Math.max(wm(sets[0]) + wm(sets[1]), wm(sets[2]) + wm(sets[3])) + gap;
  const U = 10, K2 = (wMm * U) / Wm, style = styleSvg(theme, K2);
  let o = '';
  const place = (L, x0, y0) => { const D = dessinerLogement(L, K2, { compact: true, fsMul: 1.55 }); o += `<g transform="translate(${F(x0)} ${F(y0 + 110)})">${D.svg}</g><text class="titre" x="${F(x0 + 6)}" y="${F(y0 + 44)}" font-size="42">${esc(L.choix.type + ' — ' + L.unit.code + ' · ' + L.bloc + ' ' + L.niveau)}</text><text class="cote" x="${F(x0 + 6)}" y="${F(y0 + 84)}" font-size="28">${esc(L.choix.role)} · SHAB ${fr(L.shabAxe, 2)} m² (cible ${CIBLES_SIDR[L.unit.typo]})</text>`; return D; };
  let y = 0, x = 0;
  const d0 = place(sets[0], x, y); x += d0.w + gap * K2; const d1 = place(sets[1], x, y); const xmax1 = x + d1.w;
  y += 110 + Math.max(d0.h, d1.h) + 10; x = 0;
  const d2 = place(sets[2], x, y); x += d2.w + gap * K2; const d3 = place(sets[3], x, y);
  const H = y + 110 + Math.max(d2.h, d3.h) + 4, W = Math.max(wMm * U, xmax1, x + d3.w);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${F(W)}" height="${F(H)}" viewBox="0 0 ${F(W)} ${F(H)}">${style}<rect width="100%" height="100%" fill="var(--sSheet)"/>${o}</svg>`;
}

const LOGEMENTS = CHOIX.map(logementDe);
export { LOGEMENTS, CHOIX, CIBLES_SIDR, AZ_LAME, VENT_DEG, RESULT };

if (import.meta.url === 'file:///' + process.argv[1].replace(/\\/g, '/')) {
  for (const theme of ['light', 'dark']) {
    const suf = theme === 'dark' ? '-dark' : '';
    for (const L of LOGEMENTS) {
      const f = feuilleLogement(L, 100, theme);
      fs.writeFileSync(`${OUT}/plan-${L.choix.id}${suf}.svg`, f.svg, 'utf8');
      const fx = f.D.fluxInfo;
      if (theme === 'light') console.log(L.choix.id, L.unit.code, 'SHAB axe', L.shabAxe, 'net', L.shabNet, 'meubles', L.meubles.length, 'flux:', fx && (fx.erreur ? 'ERREUR ' + fx.erreur : (fx.f.chemins || []).length + ' chemins, ' + (fx.f.extractions || []).length + ' extractions'));
    }
    fs.writeFileSync(`${OUT}/planche-logements-types-A3${suf}.svg`, planche(theme), 'utf8');
    fs.writeFileSync(`${OUT}/types-a11${suf}.svg`, insertA11(theme), 'utf8');
  }
}
