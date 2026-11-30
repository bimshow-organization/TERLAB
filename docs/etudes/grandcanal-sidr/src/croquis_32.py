# croquis_32.py — croquis SVG simple : comment passer de 22 à 32 logements en R+2 sur Grand Canal (planche rapport5 = v5).
# Usage : GC_PLANCHE=.../grandcanal-v47r-rapport5 python -I -X utf8 src/croquis_32.py  → report/croquis-32/croquis-R2-32.svg (+ .json)
import sys, os, math, json
sys.path.insert(0, os.path.dirname(__file__))
import gc_data as D
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union

OUT = os.path.join(D.ETU, 'report', 'croquis-32'); os.makedirs(OUT, exist_ok=True)
lot = Polygon(D.LOT); env = Polygon(D.ENV); r1 = Polygon(D.Q['exclusions'][0]['poly']).buffer(0)
blocks = {b['name'][-2:]: b for b in D.BLOCKS}

def ext(b, dL, side):
    """allonge le rectangle b de dL m à l'extrémité `side` (+1 = bout dans le sens fp[0]→fp[1], -1 = l'autre bout)"""
    fp = b['fp']
    ux, uz = (fp[1][0] - fp[0][0]), (fp[1][1] - fp[0][1]); L = math.hypot(ux, uz); ux, uz = ux / L, uz / L
    if side < 0: ux, uz = -ux, -uz
    pts = sorted(fp, key=lambda p: p[0] * ux + p[1] * uz)[2:]
    return Polygon([pts[0], pts[1], (pts[1][0] + ux * dL, pts[1][1] + uz * dL), (pts[0][0] + ux * dL, pts[0][1] + uz * dL)]).buffer(0)

# ── proposition ──
B1, B2, B3 = (Polygon(blocks[k]['fp']) for k in ('B1', 'B2', 'B3'))
E2 = ext(blocks['B2'], 3.4, +1)        # B2 31,3 → 34,7 m vers l'est (marge libre 3,4 m)
E3 = ext(blocks['B3'], 3.4, -1)        # B3 28 → 31,4 m vers l'ouest (marge libre 3,4 m)
B2n, B3n = B2.union(E2), B3.union(E3)
chk = dict(B2n_B3n=round(B2n.distance(B3n), 1), B1_B2n=round(B1.distance(B2n), 1), E2_hors_env=round(E2.difference(env).area, 1), E3_hors_env=round(E3.difference(env).area, 1),
           E2_R1=round(E2.intersection(r1).area, 1), E3_R1=round(E3.intersection(r1).area, 1))
prog = {  # logements par niveau (trames houseg T1 5 / T2 7 / T3 8,5 / T4 10 m)
    'B1': dict(len=39.4, niv=['RDC parking', '2 T1 + 3 T2 + 1 T3 (39,5 m)', 'idem'], n=12),
    'B2': dict(len=34.7, niv=['RDC parking', '1 T1 + 3 T2 + 1 T3 (34,5 m)', 'idem'], n=10),
    'B3': dict(len=31.4, niv=['2 T2 + hall', '2 T2 + 2 T3 (31 m)', 'idem'], n=10)}
typ = dict(T1=6, T2=18, T3=8, T4=0); n = sum(typ.values()); besoin = typ['T1'] + typ['T2'] + 2 * (typ['T3'] + typ['T4'])
vo = {v['id']: LineString(v['pts']) for v in D.Q['voiesLot']}
cand = [('a', 'sous B2 allongé', 2, E2),
        ('b', 'créneau le long de la voie M', 4, vo['op114'].buffer(2.5, cap_style=2).difference(vo['op114'].buffer(0.1)).difference(B2n.buffer(1)).difference(B3n.buffer(1)).intersection(env)),
        ('c', 'poche de B3 étendue', 4, Polygon([[20.7, -47.5], [31.5, -47.5], [31.5, -34.9], [20.7, -34.9]]).intersection(env.difference(r1)).difference(B2n.buffer(6)))]
places_new = sum(c[2] for c in cand)
voies = unary_union([LineString(v['pts']).buffer(v['w'] / 2, cap_style=2) for v in D.Q['voiesLot']])
parks = unary_union([Polygon(p['poly']) for p in D.V['parks']])
imp0 = unary_union([B1, B2, B3, voies, parks]).intersection(lot); imp1 = unary_union([B1, B2n, B3n, voies, parks] + [c[3] for c in cand]).intersection(lot)
pt0, pt1 = 100 * (1 - imp0.area / lot.area), 100 * (1 - imp1.area / lot.area)

# ── SVG ──
S = 7.0; x0, z0 = -36, -82; W, H = 92, 97
X = lambda x: (x - x0) * S; Y = lambda z: (z - z0) * S
PW = 440; w, h = int(W * S + PW), int(H * S)
def attrs(kw): return ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items())
def path(g, **kw):
    out = []
    for pg in getattr(g, 'geoms', [g]):
        if pg.is_empty or pg.geom_type != 'Polygon': continue
        for ring in [pg.exterior] + list(pg.interiors):
            out.append('M' + ' L'.join('%.1f %.1f' % (X(x), Y(z)) for x, z in ring.coords) + ' Z')
    return '<path d="%s" %s/>' % (' '.join(out), attrs(kw))
def txt(x, y, s, size=11, **kw): return '<text x="%.1f" y="%.1f" font-size="%s" %s>%s</text>' % (x, y, size, attrs(kw), s)
def lab(g, s, size=11, dy=4, **kw): c = g.centroid; return txt(X(c.x), Y(c.y) + dy, s, size, text_anchor='middle', **kw)

o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="Segoe UI, Arial" fill="#222">' % (w, h),
     '<defs><pattern id="hR1" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="#c0392b" stroke-width="1.2"/></pattern>'
     '<pattern id="hNew" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><line x1="0" y1="0" x2="0" y2="5" stroke="#e67e22" stroke-width="1.6"/></pattern></defs>',
     '<rect width="%d" height="%d" fill="#fff"/>' % (w, h)]
for r in D.Q['roads']: o.append(path(LineString(r['pts']).buffer(r['w'] / 2), fill='#e8e8e8', stroke='none'))
o.append(path(lot, fill='#f7f5ee', stroke='#333', stroke_width=1.5))
o.append(path(env, fill='none', stroke='#888', stroke_width=0.8, stroke_dasharray='4 3'))
o.append(path(r1.intersection(lot), fill='url(#hR1)', stroke='#c0392b', stroke_width=0.8))
o.append(path(voies.intersection(lot), fill='#d9d9d9', stroke='none'))
for p in D.V['parks']:
    for st in p.get('stalls') or []: o.append(path(Polygon(st['ring']), fill='#c9d4ea' if st.get('pmr') else '#dde3ee', stroke='#8a96b0', stroke_width=0.5))
for _, _, _, g in cand: o.append(path(g, fill='#b9e0b0', stroke='#2e8b57', stroke_width=0.8, stroke_dasharray='3 2'))
for g in (B1, B2, B3): o.append(path(g, fill='#bfbfbf', stroke='#333', stroke_width=1.2))
for g in (E2, E3): o.append(path(g, fill='url(#hNew)', stroke='#e67e22', stroke_width=1.4))
o.append(lab(B1, 'B1 · R+2 · 39,4 m', 12, font_weight='bold')); o.append(lab(B1, '12 lgts (v5 : 10) · rez parking', 10, 18))
o.append(lab(B2n, 'B2 · R+2 · 34,7 m', 12, font_weight='bold')); o.append(lab(B2n, '10 lgts (v5 : 8) · rez parking', 10, 18))
o.append(lab(B3n, 'B3 · R+1 → R+2 · 31,4 m', 12, font_weight='bold')); o.append(lab(B3n, '10 lgts (v5 : 4)', 10, 18))
for cid, nom, k, g in cand: o.append(lab(g, '%s +%d' % (cid, k), 10, fill='#1e5e34', font_weight='bold'))
o.append(txt(X(56), Y(30), 'Chemin Grand Canal', 10, fill='#666', transform='rotate(-45 %.1f %.1f)' % (X(56), Y(30))))
o.append(txt(X(32), Y(-62), 'PPRN R1', 10, fill='#c0392b'))
o.append(txt(X(-10), Y(-32), 'cour 13 m', 10, fill='#555', text_anchor='middle'))
o.append('<g transform="translate(%d,%d)"><polygon points="0,-14 5,6 0,2 -5,6" fill="#333"/><text x="0" y="-18" font-size="10" text-anchor="middle">N</text></g>' % (X(-28), Y(-72)))
o.append('<g transform="translate(%d,%d)"><rect width="%d" height="4" fill="#333"/><text x="0" y="16" font-size="10">0</text><text x="%d" y="16" font-size="10" text-anchor="end">20 m</text></g>' % (X(-30), Y(8), 20 * S, 20 * S))
px = W * S + 16; y = 28
def P(s, size=11, dy=16, **kw):
    global y; o.append(txt(px, y, s, size, **kw)); y += dy
P('Grand Canal · R+2 · objectif 32 logements', 15, 24, font_weight='bold')
P('Croquis sur le plan v5 (22 logements, 35 places). Gris : v5. Orange hachuré : allongements.', 9, 13); P('Vert : places à trouver. Rouge hachuré : PPRN R1. Pointillé : retraits de 3 m.', 9, 16)
y += 4; P('Trois leviers', 12, 18, font_weight='bold')
P('1. B1 (39,4 m, max PLU 40 m) : trames plus petites à chaque niveau', 10.5, 14); P('    1 T1 + 4 T3 (39 m)  →  2 T1 + 3 T2 + 1 T3 (39,5 m) : 5 → 6 / niveau, +2', 10, 15)
P('2. B2 allongé de 3,4 m vers l’est (marge libre avant le retrait)', 10.5, 14); P('    3 T2 + 1 T4 (31 m)  →  1 T1 + 3 T2 + 1 T3 (34,5 m) : 4 → 5 / niveau, +2', 10, 15)
P('3. B3 : + 3,4 m vers l’ouest et un niveau de plus (R+2, 9 m à l’égout OK)', 10.5, 14); P('    rez 2 T2 + hall ; R+1 et R+2 : 2 T2 + 2 T3 (31 m) : 4 → 10, +6', 10, 15)
y += 4; P('Bilan', 12, 18, font_weight='bold')
P('Logements : 22 → %d   (B1 12 · B2 10 · B3 10)' % n, 11, 15)
P('Typologies : %d T1 · %d T2 · %d T3 · %d T4  (%d / %d / %d / %d %%)' % (typ['T1'], typ['T2'], typ['T3'], typ['T4'], *[round(100 * v / n) for v in typ.values()]), 10.5, 14)
P('    cible SIDR 5/40/40/15 : écart assumé ; 2 T2 à la place de 1 T3 + 1 T1 = même longueur', 9.5, 14)
P('Places (1 par T1-T2, 2 dès le T3) : 33 → %d requises ; 35 posées au v5 ; manque %d' % (besoin, besoin - 35), 10.5, 14)
P('Places candidates : a +2 sous B2 · b +4 en créneau voie M · c +4 poche B3 = %d' % (35 + places_new), 10.5, 14)
P('Pleine terre : %.0f %% → %.0f %% (minimum 30 %%)' % (pt0, pt1), 10.5, 14)
P('Distances : B1-B2 %.1f m · B2-B3 %.1f m (12 m requis) · hors retraits : 0 m²' % (chk['B1_B2n'], chk['B2n_B3n']), 10, 14)
y += 4; P('Si on garde plus de T3 (ex. 4 T1 / 14 T2 / 12 T3 / 2 T4 = 32)', 11, 16, font_weight='bold')
P('    46 places requises : il faudrait 11 places de plus, soit le rez de B3 en parking', 10, 14); P('    (−2 T2 au rez → 30 lgts) ou une rangée de plus dans la cour. À trancher.', 10, 15)
y += 4; P('Points de vigilance', 12, 18, font_weight='bold')
for s in ('B3 à 31,4 m en R+2 : 4 lgts par niveau, un noyau (porte ≤ 25 m) ; sas et murs CF au rez',
          'B1 à 6 lgts par niveau avec un noyau + secours : distances aux portes ≤ 25 m à revérifier',
          'B3 allongé vers l’ouest : poche de B3 et portail 3 restent desservis (voie P)',
          'PPRN B3 : plancher du rez de B3 au-dessus de la cote de référence (déjà le cas au v5)',
          'Calcul de trames, pas un plan : le moteur BVE recompose ensuite (sonde, plan RDC)'):
    P('• ' + s, 9.5, 13)
o.append('</svg>')
svg = os.path.join(OUT, 'croquis-R2-32.svg'); open(svg, 'w', encoding='utf-8').write('\n'.join(o))
json.dump(dict(check=chk, prog=prog, typ=typ, n=n, besoin=besoin, places=35 + places_new, pleine_terre=[round(pt0, 1), round(pt1, 1)]), open(os.path.join(OUT, 'croquis-R2-32.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(svg, chk, 'n', n, 'besoin', besoin, 'pt', round(pt0), round(pt1))
