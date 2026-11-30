# Élévations du projet Grand Canal depuis le GLB détaillé de la planche (facade_glb.render_bw : trait N&B, arêtes vives), terrain = maillage GLB de la maquette (RGE ALTI + LiDAR),
# voisins et arbres = pcmi.json. Cotes en m NGR : sol fini (RDC) et acrotère, lus dans les coupes dessinées par la planche (« Acrotère 29,15 m NGR »).
import math, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapely.geometry import Polygon
import gc_data as D
import facade_glb as GL
from sections_ind1 import Dr, fade, CUTPAT
from scipy.ndimage import median_filter

ALT0 = D.ALT0; th = D.terrain(); TAN = math.tan(math.radians(22))

def acrotere(b):
    t = D.piece_text('dessin-v1-%s-coupe' % D.blk_key(b['name']))
    m = re.search(r'(?:Acrot[eè]re|Faîtage)\s+([\d,\.]+)\s*m NGR', t)
    return float(m.group(1).replace(',', '.')) if m else None

def brg(v): return (math.degrees(math.atan2(v[0], -v[1]))) % 360

def draw(O, v, span, depth, fname, scale_m=20, labels=()):
    d = Dr(O, v, span, depth); K = d.K
    ss = [span[0] + i * 0.5 for i in range(int((span[1] - span[0]) / 0.5) + 1)]
    items = []
    for bd in D.Q['blds']:
        fp = bd['fp']; ts = [d.T(*q) for q in fp]; sv = [d.S(*q) for q in fp]
        if max(ts) < 0.5 or min(ts) > depth or max(sv) < span[0] or min(sv) > span[1]: continue
        py = Polygon(fp); mrr = list(py.minimum_rotated_rectangle.exterior.coords); e1, e2 = math.dist(mrr[0], mrr[1]), math.dist(mrr[1], mrr[2])
        rh = min(e1, e2) / 2 * TAN if bd['h'] < 8 else 0
        y0 = min([th(*q) for q in fp] + [th(py.centroid.x, py.centroid.y)])
        items.append((max(0, min(ts)), 'bat', dict(s0=min(sv), s1=max(sv), y0=y0, h=bd['h'], rh=rh)))
    for tr in D.Q['trees']:
        if tr.get('felled'): continue
        tr = dict(tr, h=tr.get('h') or 7.0, r=tr.get('r') or 3.0)
        tt = d.T(tr['x'], tr['z']); sv = d.S(tr['x'], tr['z'])
        if not (-3 < tt < depth) or not (span[0] < sv < span[1]) or tr['h'] < 2.5: continue
        items.append((max(0, tt), 'tree', dict(s=sv, y=th(tr['x'], tr['z']), h=tr['h'], r=tr['r'])))
    ts_p = [d.T(*q) for b in D.BLOCKS for q in b['fp']]; tP = max(0, min(ts_p))
    items.append((tP, 'glb', {})); items.sort(key=lambda it: -it[0])
    tmax = min(depth, max(tP, 5))
    ground = [(q, max(th(O[0] + d.right[0] * q + v[0] * t, O[1] + d.right[1] * q + v[1] * t) for t in range(0, int(tmax) + 1, 3))) for q in ss]
    ground = list(zip(ss, median_filter([g for _, g in ground], size=7, mode='nearest')))
    gmin = min(g for _, g in ground); d.ylo = gmin - 8
    top = max((acrotere(b) or b['egout']) for b in D.BLOCKS) - ALT0
    d.yhi = top + 6
    CTX, PRJ, FG = [], [], []
    for t, k, a in items:
        fg = (k == 'tree' and t < tP - 1); d.el = PRJ if k == 'glb' else FG if fg else CTX
        col = fade(t, depth); sw = 0.6 if t > 5 else 0.9
        if k == 'bat':
            y0, y1 = a['y0'], a['y0'] + a['h']
            pts = [(a['s0'], y0 - 0.5), (a['s1'], y0 - 0.5), (a['s1'], y1)] + ([((a['s0'] + a['s1']) / 2, y1 + a['rh'])] if a['rh'] > 0.3 else []) + [(a['s0'], y1)]
            d.poly(pts, fill='#ffffff', stroke=col, stroke_width=sw)
        elif k == 'tree':
            tc = '#555555' if t < depth * 0.5 else '#9a9a9a'; s0, y, h, r = a['s'], a['y'], a['h'], a['r']
            d.line([(s0, y), (s0, y + h * 0.45)], stroke=tc, stroke_width=0.8); cy = y + h - r * 0.9
            d.el.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" fill-opacity="0.85" stroke="%s" stroke-width="0.7"/>' % (*d.P(s0, cy), r * K, r * 0.85 * K, 'none' if fg else '#ffffff', tc))
        else:
            els, ctr = GL.render_bw(d); d.el.extend(els); d.el.append(ctr)
    d.el = []; gp = ground + [(span[1], d.ylo), (span[0], d.ylo)]
    d.poly(gp, fill='#ffffff', stroke='none'); d.poly(gp, fill='url(#hatch)', stroke='none'); SOL = d.el; d.el = []
    d.line(ground, stroke='#1d1d1d', stroke_width=1.6); TN = d.el; d.el = []
    for sx, lab in labels: d.text(span[0] + 2 if sx < 0 else span[1] - 2, d.yhi - 1.4, lab, 8, anchor='start' if sx < 0 else 'end', fill='#555', font_weight='600')
    # cotes NGR : sol fini et acrotère du corps le plus proche de chaque bord
    halo = 'paint-order:stroke;stroke:#fff;stroke-width:3.2px;stroke-linejoin:round'
    allsv = [d.S(*q) for bb in D.BLOCKS for q in bb['fp']]; seen = set()
    for side, edge in ((1, max(allsv) + 1.0), (-1, min(allsv) - 1.0)):
        ext = lambda b: (max(d.S(*q) for q in b['fp']) if side > 0 else min(d.S(*q) for q in b['fp']))
        b = max(D.BLOCKS, key=lambda bb: ext(bb) * side)
        if b['name'] in seen: continue
        seen.add(b['name']); ac = acrotere(b) or b['egout']; xc = edge + side * 3.0
        for yv, lab in ((b['rdc'] - ALT0, 'RDC'), (ac - ALT0, 'faîtage')):
            d.line([(edge, yv), (xc + side * 0.8, yv)], stroke='#b5452a', stroke_width=0.45, stroke_dasharray='1.5 1')
            d.poly([(xc, yv), (xc + side * 0.9, yv + 0.35), (xc + side * 0.9, yv - 0.35)], fill='#b5452a', stroke='none')
            d.text(xc + side * 1.3, yv - 0.35, '%s %s %s m NGR' % (b['name'].replace('Bât. ', ''), lab, D.f2(yv + ALT0)), 6.2, anchor='start' if side > 0 else 'end', fill='#b5452a', font_weight='600', style=halo)
    LAB = d.el; d.el = []; GRID = []
    for yy in range(int(math.ceil((d.ylo + 3) / 5) * 5), int(d.yhi), 5):
        x, y = d.P(span[0], yy)
        GRID.append('<line x1="0" x2="%.1f" y1="%.1f" y2="%.1f" stroke="#e4e4e4" stroke-width="0.4" stroke-dasharray="2 4"/>' % ((span[1] - span[0]) * K, y, y))
        GRID.append('<g font-size="7" fill="#777"><rect x="1" y="%.1f" width="40" height="9" fill="#fff" fill-opacity="0.85"/><text x="3" y="%.1f">%.0f m NGR</text></g>' % (y - 5, y + 2.5, yy + ALT0))
    Wpx = (span[1] - span[0]) * K; Hpx = (d.yhi - d.ylo) * K; x0 = Wpx / 2 - scale_m * K / 2; y0s = Hpx - 10
    sb = ('<g font-size="9" fill="#333"><rect x="%.1f" y="%.1f" width="%.1f" height="3" fill="#333"/><rect x="%.1f" y="%.1f" width="%.1f" height="3" fill="#fff" stroke="#333" stroke-width=".5"/>'
          '<text x="%.1f" y="%.1f">0</text><text x="%.1f" y="%.1f" text-anchor="end">%d m</text></g>') % (x0, y0s, scale_m / 2 * K, x0 + scale_m / 2 * K, y0s, scale_m / 2 * K, x0, y0s - 3, x0 + scale_m * K, y0s - 3, scale_m)
    cid = 'gcclip-' + os.path.splitext(os.path.basename(fname))[0]
    pp = ' '.join(['%.1f,%.1f' % d.P(*q) for q in ground + [(span[1], d.yhi + 5), (span[0], d.yhi + 5)]])
    PRJ = ['<clipPath id="%s"><polygon points="%s"/></clipPath><g clip-path="url(#%s)">' % (cid, pp, cid)] + PRJ + ['</g>']
    body = ''.join(GRID + CTX + FG + SOL + PRJ + TN + LAB)
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %.0f %.0f" font-family="Helvetica, Arial, sans-serif" class="sx"><defs>' + GL.STYLE + GL.roof_patterns() + CUTPAT +
           '<pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="#b0b0b0" stroke-width="0.6"/></pattern></defs>'
           '<rect width="100%%" height="100%%" fill="#fff"/>%s%s</svg>') % (Wpx, Hpx, body, sb)
    open(fname, 'w', encoding='utf-8').write(svg); return fname


COUPE_ROLES = re.compile(r'dalle|mur-|pignon|toiture|poteau|noyau|paroi|varangue-bois|baie|menuiserie', re.I)
def coupe(b, fname, span=(-10, 10), scale_m=10):
    """Coupe transversale du corps b, au milieu de sa longueur, découpée dans le GLB détaillé (intersection des triangles du projet avec le plan de coupe) :
    dalles, murs, poteaux, noyaux et TOITURE RÉELLE (monopente) tels que dans la maquette. Terrain de la maquette ; cotes en m NGR."""
    az = math.radians(b['az']); u = (math.sin(az), -math.cos(az)); c = Polygon(b['fp']).centroid; O = (c.x, c.y)
    d = Dr(O, u, span, 1.0, K=28.0); K = d.K
    tri, col, roles, _ = GL.projet_triangles()
    nm = 'Bât. ' + b['name'].replace('Bât. ', '')
    sel = np.array([(nm in r) and bool(COUPE_ROLES.search(r.split('·')[-1])) for r in roles])
    t = (tri[:, :, 0] - O[0]) * u[0] + (tri[:, :, 2] - O[1]) * u[1]
    ok = sel & (t.min(1) < 0) & (t.max(1) > 0)
    segs = []
    for i in np.flatnonzero(ok):
        pts = []
        for a, bb in ((0, 1), (1, 2), (2, 0)):
            ta, tb = t[i, a], t[i, bb]
            if (ta < 0) != (tb < 0):
                k = ta / (ta - tb); p = tri[i, a] + (tri[i, bb] - tri[i, a]) * k; pts.append((d.S(p[0], p[2]), p[1]))
        if len(pts) == 2:
            w = 2.2 if re.search(r'dalle|toiture|mur-|noyau|paroi', roles[i].split('·')[-1], re.I) else 1.0
            segs.append((pts[0], pts[1], w))
    ss = [span[0] + i * 0.25 for i in range(int((span[1] - span[0]) / 0.25) + 1)]
    ground = [(q, th(O[0] + d.right[0] * q, O[1] + d.right[1] * q)) for q in ss]
    gmin = min(g for _, g in ground); ytop = max(max(p[0][1], p[1][1]) for p in segs) if segs else b['faitage']
    d.ylo = gmin - 2.5; d.yhi = ytop + 2.0
    d.el = []; gp = ground + [(span[1], d.ylo), (span[0], d.ylo)]
    d.poly(gp, fill='url(#hatch)', stroke='none'); SOL = d.el; d.el = []; d.line(ground, stroke='#1d1d1d', stroke_width=1.6); TN = d.el; d.el = []
    body = ''.join('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="%.2f" stroke-linecap="round"/>' % (*d.P(*p0), *d.P(*p1), w) for p0, p1, w in segs)
    lab = ''
    n = int(b['nlev'])
    for k in range(n + 1):
        y = b['rdc'] + k * b['hEtage']; x, yy = d.P(span[0] + 0.2, y - ALT0)
        lab += '<line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="#b5452a" stroke-width="0.5" stroke-dasharray="3 2"/><text x="%.1f" y="%.1f" font-size="11" fill="#b5452a" font-weight="600" style="paint-order:stroke;stroke:#fff;stroke-width:3px">%s %s m NGR</text>' % (x, x + (span[1] - span[0]) * K * 0.5, yy, yy, x + 3, yy - 3, ('RDC' if k == 0 else 'R+%d' % k) if k < n else 'dalle haute', D.f2(y))
    xt, yt = d.P(span[1] - 0.2, ytop - ALT0)
    lab += '<text x="%.1f" y="%.1f" font-size="11" fill="#b5452a" font-weight="600" text-anchor="end" style="paint-order:stroke;stroke:#fff;stroke-width:3px">haut du toit %s m NGR</text>' % (xt, yt - 3, D.f2(ytop))
    Wpx = (span[1] - span[0]) * K; Hpx = (d.yhi - d.ylo) * K; x0 = Wpx - 20 - scale_m * K; y0s = Hpx - 10
    sb = '<g font-size="11" fill="#333"><rect x="%.1f" y="%.1f" width="%.1f" height="4" fill="#333"/><text x="%.1f" y="%.1f">0</text><text x="%.1f" y="%.1f" text-anchor="end">%d m</text></g>' % (x0, y0s, scale_m * K, x0, y0s - 3, x0 + scale_m * K, y0s - 3, scale_m)
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %.0f %.0f" font-family="Helvetica, Arial, sans-serif" class="sx"><defs><pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="#b0b0b0" stroke-width="0.6"/></pattern></defs>'
           '<rect width="100%%" height="100%%" fill="#fff"/>%s%s%s%s%s</svg>') % (Wpx, Hpx, ''.join(SOL), body, ''.join(TN), lab, sb)
    open(fname, 'w', encoding='utf-8').write(svg); return fname

def build(outdir):
    A = D.BLOCKS[0]; az = math.radians(A['az']); u = (math.sin(az), -math.cos(az)); n = (-u[1], u[0])   # u : axe des corps ; n : perpendiculaire (vers le sud-sud-est)
    c = Polygon(D.LOT).centroid; res = {}
    O1 = (c.x + n[0] * 70, c.y + n[1] * 70); v1 = (-n[0], -n[1])      # regard perpendiculaire aux corps : faces longues
    draw(O1, v1, (-70, 70), 110, os.path.join(outdir, 'facade_long.svg'))
    O2 = (c.x + u[0] * 70, c.y + u[1] * 70); v2 = (-u[0], -u[1])      # regard le long des corps, depuis le chemin : pignons
    draw(O2, v2, (-70, 70), 120, os.path.join(outdir, 'facade_rue.svg'))
    O3 = (c.x - n[0] * 70, c.y - n[1] * 70); v3 = (n[0], n[1])      # regard vers le sud-sud-est : faces coursives (nord)
    draw(O3, v3, (-70, 70), 110, os.path.join(outdir, 'facade_nord.svg'))
    O4 = (c.x - u[0] * 70, c.y - u[1] * 70); v4 = (u[0], u[1])      # regard vers l'est-nord-est depuis le fond du lot : pignons ouest
    draw(O4, v4, (-70, 70), 120, os.path.join(outdir, 'facade_ouest.svg'))
    for b in D.BLOCKS: coupe(b, os.path.join(outdir, 'coupe_%s.svg' % b['name'].replace('Bât. ', '')))
    res.update(brg_long=brg(v1), brg_rue=brg(v2), brg_nord=brg(v3), brg_ouest=brg(v4)); return res

if __name__ == '__main__':
    print(build(D.OUT))
