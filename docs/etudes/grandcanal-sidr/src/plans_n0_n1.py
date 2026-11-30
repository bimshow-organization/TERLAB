# plans_n0_n1.py — Grand Canal (SIDR) : plans schématiques NIVEAU 0 et NIVEAU 1 (étage courant), 30/11/2026.
#   A = solution principale : trois barres du croquis 32 (B1 39,4 · B2 34,7 · B3 31,4 m), R+2, un ASCENSEUR par bâtiment (noyau en saillie côté coursive).
#   B = variante « patio sur dalle » : B2 rapproché de B1 (10 m), B1 SYMÉTRISÉ (coursives face à face sur le patio), socle commun :
#       niveau 0 = parking couvert continu sous B1 + patio + B2 ; niveau 1 = dalle végétalisée (jardin commun) ; un noyau commun
#       (escalier + ascenseur) posé sur la dalle dessert les deux coursives ; B3 garde son ascenseur.
# Usage : GC_PLANCHE=C:/GITHUB/code-runner/docs/bve-pro/planches/grandcanal-v47r-rapport5 python -I -X utf8 src/plans_n0_n1.py
#         → report/plans-30nov/{A,B}-plans.svg + chiffres.json   (puis node src/svg2png.mjs 2 report/plans-30nov/*.svg)
import sys, os, math, json
sys.path.insert(0, os.path.dirname(__file__))
import gc_data as D
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity

OUT = os.path.join(D.ETU, 'report', 'plans-30nov'); os.makedirs(OUT, exist_ok=True)
lot = Polygon(D.LOT); env = Polygon(D.ENV); r1 = Polygon(D.Q['exclusions'][0]['poly']).buffer(0)
blocks = {b['name'][-2:]: b for b in D.BLOCKS}

# ── repère des barres : u le long (azimut 63°), v en travers (vers le sud), origine = coin nord-ouest de B1 ──
fp1 = blocks['B1']['fp']; O = fp1[0]
U = ((fp1[1][0] - O[0]) / 39.4, (fp1[1][1] - O[1]) / 39.4); V = (-U[1], U[0])
if V[1] < 0: V = (U[1], -U[0])
def W(u, v): return (O[0] + u * U[0] + v * V[0], O[1] + u * U[1] + v * V[1])
def uv(p): dx, dz = p[0] - O[0], p[1] - O[1]; return (dx * U[0] + dz * U[1], dx * V[0] + dz * V[1])
def R(u0, u1, v0, v1): return Polygon([W(u0, v0), W(u1, v0), W(u1, v1), W(u0, v1)])

b2uv = [uv(p) for p in blocks['B2']['fp']]; B2u0, B2v0 = min(p[0] for p in b2uv), min(p[1] for p in b2uv)
b3uv = [uv(p) for p in blocks['B3']['fp']]; B3u0, B3u1 = min(p[0] for p in b3uv), max(p[0] for p in b3uv); B3v0, B3v1 = min(p[1] for p in b3uv), max(p[1] for p in b3uv)

TRAME = dict(T1=5.0, T2=7.0, T3=8.5, T4=10.0)
COUL = dict(T1='#f7d9a6', T2='#cfe1f6', T3='#f4c6c0', T4='#d9ccf0')
COURS, LOGT, VAR = 1.40, 8.40, 1.60          # bandes de la lame (11,40 m)
PLACES = dict(T1=1, T2=1, T3=2, T4=2)         # règle SIDR
DUPLEX = 5                                     # 30/11 (Mathias) : la mixité se trouve dans les combles (T4 duplex R+2 / combles)

def lame(nom, u0, L, v0, coursive_nord, niv1, rez=None):
    """une barre : bandes coursive / logements / varangue ; niv1 = typologies de l'étage courant (gauche → droite)"""
    if coursive_nord: bc, bl, bv = (v0, v0 + COURS), (v0 + COURS, v0 + COURS + LOGT), (v0 + COURS + LOGT, v0 + 11.4)
    else: bv, bl, bc = (v0, v0 + VAR), (v0 + VAR, v0 + VAR + LOGT), (v0 + VAR + LOGT, v0 + 11.4)
    k = L / sum(TRAME[t] for t in niv1); cells = []; u = u0
    for t in niv1:
        w = TRAME[t] * k; cells.append(dict(t=t, log=R(u, u + w, *bl), var=R(u + 0.3, u + w - 0.3, *bv), u=(u, u + w))); u += w
    return dict(nom=nom, poly=R(u0, u0 + L, v0, v0 + 11.4), cours=R(u0, u0 + L, *bc), cells=cells, u0=u0, L=L, v0=v0, cn=coursive_nord, rez=rez or [])

def noyau(u0, v0, du=5.6, dv=6.0, asc=True, nom=''):
    """noyau escalier (+ ascenseur) : rectangle u0..u0+du, v0..v0+dv"""
    return dict(poly=R(u0, u0 + du, v0, v0 + dv), esc=R(u0 + 0.2, u0 + 2.9, v0 + 0.3, v0 + dv - 0.3),
                asc=R(u0 + du - 2.2, u0 + du - 0.3, v0 + 0.4, v0 + 2.4) if asc else None, nom=nom)
def escalier_bout(u0, v0, du=3.0, dv=6.0): return dict(poly=R(u0, u0 + du, v0, v0 + dv), esc=R(u0 + 0.2, u0 + du - 0.2, v0 + 0.3, v0 + dv - 0.3), asc=None, nom='')

def ext(fp, dL, side):
    ux, uz = (fp[1][0] - fp[0][0]), (fp[1][1] - fp[0][1]); L = math.hypot(ux, uz); ux, uz = ux / L, uz / L
    if side < 0: ux, uz = -ux, -uz
    pts = sorted(fp, key=lambda p: p[0] * ux + p[1] * uz)[2:]
    return Polygon([pts[0], pts[1], (pts[1][0] + ux * dL, pts[1][1] + uz * dL), (pts[0][0] + ux * dL, pts[0][1] + uz * dL)]).buffer(0)

E3 = ext(blocks['B3']['fp'], 3.4, -1); e3uv = [uv(p) for p in E3.exterior.coords]
B3u0n = min(B3u0, min(p[0] for p in e3uv)); B3L = B3u1 - B3u0n

# ── programmes (croquis 32) ──
N1 = dict(B1=['T1', 'T2', 'T3', 'T2', 'T2', 'T1'], B2=['T1', 'T2', 'T3', 'T2', 'T2'], B3=['T2', 'T3', 'T3', 'T2'])
REZ3 = ['T2', 'hall', 'T2']

def scen_A():
    b1 = lame('B1', 0, 39.4, 0, True, N1['B1'])
    b2 = lame('B2', B2u0, 34.7, B2v0, True, N1['B2'])
    b3 = lame('B3', B3u0n, B3L, B3v0, True, N1['B3'])
    cores = [noyau(39.4 - 7.0, -4.5, du=7.0, dv=4.5, nom='B1'), escalier_bout(-3.0, 2.7),
             noyau(B2u0 + 34.7 - 5.6, B2v0 - 6.0, nom='B2'), escalier_bout(B2u0, B2v0 - 6.0),
             noyau(B3u0n + B3L / 2 - 2.8, B3v0 - 6.0, nom='B3')]
    return dict(id='A', titre='Solution A · trois barres R+2 · un ascenseur par bâtiment', bars=[b1, b2, b3], cores=cores, patio=None, passerelles=[])

GAP = 10.0
def scen_B():
    b1 = lame('B1', 0, 39.4, 0, False, N1['B1'])                       # SYMÉTRISÉ : varangues au nord, coursive sur le patio
    v2 = 11.4 + GAP
    b2 = lame('B2', B2u0, 34.7, v2, True, N1['B2'])                    # rapproché : coursive sur le patio
    b3 = lame('B3', B3u0n, B3L, B3v0, True, N1['B3'])
    ue = min(39.4, B2u0 + 34.7)                                          # bout est commun
    cores = [noyau(ue - 5.6 - 0.4, 11.4 + 2.0, du=5.6, dv=6.0, nom='commun'),
             escalier_bout(-3.0, 2.7), escalier_bout(B2u0, v2 - 6.0),
             noyau(B3u0n + B3L / 2 - 2.8, B3v0 - 6.0, nom='B3')]
    patio = R(max(0, B2u0), ue, 11.4, v2)
    passer = [R(ue - 3.6, ue - 2.0, 11.4, 13.4), R(ue - 3.6, ue - 2.0, v2 - 2.0 - 0.0 + 0.0 - 0.0 + 0.0, v2)]  # passerelles R+2 vers les coursives
    passer[1] = R(ue - 3.6, ue - 2.0, 19.4, v2)
    return dict(id='B', titre='Variante B · patio sur dalle végétalisée · B1 symétrisé, B2 rapproché à 10 m', bars=[b1, b2, b3], cores=cores, patio=patio, passerelles=passer)

# ── stationnement ──
def stalls_A(S):
    """places du v5 (D.V parks) moins celles que touchent les noyaux ; + candidates a/b/c du croquis 32"""
    obst = unary_union([c['poly'] for c in S['cores']])
    keep, lost = [], 0
    for p in D.V['parks']:
        for st in p.get('stalls') or []:
            g = Polygon(st['ring'])
            if g.intersection(obst).area > 0.3: lost += 1
            else: keep.append((g, bool(st.get('pmr'))))
    return keep, lost

def stalls_B(S):
    """socle sous B1 + patio + B2 : rangées parallèles aux barres (place 5,00 × 2,50, allée 6,00), deux modules"""
    b1, b2 = S['bars'][0], S['bars'][1]
    v2b = b2['v0'] + 11.4
    socle = unary_union([b1['poly'], b2['poly'], S['patio']]).convex_hull.intersection(env).difference(r1)
    obst = unary_union([c['poly'] for c in S['cores']] + [R(-3.2, 0, 0, 40)])
    locaux = [R(0.4, 6.4, 11.4 - 0.0, 11.4 + 5.4)]                     # vélos + OM au pied ouest du patio
    obst = unary_union([obst] + locaux)
    rows = [(0.0, 5.0), (11.0, 16.0), (16.8, 21.8), (27.8, 32.8)]
    allees = [(5.0, 11.0), (21.8, 27.8)]
    umin = min(0, b2['u0']) - 1; umax = max(39.4, b2['u0'] + b2['L']) + 1
    keep = []
    for (a, b) in rows:
        u = umin
        while u + 2.5 <= umax:
            g = R(u, u + 2.5, a, b)
            if socle.buffer(0.01).contains(g) and g.intersection(obst).area < 0.05: keep.append([g, False])
            u += 2.5
    # 1 PMR par rangée (place élargie : la voisine est neutralisée en bande de 1,00 m, on compte une place de moins)
    pm = 0
    for (a, b) in rows:
        r = [k for k in keep if abs(uv(k[0].centroid.coords[0])[1] - (a + b) / 2) < 0.1]
        if r: r.sort(key=lambda k: -uv(k[0].centroid.coords[0])[0]); r[0][1] = True; pm += 1; keep.remove(r[1]) if len(r) > 1 else None
    al = [socle.intersection(R(umin, umax, a, b)) for a, b in allees]
    # accès véhicules : chaque allée se prolonge vers l'est jusqu'au chemin Grand Canal (à travers R1 : voirie admise)
    bati = unary_union([S['bars'][2]['poly']] + [c['poly'] for c in S['cores']])
    for a, b in allees:
        st = R(umax - 2, umax + 40, a, b).intersection(lot.buffer(1.0)).difference(socle).difference(bati.buffer(1.0))
        if not st.is_empty:
            st = max(getattr(st, 'geoms', [st]), key=lambda g: g.area); al.append(st)
    return [(g, p) for g, p in keep], socle, al, locaux

# ── dessin ──
S_ = 6.3; x0, z0 = -38, -84; WW, HH = 95, 100
def svg_plan(ox, oy, S, niveau, places, socle=None, allees=(), locaux=()):
    X = lambda x: ox + (x - x0) * S_; Y = lambda z: oy + (z - z0) * S_
    def path(g, **kw):
        out = []
        for pg in getattr(g, 'geoms', [g]):
            if pg.is_empty or pg.geom_type != 'Polygon': continue
            for ring in [pg.exterior] + list(pg.interiors): out.append('M' + ' L'.join('%.1f %.1f' % (X(x), Y(z)) for x, z in ring.coords) + ' Z')
        return '<path d="%s" %s/>' % (' '.join(out), ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items())) if out else ''
    def line(g, **kw):
        return '<polyline points="%s" fill="none" %s/>' % (' '.join('%.1f,%.1f' % (X(x), Y(z)) for x, z in g.coords), ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items()))
    def t(p, s, size=8, rot=True, **kw):
        a = math.degrees(math.atan2(U[1], U[0])) if rot else 0
        return '<text x="%.1f" y="%.1f" font-size="%s" text-anchor="middle" dominant-baseline="middle" transform="rotate(%.1f %.1f %.1f)" %s>%s</text>' % (X(p[0]), Y(p[1]), size, a, X(p[0]), Y(p[1]), ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items()), s)
    o = ['<clipPath id="cp%s%d"><rect x="%d" y="%d" width="%d" height="%d"/></clipPath><g clip-path="url(#cp%s%d)">' % (S['id'], niveau, ox, oy, WW * S_, HH * S_, S['id'], niveau)]
    for r in D.Q['roads']: o.append(path(LineString(r['pts']).buffer(r['w'] / 2), fill='#e6e6e6'))
    for b in D.Q['blds']:
        try: o.append(path(Polygon(b['fp']), fill='#ecebe6', stroke='#b9b6ad', stroke_width=0.6))
        except Exception: pass
    o.append(path(lot, fill='#fbfaf5' if niveau == 1 else '#f3f6ec', stroke='none'))
    for tr in D.Q['trees']:
        if tr.get('felled'): continue
        if not lot.buffer(25).contains(Point(tr['x'], tr['z'])): continue
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#cfe3c4" fill-opacity="0.55" stroke="#9cc28d" stroke-width="0.5"/>' % (X(tr['x']), Y(tr['z']), (tr.get('r') or 2.5) * S_ * 0.8))
    o.append(path(r1.intersection(lot), fill='url(#hR1)', stroke='#c0392b', stroke_width=0.7))
    o.append(path(env, fill='none', stroke='#999', stroke_width=0.7, stroke_dasharray='4 3'))
    o.append(path(lot, fill='none', stroke='#c0392b', stroke_width=1.6, stroke_dasharray='10 3 2 3'))
    bars, cores = S['bars'], S['cores']
    if niveau == 0:
        if socle is not None: o.append(path(socle, fill='#e9e9ec', stroke='#555', stroke_width=1.2))
        if S['id'] == 'A':
            for v in D.Q['voiesLot']: o.append(path(LineString(v['pts']).buffer(v['w'] / 2, cap_style=2).intersection(lot.buffer(4)), fill='#dcdcdc'))
        for a in allees: o.append(path(a, fill='#dcdcdc'))
        for b in bars:
            if b['nom'] == 'B3':
                o.append(path(b['poly'], fill='#fff', stroke='#222', stroke_width=1.4))
                k = b['L'] / 19.0; u = b['u0']
                for item in S.get('rez3', REZ3):
                    w = (7.0 if item != 'hall' else 5.0) * k; g = R(u, u + w, b['v0'] + COURS, b['v0'] + 11.4 - VAR)
                    if item == 'parking': u += w; continue
                    o.append(path(g, fill=COUL['T2'] if item != 'hall' else '#eeeeee', stroke='#555', stroke_width=0.6))
                    o.append(t(uvW(g.centroid), 'T2' if item != 'hall' else 'hall', 8, font_weight='bold' if item != 'hall' else 'normal')); u += w
                o.append(t(W(b['u0'] + b['L'] - 3, b['v0'] + 11.4 - 0.8), '', 1))
            else:
                o.append(path(b['poly'], fill='none', stroke='#222', stroke_width=1.0, stroke_dasharray='6 3'))
                for i in range(0, int(b['L'] // 7.5) + 1):   # poteaux
                    for vv in (b['v0'] + 0.3, b['v0'] + 11.1):
                        uu = b['u0'] + min(i * 7.5, b['L'] - 0.3) + 0.15; o.append(path(R(uu - 0.2, uu + 0.2, vv - 0.2, vv + 0.2), fill='#444'))
        for g, pm in places:
            o.append(path(g, fill='#cbd6ec' if pm else '#ffffff', stroke='#7d8aa6', stroke_width=0.5))
            if pm: o.append(t(uvW(g.centroid), '♿', 6, rot=False, fill='#3b5998'))
        for g in S.get('extras', []):
            o.append(path(g, fill='#ffffff', stroke='#7d8aa6', stroke_width=0.5))
        for g in locaux:
            o.append(path(g, fill='#f1eee4', stroke='#555', stroke_width=0.7)); o.append(t(uvW(g.centroid), 'vélos · OM', 6.5))
        if S['patio'] is not None:
            o.append(path(S['patio'], fill='none', stroke='#2e8b57', stroke_width=0.8, stroke_dasharray='2 2'))
            o.append(t(uvW(S['patio'].centroid), 'dalle du patio au-dessus (R+1)', 7, fill='#2e7d4f'))
    else:
        if S['patio'] is not None:
            o.append(path(S['patio'], fill='#b9dca7', stroke='#2e8b57', stroke_width=1.0))
            c = S['patio'].bounds
            pu0, pu1 = 0, 39.4
            for i, (pu, pv) in enumerate([(4, 14.5), (11, 18.5), (18, 14.5), (25, 18.5)]):
                o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#8fc27a" stroke="#4f8a3c" stroke-width="0.8"/>' % (X(W(pu, pv)[0]), Y(W(pu, pv)[1]), 2.2 * S_))
            o.append(t(W(14.5, 16.4), 'PATIO · dalle végétalisée (jardin commun)', 8, fill='#1e5e34', font_weight='bold'))
            o.append(t(W(14.5, 17.8), 'substrat 0,60 m, arbres en bacs, sur le parking couvert', 6.5, fill='#1e5e34'))
        for b in bars:
            o.append(path(b['poly'], fill='#fff', stroke='#222', stroke_width=1.5))
            o.append(path(b['cours'], fill='#eeeeee', stroke='#888', stroke_width=0.4))
            cu = b['cours'].centroid; o.append(t(uvW(cu), 'coursive', 6, fill='#666'))
            for i, c in enumerate(b['cells']):
                o.append(path(c['log'], fill=COUL[c['t']], stroke='#444', stroke_width=0.7))
                o.append(path(c['var'], fill='#e3f1dc', stroke='#6a9a5b', stroke_width=0.5))
                o.append(t(uvW(c['log'].centroid), c['t'][:2], 9, font_weight='bold'))
                o.append(t(uvW(c['log'].centroid), '', 1))
            lab = b['poly'].centroid; uvl = uv(lab.coords[0])
        for p in S['passerelles']: o.append(path(p, fill='#fff', stroke='#555', stroke_width=0.8, stroke_dasharray='3 2'))
    for c in cores:
        o.append(path(c['poly'], fill='#ffffff', stroke='#222', stroke_width=1.2))
        bx = c['esc'].bounds
        o.append(path(c['esc'], fill='#f4f4f4', stroke='#666', stroke_width=0.5))
        eu = [uv(p) for p in c['esc'].exterior.coords]; ua, ub = min(p[0] for p in eu), max(p[0] for p in eu); va, vb = min(p[1] for p in eu), max(p[1] for p in eu)
        for k in range(1, 10):
            vv = va + (vb - va) * k / 10; o.append(line(LineString([W(ua, vv), W(ub, vv)]), stroke='#999', stroke_width=0.4))
        if c['asc'] is not None:
            o.append(path(c['asc'], fill='#ffe9a8', stroke='#b07d00', stroke_width=0.8))
            au = [uv(p) for p in c['asc'].exterior.coords]; a0, a1 = min(p[0] for p in au), max(p[0] for p in au); b0, b1 = min(p[1] for p in au), max(p[1] for p in au)
            o.append(line(LineString([W(a0, b0), W(a1, b1)]), stroke='#b07d00', stroke_width=0.6)); o.append(line(LineString([W(a1, b0), W(a0, b1)]), stroke='#b07d00', stroke_width=0.6))
    for b in bars:
        p = W(b['u0'] + b['L'] / 2, b['v0'] - 2.2 if not (S['id'] == 'B' and b['nom'] == 'B2') else b['v0'] + 11.4 + 2.2)
        if S['id'] == 'B' and b['nom'] == 'B1': p = W(b['u0'] + b['L'] / 2 - 6, -2.2)
        o.append(t(p, '%s · %s m · R+2' % (b['nom'], ('%.1f' % b['L']).replace('.', ',')), 9, font_weight='bold'))
    o.append(t(W(52, 30), 'Chemin Grand Canal', 8, rot=False, fill='#777', transform_extra=''))
    o.append('</g>')
    # nord + échelle
    o.append('<g transform="translate(%d,%d)"><polygon points="0,-12 4,5 0,2 -4,5" fill="#333"/><text x="0" y="-15" font-size="9" text-anchor="middle">N</text></g>' % (ox + 22, oy + 30))
    o.append('<g transform="translate(%d,%d)"><rect width="%d" height="3" fill="#333"/><rect x="%d" width="%d" height="3" fill="#fff" stroke="#333" stroke-width="0.6"/><text x="0" y="13" font-size="8">0</text><text x="%d" y="13" font-size="8" text-anchor="middle">10</text><text x="%d" y="13" font-size="8" text-anchor="end">20 m</text></g>' % (ox + 16, oy + HH * S_ - 22, 10 * S_, 10 * S_, 10 * S_, 10 * S_, 20 * S_))
    o.append('<rect x="%d" y="%d" width="%d" height="%d" fill="none" stroke="#999" stroke-width="0.6"/>' % (ox, oy, WW * S_, HH * S_))
    return '\n'.join(o).replace(' transform-extra=""', '')

def uvW(pt): return (pt.x, pt.y)

def bilan(S, places):
    lg = {k: 0 for k in TRAME}
    for b in S['bars']:
        for c in b['cells']: lg[c['t']] += 2          # R+1 et R+2 identiques
    lg['T2'] += 2                                     # rez de B3 : 2 T2
    lg['T2'] -= DUPLEX; lg['T4'] += DUPLEX            # R+2 + combles : T2 du R+2 → T4 en duplex (3 dans B1, 2 dans B2)
    n = sum(lg.values()); besoin = sum(PLACES[t] * k for t, k in lg.items())
    return lg, n, besoin

def pleine_terre(S, places, socle=None, allees=()):
    imp = [b['poly'] for b in S['bars']] + [c['poly'] for c in S['cores']] + [g for g, _ in places] + list(allees)
    if S['id'] == 'A': imp += [LineString(v['pts']).buffer(v['w'] / 2, cap_style=2) for v in D.Q['voiesLot']]
    if socle is not None: imp.append(socle)
    u = unary_union(imp).intersection(lot)
    return 100 * (1 - u.area / lot.area), u.area

def planche(S):
    if S['id'] == 'A':
        keep, lost = stalls_A(S); socle, allees, locaux = None, [], []
        cand = 10   # croquis 32 : a +2 sous B2 allongé, b +4 en créneau voie M, c +4 poche B3 (non dessinées : à confirmer)
        posees = len(keep)
    else:
        keep, socle, allees, locaux = stalls_B(S); lost, cand = 0, 0
        # poche de B3 conservée (places extérieures du v5, 8) : on les reprend si elles ne touchent rien
        poche = [p for p in D.V['parks'] if p.get('kind') == 'voie']
        for p in poche:
            for st in p.get('stalls') or []:
                g = Polygon(st['ring'])
                if g.intersection(socle).area < 0.1: keep.append((g, bool(st.get('pmr'))))
        posees = len(keep)
    lg, n, besoin = bilan(S, keep)
    pt, imp = pleine_terre(S, keep, socle, allees)
    dist = {}
    b1, b2, b3 = (b['poly'] for b in S['bars'])
    dist = dict(B1_B2=round(b1.distance(b2), 1), B2_B3=round(b2.distance(b3), 1))
    hors_env = round(sum(c['poly'].difference(env).area for c in S['cores']) + sum(b['poly'].difference(env).area for b in S['bars']), 1)
    en_r1 = round(sum(c['poly'].intersection(r1).area for c in S['cores']) + sum(b['poly'].intersection(r1).area for b in S['bars']), 1)
    ch = dict(id=S['id'], logements=n, typologies=lg, places_requises=besoin, places_posees=posees, places_candidates=cand, places_perdues_noyaux=lost,
              pmr=sum(1 for _, p in keep if p), pleine_terre_pct=round(pt, 1), distances=dist, hors_enveloppe_m2=hors_env, en_R1_m2=en_r1,
              ascenseurs=sum(1 for c in S['cores'] if c['asc'] is not None))
    # SVG
    Wd, Hd = int(2 * WW * S_ + 40 + 30), int(HH * S_ + 270)
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="Segoe UI, Arial" fill="#222">' % (Wd, Hd),
         '<defs><pattern id="hR1" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="#c0392b" stroke-width="1"/></pattern></defs>',
         '<rect width="%d" height="%d" fill="#fff"/>' % (Wd, Hd),
         '<text x="20" y="30" font-size="17" font-weight="bold">Grand Canal · %s</text>' % S['titre'],
         '<text x="20" y="50" font-size="11" fill="#555">Plans schématiques · étude de capacité SIDR · AX 255 + 256 · Saint-André · 30/11/2026 · document de travail</text>']
    oy = 64
    o.append('<text x="20" y="%d" font-size="12" font-weight="bold">NIVEAU 0 · rez-de-chaussée (stationnement, halls)</text>' % (oy + 14))
    o.append('<text x="%d" y="%d" font-size="12" font-weight="bold">NIVEAU 1 · étage courant (R+1 ; R+2 identique)</text>' % (40 + WW * S_, oy + 14))
    o.append(svg_plan(20, oy + 22, S, 0, keep, socle, allees, locaux))
    o.append(svg_plan(40 + WW * S_, oy + 22, S, 1, keep))
    y = oy + 22 + HH * S_ + 26
    def T(x, s, size=10.5, **kw):
        o.append('<text x="%d" y="%d" font-size="%s" %s>%s</text>' % (x, y, size, ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items()), s))
    T(20, 'Bilan', 12, font_weight='bold')
    T(350, 'Légende', 12, font_weight='bold')
    T(40 + WW * S_, 'Points à valider', 12, font_weight='bold')
    y += 18
    pct = {k: round(100 * v / n) for k, v in lg.items()}
    lignes = ['Logements : %d (B1 %d · B2 %d · B3 %d)' % (n, 2 * len(S['bars'][0]['cells']), 2 * len(S['bars'][1]['cells']), 2 * len(S['bars'][2]['cells']) + 2),
              'Typologies : %d T1 · %d T2 · %d T3 · %d T4 (%d/%d/%d/%d %%)' % (lg['T1'], lg['T2'], lg['T3'], lg['T4'], pct['T1'], pct['T2'], pct['T3'], pct['T4']),
              '   dont %d T4 en duplex R+2 / combles (B1 3 · B2 2) : égout 8,4 m ≤ 9 m, lucarnes' % DUPLEX,
              'Places : %d requises (1 par T1-T2, 2 dès le T3)' % besoin,
              ('   %d posées + %d candidates à confirmer = %d' % (posees, cand, posees + cand)) if cand else ('   %d posées dont %d PMR' % (posees, ch['pmr'])),
              'Pleine terre ≈ %.0f %% (minimum PLU 30 %%)' % pt,
              'Ascenseurs : %d · logements accessibles : %d / %d' % (ch['ascenseurs'], n, n),
              'Écarts : B1-B2 %.1f m · B2-B3 %.1f m' % (dist['B1_B2'], dist['B2_B3'])]
    leg = [('#f7d9a6', 'T1 (35 m²)'), ('#cfe1f6', 'T2 (54 m²)'), ('#f4c6c0', 'T3 (68 m²)'), ('#e3f1dc', 'varangue'), ('#eeeeee', 'coursive'), ('#ffe9a8', 'ascenseur'), ('#cbd6ec', 'place PMR'), ('url(#hR1)', 'PPRN R1')]
    if S['id'] == 'A':
        vig = ['Noyaux avec ascenseur en saillie côté coursive : %d place(s) du v5 perdue(s) au rez' % lost,
               'Façade B1 : 39,4 m (40 m max) ; noyau en saillie hors longueur de façade, à confirmer',
               'Places candidates (croquis 32) : a sous B2, b en créneau voie M, c poche B3',
               'B3 : 2 T2 de plain-pied au rez + hall ; plancher au-dessus de la cote PPRN',
               'Trames T1 5 / T2 7 / T3 8,5 m : plans de logements à recaler (moteur)']
    else:
        vig = ['B1-B2 à %.1f m < 12 m (Ub1 art. 2.1.4) : un seul bâtiment sur socle commun ?' % dist['B1_B2'],
               '   sinon dérogation à justifier : coursives face à face, pas de séjour en vis-à-vis',
               'B1 symétrisé : varangues au nord (soleil) ; coursive au sud sur le patio',
               'Dalle : jardin commun non compté en pleine terre ; parking couvert ventilé',
               'PPRN : parking au rez au-dessus de la cote de référence (comme au v5)',
               'Noyau commun : escalier + ascenseur, passerelles R+2 ; escaliers ouest conservés']
    y0 = y
    for s in lignes: T(20, s, 10.5); y += 15
    y = y0
    for i, (c, s) in enumerate(leg):
        xx = 350 + (i % 2) * 135; yy = y0 + (i // 2) * 17
        o.append('<rect x="%d" y="%d" width="14" height="10" fill="%s" stroke="#555" stroke-width="0.5"/><text x="%d" y="%d" font-size="10">%s</text>' % (xx, yy - 9, c, xx + 20, yy, s))
    y = y0
    for s in vig: T(40 + WW * S_, ('• ' if not s.startswith('   ') else '') + s, 10); y += 15
    o.append('</svg>')
    f = os.path.join(OUT, '%s-plans.svg' % S['id']); open(f, 'w', encoding='utf-8').write('\n'.join(o))
    return f, ch

if __name__ == '__main__':
  res = []
  for S in (scen_A(), scen_B()):
    f, ch = planche(S); res.append(ch); print(f); print(json.dumps(ch, ensure_ascii=False))
  json.dump(res, open(os.path.join(OUT, 'chiffres.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
