# Profils A (longitudinal) et B (transversal) en COUCHES SÉPARÉES : sol (LiDAR HD classe 2), végétation (classes 3-5), bâti (classe 6), projet (lames, RDC / égout / faîtage).
# Sources : src/_cache/lidar_pts.bin (lidar_fetch.mjs, LiDAR HD IGN COPC, toutes classes) ; src/_cache/mnt_rgealti.npy (RGE ALTI 1 m, tracé en pointillé pour comparaison).
# Axes : A = axe long des lames (azimut 20°), B = perpendiculaire, passant par le centre des lames du projet (pcmi.json). Repère maquette x = E − E0, z = −(N − N0). Altitudes en m NGR.
import os, sys, math, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ind1_data as D, lidar_ground as LG
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union
from scipy.ndimage import maximum_filter1d, gaussian_filter1d

f1 = lambda x: ('%.1f' % x).replace('.', ','); f2 = lambda x: ('%.2f' % x).replace('.', ',')
GREEN, GREEN_S, GREY, GREY_S, BRIQUE = '#4f9a4a', '#2f6f2f', '#a7a7ad', '#6b6b73', '#c8643c'

def rgealti():
    a = np.load(os.path.join(LG.CACHE, 'mnt_rgealti.npy'))
    def g(x, z):
        c = np.clip(np.asarray(x) + 125, 0, a.shape[1] - 1.001); r = np.clip(np.asarray(z) + 110, 0, a.shape[0] - 1.001); i, j = r.astype(int), c.astype(int); ti, tj = r - i, c - j
        return a[i, j] * (1 - ti) * (1 - tj) + a[i + 1, j] * ti * (1 - tj) + a[i, j + 1] * (1 - ti) * tj + a[i + 1, j + 1] * ti * tj
    return g

def axes():
    c = unary_union([Polygon(b['fp']) for b in D.BLOCKS]).centroid; ca = Polygon(D.BLOCKS[0]['fp']).centroid; az = math.radians(D.BLOCKS[0]['az'])
    return (c.x, c.y), (ca.x, ca.y), (math.sin(az), -math.cos(az)), (math.cos(az), math.sin(az))

def profile(c, u, s0, s1, ds=0.5, hw=2.5):
    P = LG.points(); f, _ = LG.dtm(); rge = rgealti()
    s = np.arange(s0, s1 + 1e-9, ds); x = c[0] + u[0] * s; z = c[1] + u[1] * s
    glid = gaussian_filter1d(f(x, z).ravel(), 1.0 / ds, mode='nearest'); gnd = gaussian_filter1d(rge(x, z), 1.0 / ds, mode='nearest'); rg = glid   # sol de référence = RGE ALTI ; sol LiDAR classe 2 = pointillé (faux sol sous la friche dense)
    rx, rz = P['x'] - c[0], P['z'] - c[1]; along = rx * u[0] + rz * u[1]; across = -rx * u[1] + rz * u[0]
    k = (along >= s0 - 1) & (along <= s1 + 1) & (abs(across) <= hw)
    al, h, cl = along[k], P['h'][k], P['c'][k]
    def env(classes, minh):
        m = np.isin(cl, classes); t = np.full(len(s), -1e9)
        idx = np.clip(np.round((al[m] - s0) / ds).astype(int), 0, len(s) - 1); np.maximum.at(t, idx, h[m])
        t = np.where(t > -1e8, t, gnd); t = maximum_filter1d(t, int(1.5 / ds) | 1); t = gaussian_filter1d(t, 0.8 / ds)
        return np.where(t - gnd > minh, t, np.nan)
    d = np.isin(cl, [3, 4, 5]) & (h - np.interp(al, s, gnd) > 0.6)
    return dict(s=s, gnd=gnd, rge=rg, veg=env([3, 4, 5], 0.8), bat=env([6], 1.5), dots=(al[d], h[d]))

def span_along(c, u, s0, s1, poly):
    ln = LineString([(c[0] + u[0] * s0, c[1] + u[1] * s0), (c[0] + u[0] * s1, c[1] + u[1] * s1)]); out = []
    g = ln.intersection(poly)
    for part in (g.geoms if hasattr(g, 'geoms') else [g]):
        if part.is_empty or part.length < 0.5: continue
        ss = sorted(((p[0] - c[0]) * u[0] + (p[1] - c[1]) * u[1]) for p in part.coords); out.append((ss[0], ss[-1]))
    return out

def bati_bdtopo(c, u, s0, s1, s, gnd, hw=2.5):
    """Bâti existant : gabarits BD TOPO (emprises et hauteurs de pcmi.json → blds ; bâtiments projetés exclus) dans le couloir ± hw m : (s_debut, s_fin, z_haut, base)."""
    ln = LineString([(c[0] + u[0] * s0, c[1] + u[1] * s0), (c[0] + u[0] * s1, c[1] + u[1] * s1)]).buffer(hw, cap_style=2); out = []
    for b in D.Q['blds']:
        if b.get('projected') or not b.get('fp') or not b.get('h'): continue
        g = ln.intersection(Polygon(b['fp']))
        if g.is_empty: continue
        pts = [p for part in (g.geoms if hasattr(g, 'geoms') else [g]) if part.geom_type == 'Polygon' for p in part.exterior.coords]
        ss = [((p[0] - c[0]) * u[0] + (p[1] - c[1]) * u[1]) for p in pts]; a, bb = min(ss), max(ss)
        if bb - a < 0.8: continue
        m = (s >= a) & (s <= bb); base = float(gnd[m].min()) if m.any() else float(np.interp((a + bb) / 2, s, gnd))
        out.append((a, bb, base + float(b['h']), base))
    return out

def _plab(i):
    t = i.replace('l_97409000', '')
    return (t[:2] + ' ' + str(int(t[2:]))) if len(t) > 2 and t[2:].isdigit() else t

def limites(c, u, s0, s1, lots):
    """Limites croisées par l'axe : assiette FJT, lot SIDR, parcelles voisines du cadastre (pcmi.json → lots), axe du chemin. → [(s, libellé, couleur)] dédoublonné."""
    ln = LineString([(c[0] + u[0] * s0, c[1] + u[1] * s0), (c[0] + u[0] * s1, c[1] + u[1] * s1)]); cand = []
    def sa(g):
        return [((p[0] - c[0]) * u[0] + (p[1] - c[1]) * u[1]) for part in (g.geoms if hasattr(g, 'geoms') else [g]) if not part.is_empty and part.geom_type == 'Point' for p in part.coords]
    for a, b in lots: cand += [(a, 'limite assiette FJT', '#ff8a1f', 0), (b, 'limite assiette FJT', '#ff8a1f', 0)]
    for l in D.Q['lots']:
        if 'FJT' in l['id']: continue
        sidr = 'SIDR' in l['id']
        for v in sa(ln.intersection(Polygon(l['ring']).boundary)): cand.append((v, 'limite lot SIDR' if sidr else 'parcelle ' + _plab(l['id']), '#4a5f8a' if sidr else '#8a8a8a', 1 if sidr else 2))
    for r in D.Q['roads']:
        for v in sa(ln.intersection(LineString(r['pts']))): cand.append((v, 'axe ' + (r.get('nm') or 'voie').replace('Chemin', 'chemin'), '#8c5a2b', 1))
    cand.sort(key=lambda t: t[3]); out = []
    for v, lab, col, _ in cand:
        if v < s0 + 0.5 or v > s1 - 0.5 or any(abs(v - o[0]) < 1.6 for o in out): continue
        out.append((v, lab, col))
    return sorted(out)

def draw(name, title, sub, c, u, s0, s1, endL, endR, W=760, VEX=1.0, out_dir=None):
    pr = profile(c, u, s0, s1); s, gnd = pr['s'], pr['gnd']
    spans = [(a, b, bl) for bl in D.BLOCKS for a, b in span_along(c, u, s0, s1, Polygon(bl['fp']))]; lots = span_along(c, u, s0, s1, Polygon(D.LOT))
    nm = lambda a: float(np.nanmax(a)) if np.isfinite(a).any() else float(gnd.max())
    bld = bati_bdtopo(c, u, s0, s1, s, gnd); marks = limites(c, u, s0, s1, lots)
    zt = max([nm(pr['veg']), float(gnd.max())] + [bl['faitage'] for _, _, bl in spans] + [t for _, _, t, _ in bld]) + 4.0; zb = math.floor(gnd.min()) - 2.5
    ml, mr, mt, mb = 52, 22, 46, 62; PW = W - ml - mr; k = PW / (s1 - s0); PH = (zt - zb) * k * VEX; H = PH + mt + mb
    X = lambda v: ml + (v - s0) * k; Y = lambda z: mt + (zt - z) * k * VEX
    E = ['<defs><pattern id="ht%s" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line y2="7" stroke="#8d7c5a" stroke-width="0.7"/></pattern></defs>' % name,
         '<rect x="0" y="0" width="%d" height="%.0f" fill="#fff"/>' % (W, H)]
    for z in range(int(math.ceil(zb)), int(zt) + 1):
        if z % 2: continue
        E.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="#e6e6e6" stroke-width="0.6"/><text x="%d" y="%.1f" font-size="9" fill="#777" text-anchor="end">%d</text>' % (ml, W - mr, Y(z), Y(z), ml - 5, Y(z) + 3, z))
    E.append('<text x="10" y="%.1f" font-size="8.5" fill="#777" transform="rotate(-90 10 %.1f)" text-anchor="middle">m NGR (hauteurs x%g)</text>' % (mt + PH / 2, mt + PH / 2, VEX))
    for a, b in lots:
        E.append('<rect x="%.1f" y="%d" width="%.1f" height="%.1f" fill="#ff8a1f" fill-opacity="0.07"/>' % (X(a), mt, X(b) - X(a), PH))
        for v in (a, b): E.append('<line x1="%.1f" x2="%.1f" y1="%d" y2="%.1f" stroke="#ff8a1f" stroke-width="1.2" stroke-dasharray="5 3"/>' % (X(v), X(v), mt, mt + PH))
    lot_label = ('<text x="%.1f" y="%d" font-size="9" fill="#b35d00" font-weight="700" text-anchor="middle" style="paint-order:stroke;stroke:#fff;stroke-width:3px">assiette FJT</text>' % ((X(lots[0][0]) + X(lots[-1][1])) / 2, mt + PH - 8)) if lots else None
    def band(arr, fill, stroke, op):
        ok = np.isfinite(arr); i = 0; n = len(s)
        while i < n:
            if not ok[i]: i += 1; continue
            j = i
            while j + 1 < n and ok[j + 1]: j += 1
            if j - i >= 2:
                top = ' '.join('%.1f,%.1f' % (X(s[q]), Y(arr[q])) for q in range(i, j + 1)); bot = ' '.join('%.1f,%.1f' % (X(s[q]), Y(gnd[q])) for q in range(j, i - 1, -1))
                E.append('<polygon points="%s %s" fill="%s" fill-opacity="%s" stroke="%s" stroke-width="0.8" stroke-linejoin="round"/>' % (top, bot, fill, op, stroke))
            i = j + 1
    for a_, b_, top_, base_ in bld:
        E.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="%s" stroke-width="0.9"/>' % (X(a_), Y(top_), X(b_) - X(a_), Y(base_ - 1.5) - Y(top_), GREY, GREY_S))
    band(pr['veg'], GREEN, GREEN_S, 0.45)
    ax, ah = pr['dots']; sel = np.arange(0, len(ax), max(1, len(ax) // 1800))
    E.append('<g fill="%s" fill-opacity="0.35">%s</g>' % (GREEN_S, ''.join('<circle cx="%.1f" cy="%.1f" r="0.7"/>' % (X(ax[i]), Y(ah[i])) for i in sel)))
    pts = ' '.join('%.1f,%.1f' % (X(s[i]), Y(gnd[i])) for i in range(len(s))); base = mt + PH
    E.append('<polygon points="%s %.1f,%.1f %.1f,%.1f" fill="#f3ecdd"/><polygon points="%s %.1f,%.1f %.1f,%.1f" fill="url(#ht%s)"/>' % (pts, X(s1), base, X(s0), base, pts, X(s1), base, X(s0), base, name))
    E.append('<polyline points="%s" fill="none" stroke="#8a8a8a" stroke-width="0.9" stroke-dasharray="3 2.5"/>' % ' '.join('%.1f,%.1f' % (X(s[i]), Y(pr['rge'][i])) for i in range(len(s))))
    E.append('<polyline points="%s" fill="none" stroke="#111" stroke-width="2" stroke-linejoin="round"/>' % pts)
    if lot_label: E.append(lot_label)
    # limites : trait vertical pointillé + étiquette HORIZONTALE en haut du cadre, rangées décalées pour ne jamais se chevaucher (retour de Mathias du 23/10)
    rows = []
    for v, lab, col in sorted(marks, key=lambda m: X(m[0])):
        if lab == 'limite assiette FJT': lab = 'assiette FJT'
        x = X(v); w = 5.0 * len(lab) + 6; x0 = min(max(x - w / 2, ml), W - mr - w)
        r = next((k for k, end in enumerate(rows) if x0 > end + 4), None)
        if r is None: rows.append(0); r = len(rows) - 1
        rows[r] = x0 + w; ty = mt + 11 + 11 * r
        E.append('<line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="%s" stroke-width="0.9" stroke-dasharray="1.5 2.5"/>' % (x, x, ty + 2, mt + PH, col))
        E.append('<text x="%.1f" y="%.1f" font-size="8.5" font-weight="600" fill="%s" style="paint-order:stroke;stroke:#fff;stroke-width:3px">%s</text>' % (x0 + 3, ty, col, lab))
    for si, (a, b, bl) in enumerate(spans):
        r, eg, fa = bl['rdc'], bl['egout'], bl['faitage']; xa, xb = X(a), X(b); mx = (xa + xb) / 2
        E.append('<path d="M%.1f,%.1f L%.1f,%.1f L%.1f,%.1f L%.1f,%.1f L%.1f,%.1f L%.1f,%.1f Z" fill="none" stroke="#6b2d14" stroke-width="1.3" stroke-dasharray="5 3" stroke-linejoin="round"/>' % (xa, Y(r), xa, Y(eg), xa - 1.5, Y(eg), mx, Y(fa), xb + 1.5, Y(eg), xb, Y(eg)) + '<path d="M%.1f,%.1f L%.1f,%.1f" fill="none" stroke="#6b2d14" stroke-width="1.3" stroke-dasharray="5 3"/><line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="#6b2d14" stroke-width="1.3" stroke-dasharray="5 3"/>' % (xb, Y(eg), xb, Y(r), xa, xb, Y(r), Y(r)))
        E.append('<text x="%.1f" y="%.1f" font-size="9" font-weight="700" fill="#4a1b0a" text-anchor="middle" style="paint-order:stroke;stroke:#fff;stroke-width:3px">%s · faîtage %s</text>' % (mx, Y(fa) - 5 - (si % 2) * 11, bl['name'].replace('’', "'"), f2(fa)))
        E.append('<text x="%.1f" y="%.1f" font-size="8" fill="#4a1b0a" text-anchor="middle" style="paint-order:stroke;stroke:#fff;stroke-width:2.5px">égout %s</text><text x="%.1f" y="%.1f" font-size="8" fill="#4a1b0a" text-anchor="middle" font-weight="700" style="paint-order:stroke;stroke:#fff;stroke-width:2.5px">RDC %s</text>' % (mx, Y(eg) + 11, f2(eg), mx, Y(r) - 4, f2(r)))
    def cote(sv, col='#111', down=False, anchor='middle', bold=True):
        z = float(np.interp(sv, s, gnd))
        E.append('<circle cx="%.1f" cy="%.1f" r="2.6" fill="#fff" stroke="#111" stroke-width="1.2"/><text x="%.1f" y="%.1f" font-size="9.5" font-weight="%d" fill="%s" text-anchor="%s" style="paint-order:stroke;stroke:#fff;stroke-width:3px">%s</text>' % (X(sv), Y(z), X(sv), Y(z) + (15 if down else -8), 700 if bold else 500, col, anchor, f2(z)))
    cote(s0, anchor='start'); cote(s1, anchor='end')
    imin, imax = int(np.argmin(gnd)), int(np.argmax(gnd))
    for i in (imax, imin):
        if abs(s[i] - s0) > 12 and abs(s[i] - s1) > 12: cote(s[i], down=(i == imin))
    for a, b in lots:
        for v in (a, b):
            if abs(v - s0) > 12 and abs(v - s1) > 12: cote(v, col='#b35d00', down=True, bold=False)
    yb = mt + PH + 16
    E.append('<line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="#333" stroke-width="0.8"/><line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="#333"/><line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="#333"/>' % (X(s0), X(s1), yb, yb, X(s0), X(s0), yb - 4, yb + 4, X(s1), X(s1), yb - 4, yb + 4))
    E.append('<text x="%.1f" y="%.1f" font-size="10" font-weight="700" fill="#333" text-anchor="middle" style="paint-order:stroke;stroke:#fff;stroke-width:3px">%d m</text>' % (X((s0 + s1) / 2), yb - 4, round(s1 - s0)))
    dz = float(gnd.max() - gnd.min()); zl, zr = float(gnd[0]), float(gnd[-1]); L = s1 - s0; slope = (zr - zl) / L * 100
    lt = ''; lstat = None
    if lots:
        la, lb = lots[0][0], lots[-1][1]; m_ = (s >= la) & (s <= lb); za, zb_ = float(np.interp(la, s, gnd)), float(np.interp(lb, s, gnd)); lstat = dict(L=lb - la, dz=float(gnd[m_].max() - gnd[m_].min()), slope=(zb_ - za) / (lb - la) * 100, za=za, zb=zb_)
        lt = "dans l'assiette : Δ %s m · pente %s %% sur %d m" % (f1(lstat['dz']), f1(abs(lstat['slope'])), round(lb - la))
    E.append('<text x="%d" y="18" font-size="12" font-weight="700" fill="#1d1d1d">%s</text><text x="%d" y="33" font-size="9" fill="#555">%s</text>' % (ml, title, ml, sub))
    E.append('<text x="%.1f" y="18" font-size="10" font-weight="700" fill="#111" text-anchor="end">Sol : Δ %s m · pente bout à bout %s %%</text><text x="%.1f" y="32" font-size="9" fill="#555" text-anchor="end">%s</text>' % (W - mr, f1(dz), f1(abs(slope)), W - mr, lt))
    E.append('<text x="%.1f" y="%.1f" font-size="10" font-weight="700" fill="#333">%s</text><text x="%.1f" y="%.1f" font-size="10" font-weight="700" fill="#333" text-anchor="end">%s</text>' % (ml, yb + 16, endL, W - mr, yb + 16, endR))
    lg = [('<line x1="0" x2="22" y1="5" y2="5" stroke="#111" stroke-width="2"/>', 'Sol RGE ALTI 1 m'), ('<line x1="0" x2="22" y1="5" y2="5" stroke="#8a8a8a" stroke-width="1" stroke-dasharray="3 2.5"/>', 'Sol LiDAR (peu fiable)'),
          ('<rect width="22" height="10" fill="%s" fill-opacity="0.45" stroke="%s"/>' % (GREEN, GREEN_S), 'Végétation (cl. 3-5)'), ('<rect width="22" height="10" fill="%s" stroke="%s"/>' % (GREY, GREY_S), 'Bâti existant (BD TOPO)'),
          ('<rect width="22" height="10" fill="none" stroke="#6b2d14" stroke-width="1.3" stroke-dasharray="4 2.5"/>', 'Gabarit du projet')]
    gx = ml
    for sv, t in lg: E.append('<g transform="translate(%.1f,%.1f)">%s<text x="28" y="9" font-size="9" fill="#333">%s</text></g>' % (gx, H - 18, sv, t)); gx += 28 + 4.8 * len(t) + 14
    svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %.0f" font-family="Helvetica, Arial, sans-serif">%s</svg>' % (W, H, ''.join(E))
    open(os.path.join(out_dir or D.OUT, 'profil_%s.svg' % name), 'w', encoding='utf-8').write(svg)
    return dict(lot=lstat, L=L, dz=dz, zl=zl, zr=zr, slope=slope, gmin=float(gnd.min()), gmax=float(gnd.max()), lid_dz=float(np.nanmax(pr['rge']) - np.nanmin(pr['rge'])), ar=W / H)

def build(out_dir=None):
    c, cA, uA, uB = axes(); az = D.BLOCKS[0]['az']
    A = draw('A', 'Profil A — terrain naturel avant travaux (axe de la lame A)', 'Sol RGE ALTI 1 m · végétation LiDAR HD · bâti BD TOPO · gabarit du projet en pointillé · cotes en m NGR', cA, uA, -55, 55, 'SSO', 'NNE', out_dir=out_dir)
    B = draw('B', 'Profil B — terrain naturel avant travaux (perpendiculaire aux lames)', "Vers la ravine à l'est : talus et bande B2u · cotes en m NGR", c, uB, -55, 70, 'ONO', 'ESE (ravine)', out_dir=out_dir)
    return dict(A=A, B=B, centre=c)

if __name__ == '__main__':
    print(json.dumps(build(), indent=1, default=float))
