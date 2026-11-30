# lotissement_planche.py — planche A3 « Scénario 4 · Lotissement dense » au graphisme du rapport v7 (cartouche mgA. / SIDR)
# Lit la géométrie de lotissement.py (maisons, plots sur parking, stationnement, boucle) et dessine : jardins privés, jardin R1,
# boucle partagée, poches plantées, accès, plots (étages en débord, escalier), programme et coupe de principe d'un plot.
# Usage : GC_PLANCHE=… python -X utf8 src/lotissement_planche.py → report/lotissement/planche-lotissement.html (+ PDF via src/pdf_v7.mjs)
import sys, os, math, json, html
sys.path.insert(0, os.path.dirname(__file__))
import lotissement as L
from lotissement import D, lot, r1, rect
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

OUT = L.OUT
X0, Z0, WX, WZ = -38, -84, 95, 100
COL = dict(T1='#f7d9a6', T2='#cfe1f6', T3='#f4c6c0', T4='#d9ccf0')

def pth(g, **kw):
    out = []
    for pg in getattr(g, 'geoms', [g]):
        if pg.is_empty or pg.geom_type != 'Polygon': continue
        for ring in [pg.exterior] + list(pg.interiors): out.append('M' + ' L'.join('%.2f %.2f' % (x, z) for x, z in ring.coords) + ' Z')
    return '<path d="%s" %s/>' % (' '.join(out), ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items())) if out else ''
def ln(a, b, **kw): return '<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" %s/>' % (a[0], a[1], b[0], b[1], ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items()))
def txt(x, z, s, size=1.4, rot=None, **kw):
    a = ' transform="rotate(%.1f %.2f %.2f)"' % (rot, x, z) if rot is not None else ''
    return '<text x="%.2f" y="%.2f" font-size="%.2f" text-anchor="middle" dominant-baseline="middle"%s %s>%s</text>' % (x, z, size, a, ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items()), s)
def lisible(ang):
    while ang > 90: ang -= 180
    while ang < -90: ang += 180
    return ang

u, n, a0 = L.REP
AZ = lisible(math.degrees(math.atan2(u[1], u[0])))

ACCES = L.ACCES
entree = L.RB(L.SM - 3, -2, 6.0, 10.5)

def plan():
    o = []
    for r in D.Q['roads']: o.append(pth(LineString(r['pts']).buffer(r['w'] / 2), fill='#e9e9e9'))
    for b in D.Q['blds']:
        try: o.append(pth(Polygon(b['fp']), fill='#eceae4', stroke='#b5b2a8', stroke_width=0.1))
        except Exception: pass
    o.append(pth(lot, fill='#f4f8ee', stroke='none'))
    # jardin R1
    o.append(pth(r1.intersection(lot), fill='#d3e8c6', stroke='none'))
    for t in D.Q['trees']:
        if t.get('felled') or not r1.intersection(lot).buffer(1).contains(Point(t['x'], t['z'])): continue
        o.append('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="#a9cf94" fill-opacity="0.8" stroke="#6f9e5b" stroke-width="0.1"/>' % (t['x'], t['z'], (t.get('r') or 2.5) * 0.8))
    # jardins privés (arrière des maisons, jusqu'à la limite ou la rive R1)
    for m in L.M:
        c = list(m['poly'].exterior.coords); J = m['J']
        g = Polygon([c[0], c[1], (c[1][0] - m['n'][0] * J, c[1][1] - m['n'][1] * J), (c[0][0] - m['n'][0] * J, c[0][1] - m['n'][1] * J)]).intersection(lot).difference(L.R1M)
        o.append(pth(g, fill='#e3f0d6', stroke='#9cbf8a', stroke_width=0.12))
    # boucle partagée et stationnement
    o.append(pth(L.CHEMINS, fill='#eee3cd', stroke='#cdbb98', stroke_width=0.12))
    o.append(pth(L.ALLEES, fill='#d8d8d8')); o.append(pth(ACCES, fill='#d8d8d8'))
    for g in L.PLACES: o.append(pth(g, fill='#ffffff', stroke='#8a96b0', stroke_width=0.1))
    for c in L.ARBRES_P: o.append('<circle cx="%.2f" cy="%.2f" r="1.7" fill="#7fb56a" stroke="#4f8a3c" stroke-width="0.12"/>' % (c.x, c.y))
    # maisons
    for i, m in enumerate(L.M):
        o.append(pth(m['poly'], fill=COL[m['t']], stroke='#222', stroke_width=0.25))
        ce = m['poly'].centroid; ang = lisible(math.degrees(math.atan2(m['n'][1], m['n'][0])))
        o.append(txt(ce.x, ce.y, m['t'], 1.25, rot=ang, font_weight='bold'))
        o.append('<circle cx="%.2f" cy="%.2f" r="0.35" fill="#d0021b"/>' % m['porte'])
    # plots sur parking : rez (poteaux), étages en débord, escalier
    for p in L.PLOTS:
        o.append(pth(p['poly'], fill=COL[max(p['prog'], key=lambda t: t)], fill_opacity=0.72, stroke='#5b2c83', stroke_width=0.3, stroke_dasharray='1 0.5'))
        o.append(pth(p['parc'], fill='none', stroke='#5b2c83', stroke_width=0.12))
        e = p['escalier']; o.append(pth(e, fill='#fff', stroke='#222', stroke_width=0.2))
        c = list(e.exterior.coords)
        for k in range(1, 9):
            f_ = k / 9; q1 = (c[0][0] + (c[3][0] - c[0][0]) * f_, c[0][1] + (c[3][1] - c[0][1]) * f_); q2 = (c[1][0] + (c[2][0] - c[1][0]) * f_, c[1][1] + (c[2][1] - c[1][1]) * f_)
            o.append(ln(q1, q2, stroke='#777', stroke_width=0.06))
        ce = p['poly'].centroid
        o.append(txt(ce.x, ce.y - 1.4, 'PLOT', 1.3, rot=lisible(AZ + 90), font_weight='bold', fill='#3b1c5a'))
        o.append(txt(ce.x, ce.y + 0.4, 'N1 ' + p['n1'], 0.95, rot=lisible(AZ + 90), fill='#3b1c5a'))
        o.append(txt(ce.x, ce.y + 1.8, 'N2 ' + p['n2'].replace(' (combles)', '+C'), 0.95, rot=lisible(AZ + 90), fill='#3b1c5a'))
    o.append(pth(lot, fill='none', stroke='#d0021b', stroke_width=0.4, stroke_dasharray='2.4 0.8 0.5 0.8'))
    # étiquettes
    rc = r1.intersection(lot).buffer(-0.5)
    big = max(getattr(rc, 'geoms', [rc]), key=lambda g: g.area).centroid
    o.append(txt(big.x, big.y, 'JARDIN COMMUN · zone R1 du PPRN', 1.5, rot=lisible(AZ + 90 - 37), font_weight='bold', fill='#2e6b1f'))
    ec = entree.centroid
    o.append('<polygon points="%.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="#d0021b"/>' % (ec.x - n[0] * 4 - u[0] * 1.4, ec.y - n[1] * 4 - u[1] * 1.4, ec.x - n[0] * 4 + u[0] * 1.4, ec.y - n[1] * 4 + u[1] * 1.4, ec.x - n[0] * 1.5, ec.y - n[1] * 1.5))
    o.append(txt(ec.x - n[0] * 7.5, ec.y - n[1] * 7.5, 'accès véhicules', 1.2, rot=AZ, fill='#d0021b', font_weight='bold'))
    o.append(txt(57, 2, 'Chemin Grand Canal', 2.0, rot=-62, fill='#333', font_weight='bold'))
    o.append('<g transform="translate(%.1f %.1f)"><polygon points="0,-4 1.4,1.6 0,0.6 -1.4,1.6" fill="#111"/><text x="0" y="-5" font-size="2" text-anchor="middle">N</text></g>' % (X0 + 5, Z0 + 7))
    o.append('<g transform="translate(%.1f %.1f)"><rect width="10" height="0.8" fill="#111"/><rect x="10" width="10" height="0.8" fill="#fff" stroke="#111" stroke-width="0.15"/><text x="0" y="3.2" font-size="1.6">0</text><text x="10" y="3.2" font-size="1.6" text-anchor="middle">10</text><text x="20" y="3.2" font-size="1.6" text-anchor="middle">20 m</text></g>' % (X0 + 4, Z0 + WZ - 6))
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="%d %d %d %d" width="%.1fmm" height="%.1fmm" font-family="Arial">%s</svg>' % (X0, Z0, WX, WZ, WX * 1000 / 400, WZ * 1000 / 400, ''.join(o))

def coupe_plot():
    """coupe de principe d'un plot sur parking (perpendiculaire à la rue), 1/200"""
    o = []; s = lambda v, z: (v, 12.5 - z)
    def r_(v0, z0, w, h, **kw): x, y = s(v0, z0 + h); return '<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" %s/>' % (x, y, w, h, ' '.join('%s="%s"' % (k.replace('_', '-'), vv) for k, vv in kw.items()))
    o.append(r_(-2, -0.6, 28, 0.6, fill='#e6dccb'))                                   # sol
    o.append(r_(-2, 0, 3.5, 0.15, fill='#c0392b', fill_opacity=0.4))                  # liseré R1 / haie
    for v0, w, lab in ((3.5, 5, 'place'), (8.5, 6, 'allée'), (14.5, 5, 'place')):
        o.append(r_(v0, 0, w, 0.05, fill='#999')); x, y = s(v0 + w / 2, 0.9); o.append('<text x="%.2f" y="%.2f" font-size="0.6" text-anchor="middle" fill="#555">%s</text>' % (x, y, lab))
    H = [2.6, 2.8, 2.8]; z = 0
    for k, h in enumerate(H):
        if k: o.append(r_(9.9 - 1.4, z, 12.5 - 0.0, h, fill='#f7f7f4', stroke='#222', stroke_width=0.06))
        o.append(r_(8.5, z + h - 0.25, 12.5, 0.25, fill='#444')); z += h
    o.append('<polygon points="%.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="#e2e2dc" stroke="#222" stroke-width="0.06"/>' % (*s(8.3, z), *s(14.75, z + 2.2), *s(21.2, z)))
    for vv in (8.7, 14.5, 19.3): o.append(r_(vv, 0, 0.3, H[0] - 0.25, fill='#555'))
    for k, lab in ((1, 'niveau 1 · logements traversants'), (2, 'niveau 2 · logements traversants')):
        x, y = s(14.7, H[0] + (k - 1) * 2.8 + 1.3); o.append('<text x="%.2f" y="%.2f" font-size="0.62" text-anchor="middle">%s</text>' % (x, y, lab))
    x, y = s(14.0, 1.6); o.append('<text x="%.2f" y="%.2f" font-size="0.62" text-anchor="middle" fill="#5b2c83">stationnement couvert < 100 m²</text>' % (x, y))
    x, y = s(22.2, H[0] + 3.6); o.append('<text x="%.2f" y="%.2f" font-size="0.5" text-anchor="start" fill="#555">coursive</text>' % (x, y))
    x, y = s(22.2, H[0] + 3.0); o.append('<text x="%.2f" y="%.2f" font-size="0.5" text-anchor="start" fill="#555">en débord</text>' % (x, y))
    x, y = s(9.0, H[0] + 3.6); o.append('<text x="%.2f" y="%.2f" font-size="0.5" text-anchor="middle" fill="#555">varangue</text>' % (x, y))
    x, y = s(0.5, 0.9); o.append('<text x="%.2f" y="%.2f" font-size="0.6" fill="#555">rue</text>' % (x, y))
    x, y = s(24.5, 0.9); o.append('<text x="%.2f" y="%.2f" font-size="0.6" fill="#555" text-anchor="end">cœur</text>' % (x, y))
    for hh, lab in ((9.0, 'égout max. 9,00 m'), (12.0, 'faîtage max. 12,00 m')):
        y = 12.5 - hh; o.append('<line x1="-2" y1="%.2f" x2="26" y2="%.2f" stroke="#d0021b" stroke-width="0.05" stroke-dasharray="0.4 0.3"/><text x="25.8" y="%.2f" font-size="0.55" fill="#d0021b" text-anchor="end">%s</text>' % (y, y, y - 0.2, lab))
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2 0 28 13.3" width="%.1fmm" height="%.1fmm" font-family="Arial">%s</svg>' % (28 * 1000 / 200, 13.3 * 1000 / 200, ''.join(o))

CH = L.CH; lg = CH['typologies']; nlog = CH['logements']
SH = dict(T1=35, T2=54, T3=68, T4=81)
rows = ''.join('<tr><td>%s</td><td>%d</td><td>%d %%</td><td>%d m²</td><td>%d</td></tr>' % (t, v, round(100 * v / nlog), SH[t] * v, L.REQ[t] * v) for t, v in lg.items() if v)
plots_txt = ' · '.join(p['compo'].replace(' (combles)', '') for p in L.PLOTS)
CSS = open(os.path.join(os.path.dirname(__file__), 'build_report_v7.py'), encoding='utf-8').read().split("CSS = '''")[1].split("'''")[0]
corps = '''<div class="fig" style="left:0;top:0">%s</div>
<div class="fig" style="left:250mm;top:2mm;width:134mm">
<h2>Scénario 4 · Lotissement dense</h2>
<ul>
<li>Maisons R+1 en bande, trames étroites de 3,40 m (T2), 3,80 m (T3) et 4,60 m (T4), adossées aux limites et au jardin R1 ; chaque maison a son jardin à l'arrière.</li>
<li>Des cheminements piétons desservent les portes et longent le jardin de la zone R1 jusqu'au chemin ; une cour au nord, une cour au sud.</li>
<li>Le stationnement, commun et non attribué, borde le chemin Grand Canal en poches plantées de cinq places.</li>
<li>Des plots R+1 / R+2 (combles habitables) enjambent le stationnement : étages en débord sur les plantations, escalier extérieur, moins de 100 m² de stationnement couvert chacun, séparés par un emplacement à ciel ouvert.</li>
</ul>
<table class="t" style="margin-top:3mm"><tr><th>Typologie</th><th>Nombre</th><th>Part</th><th>SHAB</th><th>Places</th></tr>%s
<tr class="tot"><td>Total</td><td>%d</td><td></td><td>%d m²</td><td>%d</td></tr></table>
<p class="chiffres" style="margin-top:3mm;font-size:9.5pt"><b>Maisons</b>%d<br><b>Plots sur parking</b>%s<br><b>Places</b>%d pour %d requises<br><b>Pleine terre</b>%d %% du terrain</p>
<h3>Coupe de principe d'un plot</h3>%s
<div class="leg" style="margin-top:2mm"><div><span style="background:#cfe1f6"></span>T2</div><div><span style="background:#f4c6c0"></span>T3</div><div><span style="background:#d9ccf0"></span>T4</div><div><span style="background:#f7d9a6"></span>T1</div>
<div><span style="background:#e3f0d6"></span>Jardin privé</div><div><span style="background:#d3e8c6"></span>Jardin commun (R1)</div><div><span style="background:#eee3cd"></span>Cheminement piéton</div><div><span style="background:#fff;border-color:#5b2c83;border-style:dashed"></span>Plot sur parking</div></div>
</div>''' % (plan(), rows, nlog, CH['shab'], CH['places_requises'], CH['maisons'], plots_txt, CH['places'], CH['places_requises'], round(CH['pleine_terre_pct']), coupe_plot())
cart = ('<div class="cadre"></div><div class="cart"><div class="logo"><div class="mgt">Mathias Giraud Architecture</div><div class="mga">mgA.</div></div>'
        '<div class="etude">FAISABILITE GRAND CANAL<br>CHEMIN GRAND CANAL - SAINT-ANDRÉ - AX 255-256</div><div class="titre">Scénario 4 · Lotissement dense<div class="ech">ECHELLE 1/400</div></div>'
        '<div class="date">NOVEMBRE 2026</div><div class="num">A.L</div><div class="sidr"><img src="../v7/img/sidr.png"></div></div>')
f = os.path.join(OUT, 'planche-lotissement.html')
open(f, 'w', encoding='utf-8').write('<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Grand Canal · lotissement dense</title><style>%s</style></head><body><div class="page"><div class="zone">%s</div>%s</div></body></html>' % (CSS, corps, cart))
print(f)
