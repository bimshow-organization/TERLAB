// FJT Mille Roches — indice V2 : recoupement des surfaces par plusieurs méthodes (règle de Mathias du 30/11/2026)
// Usage (depuis C:\GITHUB\code-runner) : node --no-warnings <ici>/recoupement.mjs <out.json>
import fs from 'node:fs';
import { CELLULES, PROG_V2, MURS, nette, largeurPour } from './cellules.mjs';
const ROOT = 'C:/GITHUB/code-runner', ICI = 'C:/GITHUB/TERLAB/docs/etudes/fjt-bh513/ind-v2';
const r1 = v => Math.round(v * 10) / 10, r2 = v => Math.round(v * 100) / 100;
const lire = f => JSON.parse(fs.readFileSync(f, 'utf8'));
const dess = lire(ICI + '/out/cellules/cellules-dessinees.json');

function geometrie(id) {   // projet BVE : cellules aux axes, terrasses, coursives, emprise par niveau
  const p = lire(ROOT + '/data/projets/' + id + '.json'), blocs = p.delta.scenarios.v1.ops.filter(o => o.type === 'build').map(o => o.block);
  const g = { logements: 0, parType: {}, axes: 0, sdpLogements: 0, terrasses: 0, coursives: 0, emprise: 0, longueur: 0, blocs: [] };
  for (const b of blocs) {
    if (!b.composition) { g.emprise += b.len * b.depth; g.longueur += b.len; g.blocs.push({ nom: b.name, len: b.len, depth: b.depth, nlev: b.nlev, logements: null, sansComposition: true }); continue; }
    const lg = b.composition.levels.flatMap(l => l.plan.rooms.filter(r => r.logt)), te = b.composition.levels.flatMap(l => l.plan.rooms.filter(r => r.type === 'varangue'));
    const co = b.composition.levels.flatMap(l => l.plan.circs.filter(c => /coursive/i.test(c.id || c.label || '')));
    g.logements += lg.length; lg.forEach(r => { g.parType[r.typo] = (g.parType[r.typo] || 0) + 1; g.axes += r.w * r.d; g.sdpLogements += r.w * (r.d - MURS.facades); });
    g.terrasses += te.reduce((s, r) => s + r.w * r.d, 0); g.coursives += co.reduce((s, c) => s + c.w * c.d, 0);
    g.emprise += b.len * b.depth; g.longueur += b.len; g.blocs.push({ nom: b.name, len: b.len, depth: b.depth, nlev: b.nlev, logements: lg.length });
  }
  for (const k of ['axes', 'sdpLogements', 'terrasses', 'coursives', 'emprise', 'longueur']) g[k] = r1(g[k]);
  return g;
}
const prog = Object.values(PROG_V2).reduce((s, p) => s + p.n * p.shab, 0);
const res = { date: new Date().toISOString().slice(0, 10), programme: { shab: prog, communsSF: 123, annexesHorsSF: 79, terrasses: 60 * 4 }, cellules: {}, methodes: [], sdp: [] };
for (const [k, cel] of Object.entries(CELLULES)) {
  const calc = Object.entries(PROG_V2).reduce((s, [t, p]) => s + p.n * nette(cel, largeurPour(cel, p.shab, t), t), 0);
  const des = Object.entries(PROG_V2).reduce((s, [t, p]) => s + p.n * dess[k + '/' + t].shab, 0);
  res.cellules[k] = { titre: cel.titre, calculee: r1(calc), dessinee: r1(des), geo: geometrie('p_fjtbh513v2' + k[0]),
    types: Object.fromEntries(Object.entries(PROG_V2).map(([t, p]) => [t, { libelle: p.libelle, largeurAxes: largeurPour(cel, p.shab, t), nette: nette(cel, largeurPour(cel, p.shab, t), t), dessinee: dess[k + '/' + t].shab, piece: dess[k + '/' + t].piece, terrasse: dess[k + '/' + t].terrasse }])) };
}
res.ind1 = geometrie('p_fjtbh513final');
// moteur houseg (planche v2e) : SHAB par cellule composée, et SDP par le ratio BVE
const R = lire(ROOT + '/docs/bve-pro/planches/standre-bh513-fjt-v2e/sonde/result.json');
const T = R.logements.types, shabMoteur = Object.values(T).reduce((s, t) => s + t.shab, 0), okMoteur = Object.values(T).reduce((s, t) => s + t.ok, 0);
const body = fs.readFileSync(ROOT + '/docs/bve-pro/planches/standre-bh513-fjt-v2e/body.html', 'utf8').replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ');
const mT = body.match(/TOTAL (\d+) logements \d+ \d+ \d+ ([\d.]+) ([\d.]+) ([\d.]+)/);
const E = res.cellules.etroite;
res.methodes = [
  { id: 'programme', titre: 'Programme v2 SEMAC (somme des surfaces cibles)', shab: prog, fiable: 'référence' },
  { id: 'calculee', titre: 'Cellule type calculée (largeur aux axes − séparatif 0,18 ; profondeur − façades 0,20 ; − cloisons et gaine)', shab: E.calculee, fiable: 'oui, sous réserve des épaisseurs de murs' },
  { id: 'dessinee', titre: 'Cellule type dessinée, pièces mesurées (salle d’eau + pièce à vivre − gaine)', shab: E.dessinee, fiable: 'oui' },
  { id: 'axes', titre: 'Géométrie du projet BVE aux axes (largeur × profondeur des travées)', shab: E.geo.axes, fiable: 'non : murs comptés' },
  { id: 'moteur', titre: 'Moteur de cellules houseg (planche)', shab: r1(shabMoteur), fiable: okMoteur + ' cellules composées sur 60 : les studios < 20 m² ne sont pas dans ses recettes (repli « séjour unique »)' },
  { id: 'note1611', titre: 'Note du 16/11, scénario 3 (largeurs 2,70 aux axes)', shab: 1049, fiable: 'non : 50 cellules sur 57 non composées, B’ non rétréci, surfaces aux axes' },
];
const annexesSU = mT ? +mT[3] : 237.5;
res.sdp = [
  { id: 'ratio', titre: 'Ratio BVE : (SHAB moteur + SU annexes) / 0,82', sdp: mT ? +mT[4] : null },
  { id: 'nus', titre: 'Logements au nu intérieur des façades (largeur aux axes × (profondeur − 0,20)) + annexes × 1,10 (murs)', sdp: r1(E.geo.sdpLogements + annexesSU * 1.10) },
  { id: 'nette', titre: 'SHAB dessinée × 1,08 (cloisons, gaines, séparatifs) + annexes × 1,10', sdp: r1(E.dessinee * 1.08 + annexesSU * 1.10) },
];
res.annexesSU = annexesSU;
// détail par bâtiment et par niveau (cellule étroite, projet p_fjtbh513v2e) : typologies, SHAB nette dessinée, SDP au nu des façades
{ const p = lire(ROOT + '/data/projets/p_fjtbh513v2e.json'); res.niveaux = [];
  for (const b of p.delta.scenarios.v1.ops.filter(o => o.type === 'build').map(o => o.block)) for (const l of b.composition.levels) {
    const lg = l.plan.rooms.filter(r => r.logt), c = { bloc: b.name, level: l.level, T1s: 0, T1: 0, T1bis: 0, shabNette: 0, sdpLogements: 0, terrasses: 0 };
    lg.forEach(r => { c[r.typo] = (c[r.typo] || 0) + 1; c.shabNette += dess['etroite/' + r.typo].shab; c.sdpLogements += r.w * (r.d - MURS.facades); });
    c.terrasses = l.plan.rooms.filter(r => r.type === 'varangue').reduce((s, r) => s + r.w * r.d, 0);
    for (const k of ['shabNette', 'sdpLogements', 'terrasses']) c[k] = r1(c[k]);
    res.niveaux.push(c); } }
fs.writeFileSync(process.argv[2] || ICI + '/out/recoupement.json', JSON.stringify(res, null, 1));
console.log('SHAB — programme', prog);
for (const m of res.methodes) console.log('  ', String(m.shab).padStart(7), m.titre, '|', m.fiable);
console.log('SDP'); for (const s of res.sdp) console.log('  ', String(s.sdp).padStart(7), s.titre);
for (const [k, c] of Object.entries(res.cellules)) console.log('cellule', k, '| longueur cumulée des lames', c.geo.longueur, 'm | emprise', c.geo.emprise, 'm² | terrasses', c.geo.terrasses, 'm² | coursives', c.geo.coursives, 'm² |', JSON.stringify(c.geo.parType), '| SHAB calc', c.calculee, 'dess', c.dessinee);
console.log('ind 1 | longueur', res.ind1.longueur, '| emprise', res.ind1.emprise, '| terrasses/varangues', res.ind1.terrasses, '| axes', res.ind1.axes);
