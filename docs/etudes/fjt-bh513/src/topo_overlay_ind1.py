# Topographie de l'assiette FJT en surimpression sur l'orthophoto (A.2) : courbes de niveau 1 m du MNT SOL (IGN RGE ALTI 1 m, WMS-R Géoplateforme — pas le sursol ; le sol LiDAR classe 2 est faussé sous la friche dense),
# maîtresses tous les 5 m (cotées en m NGR), points cotés aux sommets de l'assiette et aux accès, flèche de pente dominante, Δ total sur l'assiette.
# Calage : identique à plan_couleur_ind1.py (plan_ortho.jpg + .json : cx, cz, mpp ; repère maquette x = E − E0, z = −(N − N0), RGR92 UTM 40S). MNT : src/_cache/mnt_lidarmnt.npy (mnt_fetch.py), grille 1 m.
import os, sys, json, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ind1_data as D, lidar_ground as LG
from shapely.geometry import Polygon, LineString, Point, box
from scipy.ndimage import gaussian_filter
import contourpy

f1 = lambda x: ('%.1f' % x).replace('.', ','); f2 = lambda x: ('%.2f' % x).replace('.', ',')
HALO = 'paint-order:stroke;stroke:#000;stroke-opacity:.8;stroke-linejoin:round'

def grid(name='rgealti'):
    a = np.load(os.path.join(LG.CACHE, 'mnt_%s.npy' % name)); m = json.load(open(os.path.join(LG.CACHE, 'mnt_%s.json' % name)))
    return a, np.arange(m['X0'], m['X1']) + 0.5, np.arange(m['Z0'], m['Z1']) + 0.5

def sample(a, gx, gz, x, z):
    c = np.clip(x - gx[0], 0, len(gx) - 1.001); r = np.clip(z - gz[0], 0, len(gz) - 1.001); i, j = int(r), int(c); ti, tj = r - i, c - j
    return float(a[i, j] * (1 - ti) * (1 - tj) + a[i + 1, j] * ti * (1 - tj) + a[i, j + 1] * (1 - ti) * tj + a[i + 1, j + 1] * ti * tj)

def corners(ring, ang=28):
    out = []; n = len(ring)
    for i in range(n):
        a, b, c = np.array(ring[i - 1]), np.array(ring[i]), np.array(ring[(i + 1) % n]); u, v = b - a, c - b
        if np.linalg.norm(u) < 1e-6 or np.linalg.norm(v) < 1e-6: continue
        t = abs(math.degrees(math.atan2(u[0] * v[1] - u[1] * v[0], u @ v)))
        if t > ang: out.append(tuple(ring[i]))
    return out

def build(out_svg, W=150.0, H=118.0):
    a, gx, gz = grid(); lot = Polygon(D.LOT); b = lot.bounds
    parcel_b = Polygon(D.LOT).union(Polygon(D.R['division']['parts'][1]['ring'])).bounds
    cx, cz = (parcel_b[0] + parcel_b[2]) / 2 - 6, (parcel_b[1] + parcel_b[3]) / 2 + 4; xv, zv = cx - W / 2, cz - H / 2; view = box(xv, zv, xv + W, zv + H)
    meta = json.load(open(os.path.join(D.OUT, 'plan_ortho.jpg.json'))); Wm, Hm = meta['W'] * meta['mpp'], meta['H'] * meta['mpp']; X0, Z0 = meta['cx'] - Wm / 2, meta['cz'] - Hm / 2
    S = gaussian_filter(a, 1.2, mode='nearest')
    E = ['<image href="plan_ortho.jpg" x="%.2f" y="%.2f" width="%.2f" height="%.2f" preserveAspectRatio="none"/>' % (X0, Z0, Wm, Hm)]
    cg = contourpy.contour_generator(gx, gz, S); lo, hi = math.floor(np.nanmin(S)), math.ceil(np.nanmax(S)); labels = []
    for lv in range(lo, hi + 1):
        major = lv % 5 == 0; segs = [np.asarray(s) for s in cg.lines(lv)]
        d = ''
        for s in segs:
            if len(s) < 3 or not LineString(s).intersects(view): continue
            d += 'M' + ' L'.join('%.2f,%.2f' % (p[0], p[1]) for p in s) + ' '
        if not d: continue
        if major: E.append('<path d="%s" fill="none" stroke="#000" stroke-opacity=".55" stroke-width="1.15" stroke-linejoin="round"/><path d="%s" fill="none" stroke="#fff" stroke-width="0.55" stroke-linejoin="round"/>' % (d, d))
        else: E.append('<path d="%s" fill="none" stroke="#000" stroke-opacity=".35" stroke-width="0.6" stroke-linejoin="round"/><path d="%s" fill="none" stroke="#ffe27a" stroke-width="0.24" stroke-linejoin="round"/>' % (d, d))
        if major:
            best = None
            for s in segs:
                if len(s) < 8: continue
                ls = LineString(s); g = ls.intersection(view.buffer(-8))
                for part in (g.geoms if hasattr(g, 'geoms') else [g]):
                    if part.geom_type == 'LineString' and (best is None or part.length > best.length): best = part
            if best is not None and best.length > 10:
                p = best.interpolate(0.5, normalized=True); q1, q2 = best.interpolate(max(0, best.length / 2 - 3)), best.interpolate(min(best.length, best.length / 2 + 3))
                ang = math.degrees(math.atan2(q2.y - q1.y, q2.x - q1.x)); ang = ang + 180 if ang > 90 else ang - 180 if ang < -90 else ang
                labels.append((p.x, p.y, ang, lv))
    LAB = []
    for x, z, ang, lv in labels: LAB.append('<text x="%.2f" y="%.2f" font-size="2.7" font-weight="700" fill="#fff" text-anchor="middle" dominant-baseline="central" transform="rotate(%.1f %.2f %.2f)" style="%s;stroke-width:0.8px">%d m NGR</text>' % (x, z, ang, x, z, HALO, lv))
    # assiette, lames
    E.append('<polygon points="%s" fill="none" stroke="#000" stroke-opacity=".6" stroke-width="1.5"/><polygon points="%s" fill="none" stroke="#ff8a1f" stroke-width="0.8"/>' % (' '.join('%.2f,%.2f' % tuple(p) for p in D.LOT), ' '.join('%.2f,%.2f' % tuple(p) for p in D.LOT)))
    for bl in D.BLOCKS: E.append('<polygon points="%s" fill="#fff" fill-opacity="0.18" stroke="#fff" stroke-width="0.3"/>' % ' '.join('%.2f,%.2f' % tuple(p) for p in bl['fp']))
    E += LAB
    # points cotés : sommets de l'assiette + accès
    pts = [('s', p) for p in corners(D.LOT)] + [('a', tuple(x['p'])) for x in D.Q.get('acc', [])]
    placed = []
    for kind, (x, z) in pts:
        if not view.buffer(-2).contains(Point(x, z)) or any(math.hypot(x - u, z - v) < 5 for u, v in placed): continue
        placed.append((x, z)); h = sample(a, gx, gz, x, z); c = '#ff8a1f' if kind == 's' else '#4de3ff'
        ox = 1.6 if x > lot.centroid.x else -1.6; oz = -1.4 if z < lot.centroid.y else 3.4
        if xv + 3 - 1 <= x + ox <= xv + 3 + 66 + 8 and zv + 3 - 2 <= z + oz <= zv + 3 + 31 + 3: ox = 1.6; oz = 3.4
        E.append('<circle cx="%.2f" cy="%.2f" r="0.9" fill="%s" stroke="#000" stroke-width="0.3"/><text x="%.2f" y="%.2f" font-size="2.7" font-weight="700" fill="#fff" text-anchor="%s" style="%s;stroke-width:0.8px">%s</text>' % (x, z, c, x + ox, z + oz, 'start' if ox > 0 else 'end', HALO, f2(h)))
    # pente dominante (plan ajusté par moindres carrés sur le MNT dans l'assiette) et Δ
    xx, zz = np.meshgrid(gx, gz); from shapely import contains_xy
    m = contains_xy(lot, xx, zz); A = np.c_[xx[m] - lot.centroid.x, zz[m] - lot.centroid.y, np.ones(m.sum())]; cf, *_ = np.linalg.lstsq(A, a[m], rcond=None)
    gxs, gzs = cf[0], cf[1]; slope = math.hypot(gxs, gzs) * 100; dx, dz = -gxs, -gzs; n = math.hypot(dx, dz); dx, dz = dx / n, dz / n    # vers l'aval
    brg = (math.degrees(math.atan2(dx, -dz))) % 360; pts8 = ['N', 'NE', 'E', 'SE', 'S', 'SO', 'O', 'NO']; card = pts8[int(((brg + 22.5) % 360) // 45)]
    hmin, hmax = float(a[m].min()), float(a[m].max()); hmean = float(a[m].mean())
    ax0, az0 = lot.centroid.x - dx * 8, lot.centroid.y - dz * 8 - 6; ax1, az1 = ax0 + dx * 16, az0 + dz * 16
    E.append('<g><line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#000" stroke-opacity=".7" stroke-width="2.4" stroke-linecap="round"/><line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#4de3ff" stroke-width="1.2" stroke-linecap="round"/>' % (ax0, az0, ax1, az1, ax0, az0, ax1, az1))
    px, pz = -dz, dx; hx, hz = ax1 + dx * 2.2, az1 + dz * 2.2
    E.append('<polygon points="%.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="#4de3ff" stroke="#000" stroke-opacity=".7" stroke-width="0.4"/></g>' % (hx, hz, ax1 - px * 1.8, az1 - pz * 1.8, ax1 + px * 1.8, az1 + pz * 1.8))
    E.append('<text x="%.2f" y="%.2f" font-size="2.8" font-weight="700" fill="#4de3ff" text-anchor="middle" style="%s;stroke-width:0.8px">pente %s %% vers %s</text>' % ((ax0 + ax1) / 2 + 0 * px, (az0 + az1) / 2 - 3.8, HALO, f1(slope), card))
    # encart d'information + légende
    lx, ly = xv + 3, zv + 3; bw, bh = 66, 31
    E.append('<rect x="%.1f" y="%.1f" width="%d" height="%d" fill="#fff" fill-opacity="0.93" stroke="#999" stroke-width="0.2"/>' % (lx, ly, bw, bh))
    E.append('<text x="%.1f" y="%.1f" font-size="2.9" font-weight="700" fill="#222">Topographie de l\'assiette — m NGR</text>' % (lx + 2, ly + 4.2))
    E.append('<text x="%.1f" y="%.1f" font-size="2.5" fill="#222">Sol de %s à %s m NGR · Δ %s m sur l\'assiette</text>' % (lx + 2, ly + 8.2, f1(hmin), f1(hmax), f1(hmax - hmin)))
    E.append('<text x="%.1f" y="%.1f" font-size="2.5" fill="#222">Pente moyenne (plan ajusté) %s %% vers %s</text>' % (lx + 2, ly + 11.8, f1(slope), card))
    E.append('<line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="#444" stroke-width="0.7"/><line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="#ffe27a" stroke-width="0.5"/><text x="%.1f" y="%.1f" font-size="2.4" fill="#222">courbe 1 m</text>' % (lx + 2, lx + 9, ly + 16.5, ly + 16.5, lx + 2, lx + 9, ly + 16.5, ly + 16.5, lx + 11, ly + 17.3))
    E.append('<line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="#000" stroke-opacity=".6" stroke-width="1.15"/><line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="#fff" stroke-width="0.55"/><text x="%.1f" y="%.1f" font-size="2.4" fill="#222">maîtresse 5 m</text>' % (lx + 31, lx + 38, ly + 16.5, ly + 16.5, lx + 31, lx + 38, ly + 16.5, ly + 16.5, lx + 40, ly + 17.3))
    E.append('<circle cx="%.1f" cy="%.1f" r="0.9" fill="#ff8a1f" stroke="#000" stroke-width="0.3"/><text x="%.1f" y="%.1f" font-size="2.4" fill="#222">sommet de l\'assiette</text><circle cx="%.1f" cy="%.1f" r="0.9" fill="#4de3ff" stroke="#000" stroke-width="0.3"/><text x="%.1f" y="%.1f" font-size="2.4" fill="#222">accès</text>' % (lx + 3, ly + 21.2, lx + 6, ly + 22, lx + 34, ly + 21.2, lx + 37, ly + 22))
    E.append('<text x="%.1f" y="%.1f" font-size="2.1" fill="#555">Source : IGN RGE ALTI 1 m (sol), lissé 1,2 m</text>' % (lx + 2, ly + 27))
    E.append('<text x="%.1f" y="%.1f" font-size="2.1" fill="#555">Orthophoto IGN · repère RGR92 UTM 40S · altitudes NGR</text>' % (lx + 2, ly + 29.8))
    E.append('<g transform="translate(%.1f,%.1f)"><path d="M0,-6 L2.2,3 L0,1.2 L-2.2,3 Z" fill="#fff" stroke="#000" stroke-width="0.3"/><text y="8" font-size="3.2" fill="#fff" text-anchor="middle" style="%s;stroke-width:0.8px">N</text></g>' % (xv + W - 7, zv + 9, HALO))
    sx, sy = xv + W - 28, zv + H - 4
    E.append('<rect x="%.1f" y="%.1f" width="20" height="1.1" fill="#fff" stroke="#000" stroke-width="0.2"/><rect x="%.1f" y="%.1f" width="10" height="1.1" fill="#000"/><text x="%.1f" y="%.1f" font-size="2.6" fill="#fff" style="%s;stroke-width:0.8px">0</text><text x="%.1f" y="%.1f" font-size="2.6" fill="#fff" text-anchor="end" style="%s;stroke-width:0.8px">20 m</text>' % (sx, sy, sx, sy, sx, sy - 1, HALO, sx + 20, sy - 1, HALO))
    svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="%.2f %.2f %.2f %.2f" font-family="Helvetica, Arial, sans-serif"><clipPath id="cvt"><rect x="%.2f" y="%.2f" width="%.2f" height="%.2f"/></clipPath><g clip-path="url(#cvt)">%s</g></svg>' % (xv, zv, W, H, xv, zv, W, H, ''.join(E))
    open(out_svg, 'w', encoding='utf-8').write(svg)
    r_, _, _ = grid('lidarmnt'); dd = (a - r_)[m]; bl_ = np.zeros(a.shape, bool)
    from shapely.ops import unary_union as _uu
    bu = _uu([Polygon(b_['fp']) for b_ in D.BLOCKS]); mb = contains_xy(bu, xx, zz); db = (a - r_)[mb]
    return dict(diff_lot_mean=float(dd.mean()), diff_lot_max=float(dd.max()), diff_lames_mean=float(db.mean()), diff_lames_max=float(db.max()), hl_lames_min=float(a[mb].min()), hl_lames_max=float(a[mb].max()), hmin=hmin, hmax=hmax, dz=hmax - hmin, hmean=hmean, slope=slope, dir=card, brg=brg, ar=W / H, w_rge=None)

if __name__ == '__main__':
    print(json.dumps(build(os.path.join(D.OUT, 'topo_overlay_ind1.svg')), indent=1, default=float))
