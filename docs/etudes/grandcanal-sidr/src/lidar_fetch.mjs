// Lit le LiDAR HD IGN (COPC) autour du lot Grand Canal AX 255-256, TOUTES classes → src/_cache/lidar_pts.bin (+ .json)
//   node src/lidar_fetch.mjs        (réseau : plages d'octets, cache disque partagé avec code-runner)
// Binaire : Float32 x[n] (E − E0), y[n] (N − N0), z[n] (m NGR), puis Uint8 classe[n]. Repère maquette : x = E − E0, z_maq = −(N − N0).
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url';
const CR = 'C:/GITHUB/code-runner';
const { Copc } = await import(pathToFileURL(CR + '/node_modules/copc/lib/index.js').href);
const { cachedGetter } = await import(pathToFileURL(CR + '/tools/city/copc-cache.mjs').href);
const here = path.dirname(fileURLToPath(import.meta.url));
const pj = JSON.parse(fs.readFileSync(path.join(here, '_cache', 'origin.json'), 'utf8'));
const E0 = pj.E0, N0 = pj.N0, M = 70;
const lot = JSON.parse(fs.readFileSync(path.join(here, '_cache', 'parcel_local.json'), 'utf8'));
const xs = lot.map(p => p[0]), zs = lot.map(p => p[1]);
const q = [E0 + Math.min(...xs) - M, N0 - Math.max(...zs) - M, E0 + Math.max(...xs) + M, N0 - Math.min(...zs) + M];
const BASE = 'https://data.geopf.fr/telechargement/download/LiDARHD-NUALID/NUALHD_1-0__LAZ_RGR92UTM40S_REU_2025-06-18';
const tileUrl = (x, y) => `${BASE}/LHD_REU_${String(x).padStart(4, '0')}_${String(y).padStart(4, '0')}_PTS_RGR92UTM40S_REUN89.copc.laz`;
const nodeBox = (k, c) => { const [d, x, y] = k.split('-').map(Number), s = (c[3] - c[0]) / 2 ** d; return [c[0] + x * s, c[1] + y * s, c[0] + (x + 1) * s, c[1] + (y + 1) * s]; };
const hit = (b, q) => b[2] >= q[0] && b[0] <= q[2] && b[3] >= q[1] && b[1] <= q[3];
const X = [], Y = [], Z = [], C = [];
const tiles = [];
for (let x = Math.floor(q[0] / 1000); x <= Math.floor(q[2] / 1000); x++) for (let y = Math.ceil(q[1] / 1000); y <= Math.ceil(q[3] / 1000); y++) tiles.push([x, y]);
console.log('bbox', q, 'tuiles', tiles);
for (const t of tiles) {
  const g = cachedGetter(tileUrl(...t), { timeoutMs: 40000, retries: 6 });
  let copc; try { copc = await Copc.create(g); } catch (e) { console.log('tuile absente', t, e.message); continue; }
  const nodes = [], pages = [['0-0-0-0', copc.info.rootHierarchyPage]];
  while (pages.length) { const [, pg] = pages.pop(); const h = await Copc.loadHierarchyPage(g, pg);
    for (const [k, e] of Object.entries(h.nodes)) if (e && e.pointCount > 0 && hit(nodeBox(k, copc.info.cube), q)) nodes.push(e);
    for (const [k, e] of Object.entries(h.pages || {})) if (e && hit(nodeBox(k, copc.info.cube), q)) pages.push([k, e]); }
  console.log(' tuile', t.join('_'), nodes.length, 'nœuds');
  for (const e of nodes) {
    const v = await Copc.loadPointDataView(g, copc, e); const gx = v.getter('X'), gy = v.getter('Y'), gz = v.getter('Z'), gc = v.getter('Classification');
    for (let i = 0; i < v.pointCount; i++) { const x = gx(i), y = gy(i); if (x < q[0] || x > q[2] || y < q[1] || y > q[3]) continue; X.push(x - E0); Y.push(y - N0); Z.push(gz(i)); C.push(gc(i)); }
  }
}
const n = X.length; console.log('points', n);
const hist = {}; for (const c of C) hist[c] = (hist[c] || 0) + 1; console.log('classes', hist);
const buf = Buffer.concat([Float32Array.from(X), Float32Array.from(Y), Float32Array.from(Z)].map(a => Buffer.from(a.buffer)).concat([Buffer.from(Uint8Array.from(C))]));
fs.mkdirSync(path.join(here, '_cache'), { recursive: true });
fs.writeFileSync(path.join(here, '_cache', 'lidar_pts.bin'), buf); fs.writeFileSync(path.join(here, '_cache', 'lidar_pts.json'), JSON.stringify({ n, E0, N0, q, hist }));
