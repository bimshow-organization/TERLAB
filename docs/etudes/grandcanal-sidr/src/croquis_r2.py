# Croquis R+2 « objectif 32 logements » (04/11/2026, après l'accord du devis) : SVG simples, pas des plans.
#  croquis-0 : état retenu (rdc11, 22 lgts, 35 places) + gisements (marges des barres, poches libres, pleine terre).
#  croquis-1 : proposition R+2 « barres optimisées » : B2 et B3 allongés jusqu'à leurs marges, typologies resserrées, B3 en R+2,
#              rangée de P8 prolongée vers l'ouest dans la poche libre.
# Usage : python -I -X utf8 src/croquis_r2.py   (sorties dans report/croquis/)
import os, sys, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('GC_PLANCHE', 'C:/GITHUB/code-runner/docs/bve-pro/planches/grandcanal-v47r-rapport5')
import gc_data as D
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely import affinity

OUT = os.path.join(os.path.dirname(HERE), 'report', 'croquis'); os.makedirs(OUT, exist_ok=True)
f1 = D.f1
LOT = Polygon(D.LOT); ENV = Polygon(D.ENV); R1 = Polygon(D.Q['exclusions'][0]['poly']).buffer(0).intersection(LOT.buffer(2))
BL = {b['name'][-2:]: b for b in D.BLOCKS}
VO = [LineString(v['pts']).buffer(v['w'] / 2, cap_style=2) for v in D.Q['voiesLot']]
PK = [(Polygon(p['poly']), p['places'], p['kind'], p['layout']) for p in D.V['parks']]
SIDR = {'T1': 35, 'T2': 54, 'T3': 68, 'T4': 81}
PROF = 8.06                       # SHAB par mètre de barre mesurée sur B1/B2 (317,5 m² / 39,4 m)
TRAME = {k: v / PROF for k, v in SIDR.items()}
COL = {'T1': '#f6d365', 'T2': '#9fd8a4', 'T3': '#8fb8e8', 'T4': '#c3a3e0', 'noyau': '#bbbbbb', 'local': '#dddddd'}
PL_SIDR = {'T1': 1, 'T2': 1, 'T3': 2, 'T4': 2}

# ── géométrie ──
def axes(fp):
    a, b, c = fp[0], fp[1], fp[2]; L = math.dist(a, b); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    W = math.dist(b, c); v = ((c[0] - b[0]) / W, (c[1] - b[1]) / W); return a, u, v, L, W
def rect(o, u, v, s0, s1, t0, t1):
    P = lambda s, t: (o[0] + u[0] * s + v[0] * t, o[1] + u[1] * s + v[1] * t)
    return [P(s0, t0), P(s1, t0), P(s1, t1), P(s0, t1)]
def allonge(fp, est=0.0, ouest=0.0):
    o, u, v, L, W = axes(fp); return rect(o, u, v, -ouest, L + est, 0, W)

USED = unary_union([Polygon(b['fp']) for b in D.BLOCKS] + VO + [p for p, *_ in PK])
LIBRE_ENV = ENV.difference(R1).difference(USED)
LIBRE_LOT = LOT.difference(R1).difference(USED)
def morceaux(g, amin=20): return sorted([x for x in getattr(g, 'geoms', [g]) if x.area >= amin], key=lambda x: -x.area)

def pleine_terre(extra=()):
    imp = unary_union([Polygon(b['fp']) for b in D.BLOCKS] + VO + [p for p, *_ in PK] + list(extra)).intersection(LOT)
    return LOT.area - imp.area

# ── SVG ──
S = 7.0                                         # px par mètre (≈ 1/570 à l'écran)
X0, Z0, X1, Z1 = LOT.bounds; M = 14
OX, OZ = X0 - M, Z0 - M; WPLAN = (X1 - X0 + 2 * M) * S; HPLAN = (Z1 - Z0 + 2 * M) * S
px = lambda p: '%.1f,%.1f' % ((p[0] - OX) * S, (p[1] - OZ) * S)
def poly(pts, **a): return '<polygon points="%s" %s/>' % (' '.join(px(p) for p in pts), ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in a.items()))
def pg(g, **a):
    out = []
    for x in getattr(g, 'geoms', [g]):
        if x.is_empty: continue
        d = ' '.join('M' + ' L'.join(px(p) for p in r.coords) + ' Z' for r in [x.exterior] + list(x.interiors))
        out.append('<path d="%s" fill-rule="evenodd" %s/>' % (d, ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in a.items())))
    return ''.join(out)
def txt(p, s, size=11, anchor='middle', w='normal', col='#222', rot=0):
    x, y = (p[0] - OX) * S, (p[1] - OZ) * S
    r = ' transform="rotate(%.1f %.1f %.1f)"' % (rot, x, y) if rot else ''
    return '<text x="%.1f" y="%.1f" font-size="%s" text-anchor="%s" font-weight="%s" fill="%s"%s>%s</text>' % (x, y, size, anchor, w, col, r, s)
def line(a, b, **k): return '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" %s/>' % ((a[0] - OX) * S, (a[1] - OZ) * S, (b[0] - OX) * S, (b[1] - OZ) * S, ' '.join('%s="%s"' % (x.replace('_', '-'), y) for x, y in k.items()))
DEFS = ('<defs><pattern id="hR1" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="#d64545" stroke-width="1.4"/></pattern>'
        '<pattern id="hLib" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><line x1="0" y1="0" x2="0" y2="7" stroke="#3a9a4a" stroke-width="1.2"/></pattern>'
        '<marker id="fl" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#e07b00"/></marker></defs>')
ROT = -(90 - 63.08)                             # texte le long des barres (az 63°)

def fond():
    s = [poly(list(LOT.exterior.coords), fill='#f3f6ee', stroke='#b03030', stroke_width=2)]
    s.append(pg(R1, fill='url(#hR1)', stroke='#d64545', stroke_width=0.8, opacity=0.9))
    s.append(poly(list(ENV.exterior.coords), fill='none', stroke='#666', stroke_width=1, stroke_dasharray='5 4'))
    for g in VO: s.append(pg(g.intersection(LOT), fill='#d9dadc', stroke='none'))
    return s

def nord(x, y):
    return ('<g transform="translate(%d,%d)"><circle r="14" fill="#fff" stroke="#333"/><path d="M0,-11 L5,6 L0,2 L-5,6 z" fill="#333"/><text y="-17" font-size="11" text-anchor="middle" font-weight="bold">N</text></g>' % (x, y))
def echelle(x, y):
    return ('<g transform="translate(%d,%d)"><rect width="%.1f" height="5" fill="#333"/><rect x="%.1f" width="%.1f" height="5" fill="#fff" stroke="#333"/>'
            '<text y="18" font-size="10">0</text><text x="%.1f" y="18" font-size="10" text-anchor="middle">10</text><text x="%.1f" y="18" font-size="10" text-anchor="middle">20 m</text></g>' % (x, y, 10 * S, 10 * S, 10 * S, 10 * S, 20 * S))

def barre(fp, seq, niveaux, nom, extra_txt='', sud=False):
    """barre découpée en trames (même découpage à chaque niveau d'habitation) ; seq = [(type, longueur)]"""
    o, u, v, L, W = axes(fp); s = []; x = 0
    for t, w in seq:
        s.append(poly(rect(o, u, v, x, x + w, 0, W), fill=COL.get(t, '#eee'), stroke='#555', stroke_width=0.6))
        c = rect(o, u, v, x + w / 2, x + w / 2, W / 2, W / 2)[0]
        if t in SIDR: s.append(txt((c[0], c[1] + 1.2), t, 10, rot=ROT))
        x += w
    s.append(poly(fp, fill='none', stroke='#111', stroke_width=1.8))
    c = rect(o, u, v, L / 2, L / 2, W + 3.6 if sud else -2.2, 0)[0]
    s.append(txt(c, '<tspan font-weight="bold">%s</tspan> · %s · %s m%s' % (nom, niveaux, f1(L), extra_txt), 11, rot=ROT))
    return s

def compte(seqs):
    T = {}
    for seq, nb in seqs:
        for t, _ in seq:
            if t in SIDR: T[t] = T.get(t, 0) + nb
    return T

def tableau(x, y, lignes, w=330):
    s = []; h = 17
    for i, (a, b, *st) in enumerate(lignes):
        bold = 'bold' if st and st[0] == 'b' else 'normal'; col = '#b03030' if st and st[0] == 'ko' else ('#1d7a33' if st and st[0] == 'ok' else '#222')
        if st and st[0] == 'h':
            s.append('<text x="%d" y="%d" font-size="12.5" font-weight="bold" fill="#333">%s</text>' % (x, y + i * h, a)); continue
        s.append('<text x="%d" y="%d" font-size="11.5" fill="#333">%s</text><text x="%d" y="%d" font-size="11.5" text-anchor="end" font-weight="%s" fill="%s">%s</text>' % (x, y + i * h, a, x + w, y + i * h, bold if bold == 'bold' else ('bold' if col != '#222' else 'normal'), col, b))
    return s

def legende(x, y, items):
    s = []
    for i, (fill, lab) in enumerate(items):
        s.append('<rect x="%d" y="%d" width="16" height="11" fill="%s" stroke="#555" stroke-width="0.6"/><text x="%d" y="%d" font-size="11">%s</text>' % (x, y + i * 16, fill, x + 22, y + i * 16 + 10, lab))
    return s

def page(nom, titre, sous, corps, droite):
    W = WPLAN + 380; H = max(HPLAN, 620) + 70
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Segoe UI, Arial, sans-serif">' % (W, H, W, H), DEFS,
           '<rect width="100%" height="100%" fill="#fff"/>',
           '<text x="16" y="26" font-size="17" font-weight="bold">%s</text><text x="16" y="46" font-size="12" fill="#555">%s</text>' % (titre, sous),
           '<g transform="translate(0,56)">'] + corps + [nord(int(WPLAN - 30), 34), echelle(20, int(HPLAN - 22)), '</g>',
           '<g transform="translate(%d,80)">' % (WPLAN + 10)] + droite + ['</g></svg>']
    p = os.path.join(OUT, nom + '.svg'); open(p, 'w', encoding='utf-8').write('\n'.join(svg)); return p

# ════════════ croquis 0 : état retenu + gisements ════════════
def croquis0():
    s = fond()
    lib = morceaux(LIBRE_LOT)
    for g in lib:
        if g.area > 300 and g.centroid.y > -20:     # poche sud-ouest (entre B2, B3 et la limite sud)
            s.append(pg(g, fill='url(#hLib)', stroke='#3a9a4a', stroke_width=1.2))
            s.append(txt((-4, 2), 'poche libre %d m²' % round(g.area), 11, w='bold', col='#1d6b2c', rot=ROT))
            s.append(txt((-3, 4.6), '(autour de B3 et au sud-ouest)', 9.5, col='#1d6b2c', rot=ROT))
    for p, n, k, lay in PK:
        s.append(poly(list(p.exterior.coords), fill='#c7d0e0' if k == 'voie' else '#dde3ee', stroke='#6b7b99', stroke_width=0.8, fill_opacity=0.85))
    for k, b in BL.items():
        s.append(poly(b['fp'], fill='#fff', stroke='#111', stroke_width=1.8, fill_opacity=0.55))
        s.append(pg(Polygon(b['fp']).buffer(12, join_style=2).exterior.buffer(0.01), fill='none', stroke='#999', stroke_width=0.6))
        s.append(poly(list(Polygon(b['fp']).buffer(12, join_style=2).exterior.coords), fill='none', stroke='#8a8a8a', stroke_width=0.8, stroke_dasharray='2 3'))
    lg = {'B1': '10 lgts (R+1, R+2) · rez parking 10 + rangée 10', 'B2': '8 lgts (R+1, R+2) · rez parking 7', 'B3': '4 lgts (rez + R+1)'}
    for k, b in BL.items():
        o, u, v, L, W = axes(b['fp']); c = rect(o, u, v, L / 2, L / 2, W / 2, W / 2)[0]
        s.append(txt((c[0], c[1] - 1), '<tspan font-weight="bold">%s</tspan> · %s m' % (k, f1(L)), 11.5, rot=ROT))
        s.append(txt((c[0] + 0.9, c[1] + 2.2), lg[k], 9.5, rot=ROT, col='#444'))
    # marges d'allongement (enveloppe hors R1)
    for k, est, ouest in (('B1', 0.6, 0), ('B2', 3.4, 0), ('B3', 0, 3.4)):
        b = BL[k]; o, u, v, L, W = axes(b['fp'])
        if est: s.append(poly(rect(o, u, v, L, L + est, 0, W), fill='#ffb347', stroke='#e07b00', stroke_width=1)); a = rect(o, u, v, L + est + 1, 0, W / 2, 0)[0]; s.append(txt(a, '+%s m' % f1(est), 11, anchor='start', w='bold', col='#c06000'))
        if ouest: s.append(poly(rect(o, u, v, -ouest, 0, 0, W), fill='#ffb347', stroke='#e07b00', stroke_width=1)); a = rect(o, u, v, -ouest - 1, 0, W / 2, 0)[0]; s.append(txt(a, '+%s m' % f1(ouest), 11, anchor='end', w='bold', col='#c06000'))
    # cotes 12 / 13 / 19 m
    for a, b, d in (('B1', 'B2', 13.0), ('B2', 'B3', 18.95)):
        pa, pb = Polygon(BL[a]['fp']), Polygon(BL[b]['fp'])
        from shapely.ops import nearest_points
        q1, q2 = nearest_points(pa, pb)
        s.append(line((q1.x, q1.y), (q2.x, q2.y), stroke='#e07b00', stroke_width=1.3, marker_end='url(#fl)'))
        s.append(txt(((q1.x + q2.x) / 2 + 1.5, (q1.y + q2.y) / 2), '%s m' % f1(d), 11, anchor='start', w='bold', col='#c06000'))
    pt = pleine_terre(); lot = LOT.area
    droite = tableau(0, 0, [
        ('État retenu (rdc11, rapport v5/v6)', '', 'h'),
        ('Logements', '22  (2 T1 · 9 T2 · 9 T3 · 2 T4)'),
        ('Places posées / requises SIDR', '35 / 33'),
        ('', ''),
        ('Ce qui borne', '', 'h'),
        ('Façade max (art. 2.2.1)', '40 m'),
        ('Entre bâtiments (art. 2.1.4)', '12 m'),
        ('B1 : marge à l’enveloppe', '+0,6 m (façade 40)'),
        ('B2 : marge côté rue', '+3,4 m', 'b'),
        ('B3 : marge côté ouest', '+3,4 m', 'b'),
        ('B3 → R+2 (calcul rdc11)', '4 → 7 lgts', 'b'),
        ('Nouveau bâtiment à 12 m de tous', '≈ 0 (3 bouts, 197 m²)', 'ko'),
        ('', ''),
        ('Perméabilité', '', 'h'),
        ('Lot', '%d m²' % round(lot)),
        ('Pleine terre actuelle', '%d m² (%d %%)' % (round(pt), round(100 * pt / lot)), 'ok'),
        ('Minimum PLU 30 %', '%d m²' % round(0.3 * lot)),
        ('Marge mobilisable', '≈ %d m²' % round(pt - 0.3 * lot), 'ok'),
        ('Poche libre sud-ouest (hors R1)', '%d m² (%d dans l’enveloppe)' % (round(lib[1].area) if len(lib) > 1 else 0, round(morceaux(LIBRE_ENV)[1].area)), 'b'),
    ])
    droite += legende(0, 345, [('#ffb347', 'marge d’allongement d’une barre'), ('url(#hLib)', 'poche libre (ni bâti, ni voie, ni place, hors R1)'), ('url(#hR1)', 'PPRN R1 : interdiction'),
                               ('#dde3ee', 'stationnement (sous dalle ou extérieur)'), ('#d9dadc', 'voie interne')])
    droite.append('<text x="0" y="450" font-size="11" fill="#555"><tspan x="0">Tireté gris : 12 m autour de chaque barre.</tspan><tspan x="0" dy="15">Tireté noir : enveloppe (retraits 3 m).</tspan>'
                  '<tspan x="0" dy="15">Pas de nouveau bâtiment possible : les logements</tspan><tspan x="0" dy="15">en plus viennent des barres (longueur, typologies,</tspan><tspan x="0" dy="15">B3 en R+2) ; la marge de pleine terre sert aux places.</tspan></text>')
    return page('croquis-0-etat-gisements', 'Croquis 0 · Où reste-t-il de la place ?', 'Grand Canal AX 255 + 256 · état retenu (22 logements) · marges des barres, poches libres, perméabilité · croquis du 04/11/2026', s, droite)

def p8_ext(fpB3):
    """prolongement de P8 vers l'ouest (même rangée 5 m + allée 5 m), borné par le lot hors R1, B3 allongé et les voies"""
    p8 = next(p for p, n, k, lay in PK if k == 'voie'); cs = list(p8.exterior.coords)
    a, b, c, d = cs[0], cs[1], cs[2], cs[3]
    L8 = math.dist(a, b); u8 = ((a[0] - b[0]) / L8, (a[1] - b[1]) / L8)
    zone = LOT.difference(R1).difference(Polygon(fpB3).buffer(0.5)).difference(unary_union(VO))
    best = 0
    for e in [x * 0.5 for x in range(1, 60)]:
        ext = Polygon([a, (a[0] + u8[0] * e, a[1] + u8[1] * e), (d[0] + u8[0] * e, d[1] + u8[1] * e), d])
        if ext.difference(zone).area > 1.0: break
        best = e
    ext = Polygon([a, (a[0] + u8[0] * best, a[1] + u8[1] * best), (d[0] + u8[0] * best, d[1] + u8[1] * best), d])
    print('  P8 prolongé de %.1f m' % best)
    return ext, int(best // 2.3)

# ════════════ croquis 1 : R+2 « barres optimisées » ════════════
def croquis1():
    s = fond()
    fpB1 = allonge(BL['B1']['fp'], est=0.6); fpB2 = allonge(BL['B2']['fp'], est=3.4); fpB3 = allonge(BL['B3']['fp'], ouest=3.4)
    t = TRAME
    seqB1 = [('T1', t['T1']), ('T2', t['T2']), ('T3', t['T3']), ('T3', t['T3']), ('T2', t['T2']), ('T1', t['T1'])]
    seqB2 = [('T1', t['T1']), ('T2', t['T2']), ('T3', t['T3']), ('T3', t['T3']), ('T2', t['T2'])]
    NOY = 4.6                                   # noyau de B3 (escalier + palier, rdc11 : 15,9 → 20,8)
    seqB3 = [('T2', t['T2']), ('T3', t['T3']), ('noyau', NOY), ('T2', t['T2']), ('T1', t['T1'])]
    for seq, fp in ((seqB1, fpB1), (seqB2, fpB2), (seqB3, fpB3)):
        L = axes(fp)[3]; tot = sum(w for _, w in seq); k = L / tot   # trames étirées au mètre près pour remplir la barre (surplus ≤ 10 %)
        seq[:] = [(a, w * k) for a, w in seq]
        print(' ', [a for a, _ in seq], 'longueur %s / trames %s (×%.2f)' % (f1(L), f1(tot), k))
    # parkings existants
    for p, n, k, lay in PK:
        s.append(poly(list(p.exterior.coords), fill='#dde3ee', stroke='#6b7b99', stroke_width=0.8, fill_opacity=0.85))
        c = p.centroid; s.append(txt((c.x, c.y + 1), 'P %d' % n, 10, col='#3d4b66'))
    ext, n_ext = p8_ext(fpB3)
    s.append(poly(list(ext.exterior.coords), fill='#ffd9a8', stroke='#e07b00', stroke_width=1.3, stroke_dasharray='5 3'))
    s.append(txt((ext.centroid.x, ext.centroid.y + 1), '+%d places' % n_ext, 11, w='bold', col='#c06000'))
    for seq, fp, nom, niv, ex in ((seqB1, fpB1, 'B1', 'R+1, R+2', ' (+0,6)'), (seqB2, fpB2, 'B2', 'R+1, R+2', ' (+3,4)'), (seqB3, fpB3, 'B3', 'rez + R+1, R+2', ' (+3,4)')):
        s += barre(fp, seq, niv, nom, ex)
    # comptes
    nB3rez = {'T2': 1, 'T1': 1}                 # rez de B3 : T2 001 gardé, T1 dans les 3,4 m ajoutés + compactage des locaux (à vérifier)
    T = compte([(seqB1, 2), (seqB2, 2), (seqB3, 2)])
    for k, v in nB3rez.items(): T[k] = T.get(k, 0) + v
    n = sum(T.values()); need = sum(PL_SIDR[k] * v for k, v in T.items())
    places = D.places + n_ext + 1               # +1 sous B2 (3,4 m de dalle en plus)
    shab = sum(SIDR[k] * v for k, v in T.items())
    pt = pleine_terre([ext]); lot = LOT.area
    mix = ' · '.join('%d %s' % (T.get(k, 0), k) for k in ('T1', 'T2', 'T3', 'T4'))
    pct = ' / '.join('%d' % round(100 * T.get(k, 0) / n) for k in ('T1', 'T2', 'T3', 'T4'))
    print('croquis 1 :', n, 'lgts', T, 'places', places, 'requises SIDR', need, 'PLU', n, 'pleine terre', round(pt), round(100 * pt / lot))
    droite = tableau(0, 0, [
        ('Proposition R+2 · barres optimisées', '', 'h'),
        ('B1 (40 m) : 6 + 6', '12 lgts (+2)'),
        ('B2 (34,7 m) : 5 + 5', '10 lgts (+2)'),
        ('B3 (31,4 m) : 2 + 4 + 4, en R+2', '10 lgts (+6)'),
        ('Total', '%d logements' % n, 'b'),
        ('Mixité', mix),
        ('Mixité en % (cible 5/40/40/15)', pct, 'ko'),
        ('SHAB (cibles SIDR)', '≈ %d m²' % shab),
        ('', ''),
        ('Stationnement', '', 'h'),
        ('Posées : 35 + %d (P8 prolongé) + 1 (B2)' % n_ext, '%d' % places, 'b'),
        ('Requises SIDR (2 dès le T3)', '%d → %s' % (need, ('manque %d' % (need - places)) if need > places else 'OK'), 'ko' if need > places else 'ok'),
        ('Requises PLU (1 par logement aidé)', '%d → OK' % n if places >= n else '%d' % n, 'ok'),
        ('', ''),
        ('Perméabilité', '', 'h'),
        ('Pleine terre', '%d m² (%d %%) ≥ 30 %%' % (round(pt), round(100 * pt / lot)), 'ok'),
    ])
    droite += legende(0, 300, [(COL['T1'], 'T1 (35 m²)'), (COL['T2'], 'T2 (54 m²)'), (COL['T3'], 'T3 (68 m²)'), (COL['T4'], 'T4 (81 m²)'), (COL['noyau'], 'noyau de B3'),
                               ('#ffd9a8', 'places ajoutées (rangée de P8 prolongée)')])
    droite.append('<text x="0" y="420" font-size="11" fill="#555">'
                  '<tspan x="0">Trames : cible SIDR / 8,06 m (SHAB par mètre de barre</tspan><tspan x="0" dy="15">mesurée sur B1), étirées pour remplir chaque barre.</tspan>'
                  '<tspan x="0" dy="15">Même découpage aux deux niveaux d’habitation.</tspan>'
                  '<tspan x="0" dy="15">Le rez de B3 (T1 en plus) suppose des locaux</tspan><tspan x="0" dy="15">vélos/poubelles compactés : à dessiner.</tspan>'
                  '<tspan x="0" dy="22" font-weight="bold" fill="#b03030">32 tient, mais avec peu de grands logements :</tspan>'
                  '<tspan x="0" dy="15" fill="#b03030">0 T4 et beaucoup de T1, et des places qui manquent</tspan><tspan x="0" dy="15" fill="#b03030">au ratio SIDR (OK au ratio PLU).</tspan></text>')
    return page('croquis-1-r2-barres-optimisees', 'Croquis 1 · R+2 à %d logements : barres optimisées' % n, 'B2 et B3 allongés jusqu’à leurs marges, typologies resserrées, B3 en R+2, rangée de P8 prolongée vers l’ouest · croquis du 04/11/2026', s, droite), n, T, places, need

# ════════════ croquis 2 : pistes de Mathias (04/11) — B2 épaissi à 13 m (plus de T4) + lame accolée à B3 sur P8 ════════════
def croquis2(nord_b2=1.0, sud_b2=0.6):
    s = fond()
    o2, u2, v2, L2, W2 = axes(BL['B2']['fp'])
    fpB1 = allonge(BL['B1']['fp'], est=0.6)
    fpB2 = rect(o2, u2, v2, 0, L2 + 3.4, -nord_b2, W2 + sud_b2)          # +v = vers le sud (côté B3)
    fpB3 = allonge(BL['B3']['fp'], ouest=3.4)
    B2p = Polygon(fpB2)
    # lame accolée au nu nord de B3, sur P8 : profondeur jusqu'à 12 m de B2 épaissi, longueur bornée par le lot hors R1
    o3, u3, v3, L3, W3 = axes(fpB3)
    dmax = 0
    for d in [x * 0.05 for x in range(1, 300)]:
        if Polygon(rect(o3, u3, v3, 0, L3, -d, 0)).distance(B2p) < 12.0: break
        dmax = d
    zone = ENV.difference(R1)
    s0, s1 = 0.0, L3                                                      # rogne les bouts hors lot / en R1
    while Polygon(rect(o3, u3, v3, s0, s1, -dmax, 0)).difference(zone).area > 0.5 and s1 - s0 > 6:
        a0 = Polygon(rect(o3, u3, v3, s0, s0 + 0.5, -dmax, 0)).difference(zone).area; a1 = Polygon(rect(o3, u3, v3, s1 - 0.5, s1, -dmax, 0)).difference(zone).area
        if a0 >= a1: s0 += 0.5
        else: s1 -= 0.5
    fpB4 = rect(o3, u3, v3, s0, s1, -dmax, 0); L4 = s1 - s0
    print('  B2 %.1f m (nord +%.1f, sud +%.1f) : B1 %.2f m, R1 %.1f m² ; lame B3\' %.2f × %.1f m, à %.2f m de B2' % (W2 + nord_b2 + sud_b2, nord_b2, sud_b2, B2p.distance(Polygon(fpB1)), B2p.intersection(R1).area, dmax, L4, Polygon(fpB4).distance(B2p)))
    # trames : SHAB par mètre proportionnelle à la profondeur habitable (barre de 11,4 m = 8,4 m habitables → 8,06 m²/m)
    def trames(prof_hab): k = PROF * prof_hab / 8.4; return {t: v / k for t, v in SIDR.items()}
    tB = TRAME; t2 = trames(8.4 + nord_b2 + sud_b2); t4 = trames(dmax - 1.5)       # lame : varangue 1,5 m comprise dans sa profondeur
    seqB1 = [('T1', tB['T1']), ('T3', tB['T3']), ('T3', tB['T3']), ('T3', tB['T3']), ('T3', tB['T3'])]          # comme rdc11 (familial)
    seqB2 = [('T4', t2['T4']), ('T2', t2['T2']), ('T3', t2['T3']), ('T2', t2['T2']), ('T4', t2['T4'])]
    seqB3 = [('T2', tB['T2']), ('T3', tB['T3']), ('noyau', 4.6), ('T2', tB['T2']), ('T1', tB['T1'])]
    seqB4 = [('T1', t4['T1']), ('T2', t4['T2']), ('T2', t4['T2'])]
    for seq, fp in ((seqB1, fpB1), (seqB2, fpB2), (seqB3, fpB3), (seqB4, fpB4)):
        L = axes(fp)[3]; tot = sum(w for _, w in seq); k = L / tot
        seq[:] = [(a, w * k) for a, w in seq]
        print('   ', [a for a, _ in seq], 'longueur %s / trames %s (×%.2f)' % (f1(L), f1(tot), k))
    for p, n, k, lay in PK:
        s.append(poly(list(p.exterior.coords), fill='#dde3ee', stroke='#6b7b99', stroke_width=0.8, fill_opacity=0.85))
        c = p.centroid; s.append(txt((c.x, c.y + 1), 'P %d' % n, 10, col='#3d4b66'))
    # 12 m autour de B2 épaissi (tireté)
    s.append(poly(list(B2p.buffer(12, join_style=2).exterior.coords), fill='none', stroke='#8a8a8a', stroke_width=0.8, stroke_dasharray='2 3'))
    s += barre(fpB1, seqB1, 'R+1, R+2', 'B1', ' (+0,6)')
    s += barre(fpB2, seqB2, 'R+1, R+2', 'B2', ' · prof. %s m' % f1(W2 + nord_b2 + sud_b2))
    s += barre(fpB3, seqB3, 'rez + R+1, R+2', 'B3', ' (+3,4)', sud=True)
    # lame B3' : dessinée en transparence (sur pilotis au-dessus de P8)
    o4, u4, v4, _, W4 = axes(fpB4); x = 0
    for t, w in seqB4:
        s.append(poly(rect(o4, u4, v4, x, x + w, 0, W4), fill=COL[t], stroke='#555', stroke_width=0.6, fill_opacity=0.75)); c = rect(o4, u4, v4, x + w / 2, 0, W4 / 2, 0)[0]
        s.append(txt((c[0], c[1] + 1.2), t, 10, rot=ROT)); x += w
    s.append(poly(fpB4, fill='none', stroke='#111', stroke_width=1.8, stroke_dasharray='6 3'))
    c = rect(o4, u4, v4, L4 * 0.62, 0, -3.4, 0)[0]
    s.append(txt(c, '<tspan font-weight="bold">B3’</tspan> · R+1, R+2 sur P8 · %s × %s m, accolé à B3' % (f1(L4), f1(dmax)), 11, rot=ROT))
    # cotes 12 m
    from shapely.ops import nearest_points
    for A, Bq in ((Polygon(fpB1), B2p), (B2p, Polygon(fpB4))):
        q1, q2 = nearest_points(A, Bq)
        s.append(line((q1.x, q1.y), (q2.x, q2.y), stroke='#e07b00', stroke_width=1.3, marker_end='url(#fl)'))
        s.append(txt(((q1.x + q2.x) / 2 + 1.5, (q1.y + q2.y) / 2), '%s m' % f1(A.distance(Bq)), 11, anchor='start', w='bold', col='#c06000'))
    nB3rez = {'T2': 1, 'T1': 1}
    T = compte([(seqB1, 2), (seqB2, 2), (seqB3, 2), (seqB4, 2)])
    for k, v in nB3rez.items(): T[k] = T.get(k, 0) + v
    n = sum(T.values()); need = sum(PL_SIDR[k] * v for k, v in T.items())
    places = D.places + 1
    nb = lambda seq, niv, extra=0: sum(1 for t, _ in seq if t in SIDR) * niv + extra
    pt = pleine_terre([B2p, Polygon(fpB3)]); lot = LOT.area
    mix = ' · '.join('%d %s' % (T.get(k, 0), k) for k in ('T1', 'T2', 'T3', 'T4'))
    pct = ' / '.join('%d' % round(100 * T.get(k, 0) / n) for k in ('T1', 'T2', 'T3', 'T4'))
    print('croquis 2 :', n, 'lgts', T, 'places', places, 'requises SIDR', need, 'pleine terre', round(pt), round(100 * pt / lot))
    droite = tableau(0, 0, [
        ('Pistes du 04/11 · B2 à 13 m + B3’ sur P8', '', 'h'),
        ('B1 (40 m), mixité rdc11 : 5 + 5', '%d lgts' % nb(seqB1, 2)),
        ('B2 %s × %s m : 5 + 5' % (f1(L2 + 3.4), f1(W2 + nord_b2 + sud_b2)), '%d lgts (4 T4)' % nb(seqB2, 2)),
        ('B3 (31,4 m) R+2 : 2 + 4 + 4', '%d lgts' % nb(seqB3, 2, 2)),
        ('B3’ accolé, %s m de prof. : 3 + 3' % f1(dmax), '%d lgts' % nb(seqB4, 2)),
        ('Total', '%d logements' % n, 'b'),
        ('Mixité', mix),
        ('Mixité en % (cible 5/40/40/15)', pct),
        ('', ''),
        ('Stationnement', '', 'h'),
        ('Posées : 35 + 1 (B2) ; P8 sous B3’', '%d' % places, 'b'),
        ('Requises SIDR (2 dès le T3)', '%d → manque %d' % (need, need - places) if need > places else '%d → OK' % need, 'ko' if need > places else 'ok'),
        ('Requises PLU (1 par logement aidé)', '%d → %s' % (n, 'OK' if places >= n else 'manque %d' % (n - places)), 'ok' if places >= n else 'ko'),
        ('Prolonger P8 à l’ouest (croquis 1)', '+%d possibles' % p8_ext(fpB3)[1]),
        ('', ''),
        ('Perméabilité', '', 'h'),
        ('Pleine terre (hors places ajoutées)', '%d m² (%d %%)' % (round(pt), round(100 * pt / lot)), 'ok'),
    ])
    droite += legende(0, 318, [(COL['T1'], 'T1 (35 m²)'), (COL['T2'], 'T2 (54 m²)'), (COL['T3'], 'T3 (68 m²)'), (COL['T4'], 'T4 (81 m²)'), (COL['noyau'], 'noyau de B3')])
    droite.append('<text x="0" y="418" font-size="11" fill="#555">'
                  '<tspan x="0">B2 : +%s m côté cour (cour B1–B2 ramenée à 12 m),</tspan><tspan x="0" dy="15">+%s m côté sud ; 15 m impossible (R1 et cour &lt; 12 m).</tspan>' % (f1(nord_b2), f1(sud_b2)) +
                  '<tspan x="0" dy="15">Plus profond = trames plus étroites : 2 T4 par niveau.</tspan>'
                  '<tspan x="0" dy="15">B3’ : à 1,4 m de B3, il ne tient les 12 m de B2 qu’accolé</tspan><tspan x="0" dy="15">à B3 (même bâtiment) : coursive de B3 partagée,</tspan>'
                  '<tspan x="0" dy="15">logements mono-orientés nord, sur pilotis au-dessus de P8.</tspan>'
                  '<tspan x="0" dy="22" font-weight="bold" fill="#b03030">À trancher : coursive de B3 entre deux façades</tspan><tspan x="0" dy="15" fill="#b03030">(lumière, vis-à-vis, sécurité incendie), lecture</tspan><tspan x="0" dy="15" fill="#b03030">« contigu » de l’art. 2.1.4, places au ratio SIDR.</tspan></text>')
    return page('croquis-2-b2-13m-b3prime', 'Croquis 2 · R+2 à %d logements : B2 épaissi + lame accolée à B3' % n, 'Pistes de Mathias (04/11) : B2 à %s m avec plus de T4, immeuble en face de B3 sur la poche P8 · croquis du 04/11/2026' % f1(W2 + nord_b2 + sud_b2), s, droite), n, T, places, need

if __name__ == '__main__':
    print(croquis0())
    print(croquis1())
    print(croquis2())
