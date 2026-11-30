// Chiffres de la note « simulation des surfaces » : lus dans les projets (compositions) et dans les planches régénérées (SHAB mesurées)
import fs from 'node:fs'; import { pathToFileURL } from 'node:url';
globalThis.window = globalThis; const C = await import(pathToFileURL('C:/GITHUB/code-runner/src/bve/bve-collectif.mjs').href).then(m => m.default || m);
const ROOT = 'C:/GITHUB/code-runner', out = process.argv[2];
const CAS = [
  { k: 'ref', dossier: 'standre-bh513-fjt-surf-ref', titre: 'Ind 1 (dessin actuel)' },
  { k: 'p0', dossier: 'standre-bh513-fjt-surf-prog', titre: 'Retour au programme' },
  { k: 's1', dossier: 'standre-bh513-fjt-surf-s1', titre: 'Scénario 1 Konseyali' },
  { k: 's2', dossier: 'standre-bh513-fjt-surf-s2', titre: 'Scénario 2 Konseyali' },
  { k: 's3', dossier: 'standre-bh513-fjt-surf-s3', titre: 'Scénario 3 Konseyali' },
];
const aire = pts => { let s = 0; for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; s += a.x * b.y - b.x * a.y; } return Math.abs(s) / 2; };
const r1 = v => Math.round(v * 10) / 10;
const res = [];
for (const c of CAS) {
  const P = JSON.parse(fs.readFileSync(`${ROOT}/data/projets/p_fjtbh513surf${c.k}.json`, 'utf8'));
  const R = JSON.parse(fs.readFileSync(`${ROOT}/docs/bve-pro/planches/${c.dossier}/sonde/result.json`, 'utf8'));
  const blocs = [];
  let construite = 0, varangues = 0, longueur = 0, emprise = 0;
  for (const o of P.delta.scenarios.v1.ops.filter(o => o.type === 'build')) {
    const b = o.block; let comp = b.composition; if (!comp) { const fb = C.forBlock(Object.assign({}, b), { typo: b.typo || 'lame', mix: b.mix || 'foyer', varangue: true, largeurs: b.largeurs }); comp = { levels: fb.levels.map(l => ({ level: l.level, plan: l.plan })) }; }
    longueur += b.len; emprise += b.len * b.depth;
    const niveaux = [];
    if (comp) for (const l of comp.levels) {
      const a = aire(l.plan.contour); construite += a;
      const v = l.plan.rooms.filter(r => r.type === 'varangue').reduce((s, r) => s + r.w * r.d, 0); varangues += v;
      niveaux.push({ level: l.level, contour: l.plan.contour, rooms: l.plan.rooms.map(r => ({ x: r.x, y: r.y, w: r.w, d: r.d, type: r.type, typo: r.typo, logt: !!r.logt })), circs: l.plan.circs.map(q => ({ x: q.x, y: q.y, w: q.w, d: q.d, type: q.type, id: q.id })) });
    }
    blocs.push({ nom: b.name, at: o.at, az: b.az, len: b.len, depth: b.depth, nlev: b.nlev, niveaux });
  }
  const parType = {}; let shab = 0, ok = 0, n = 0;
  for (const b of R.logements.blocs) { shab += b.resume.shabTotal; ok += b.resume.nOk; n += b.resume.nCellules;
    for (const [t, p] of Object.entries(b.resume.parType)) { const e = parType[t] = parType[t] || { n: 0, s: 0, ok: 0 }; e.n += p.n; e.s += p.n * p.shabMoy; e.ok += p.ok; } }
  for (const e of Object.values(parType)) e.moy = r1(e.s / e.n);
  const v = (R.variants || []).find(x => x.sid === 'v1') || (R.variants || [])[0] || {};
  res.push({ ...c, logements: n, conformes: ok, shab: r1(shab), parType, construite: r1(construite), varangues: r1(varangues), longueur: r1(longueur), emprise: r1(emprise), places: v.parkTotal, besoin: v.need && v.need.total, blocs });
}
const lot = (() => { const P = JSON.parse(fs.readFileSync(`${ROOT}/data/projets/p_fjtbh513surfref.json`, 'utf8')); return P.lots; })();
fs.writeFileSync(out, JSON.stringify({ cas: res, lots: lot }, null, 1));
for (const c of res) console.log(c.k.padEnd(4), c.titre.padEnd(26), 'lgts', c.logements, 'ok', c.conformes, 'SHAB', c.shab, 'construite', c.construite, 'varangues', c.varangues, 'lames', c.longueur, 'm, emprise', c.emprise, 'places', c.places, '/', c.besoin, JSON.stringify(Object.fromEntries(Object.entries(c.parType).map(([t, e]) => [t, [e.n, e.moy, e.ok]]))));
console.log('lots', JSON.stringify(lot).slice(0, 400));
