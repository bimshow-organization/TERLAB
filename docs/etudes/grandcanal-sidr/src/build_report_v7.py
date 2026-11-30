# build_report_v7.py — Grand Canal (SIDR) · étude de capacité · rapport v7 (30/11/2026), A3 paysage, graphisme des faisabilités mgA / SIDR
# (Jardins de Gino 09/2025, BI118 06/2024 : cadre fin, cartouche bas mgA. | étude + adresse | titre de feuille | A.n | SIDR).
# Contenu : Situation · Le site (plan topo LiDAR) · Cadre réglementaire · Scénario 1 (trois barres, un ascenseur par bâtiment) ·
#           Scénario 2 (patio sur dalle) · Scénario 3 (capacité maximale au gabarit PLU : R+2 + combles) · Synthèse.
# Usage : GC_PLANCHE=C:/GITHUB/code-runner/docs/bve-pro/planches/grandcanal-v47r-rapport5 python -X utf8 src/build_report_v7.py
#         → report/v7/rapport-v7.html puis report/rapport-grandcanal-v7.pdf (Playwright, src/pdf_v7.mjs)
import sys, os, math, json, html
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import plans_n0_n1 as P
from plans_n0_n1 import D, lot, env, r1, W, uv, R, COUL, TRAME
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

V7 = os.path.join(D.ETU, 'report', 'v7'); IMG = os.path.join(V7, 'img'); os.makedirs(IMG, exist_ok=True)
DATE = 'NOVEMBRE 2026'; IND = 'ind 0'
ETUDE = 'FAISABILITE GRAND CANAL'; ADRESSE = 'CHEMIN GRAND CANAL - SAINT-ANDRÉ - AX 255-256'
mm = 1  # unités CSS en mm

# ───────────────────────── données communes ─────────────────────────
PCMI = json.load(open('C:/GITHUB/code-runner/docs/bve-pro/planches/standre-ax255-grandcanal-r2/pcmi.json', encoding='utf-8'))
DEMOL = [Polygon(b['fp']) for b in PCMI.get('blds', []) if b.get('onLot')]
MNTm = json.load(open(os.path.join(os.path.dirname(__file__), '_cache', 'mnt_lidarmnt.json')))
MNT = np.load(os.path.join(os.path.dirname(__file__), '_cache', 'mnt_lidarmnt.npy'))
def z_sol(x, z):
    """altitude NGR du MNT LiDAR (bilinéaire) ; ligne i = Z0 + i, colonne j = X0 + j"""
    fj, fi = (x - MNTm['X0']) / MNTm['res'], (z - MNTm['Z0']) / MNTm['res']
    j, i = int(math.floor(fj)), int(math.floor(fi)); tj, ti = fj - j, fi - i
    a = MNT[i, j] * (1 - tj) + MNT[i, j + 1] * tj; b = MNT[i + 1, j] * (1 - tj) + MNT[i + 1, j + 1] * tj
    return a * (1 - ti) + b * ti
_tp = json.load(open('C:/GITHUB/code-runner/docs/bve-pro/planches/standre-ax255-grandcanal-r2/topo/plan-topo.json', encoding='utf-8'))
ecart = [abs(z_sol(c['x'], c['z']) - t['z']) for c, t in zip(D.Q['corners'], _tp['sommets'])]
print('contrôle MNT / sommets du topo LiDAR du 20/10 : écart moyen %.2f m, max %.2f m' % (sum(ecart) / len(ecart), max(ecart)))
def sol_emprise(poly):
    pts = [(x, z) for x in np.arange(poly.bounds[0], poly.bounds[2], 1.0) for z in np.arange(poly.bounds[1], poly.bounds[3], 1.0) if poly.contains(Point(x, z))]
    return float(np.mean([z_sol(x, z) for x, z in pts]))

LOT_M2 = round(lot.area); ZMIN = min(z_sol(x, z) for x, z in D.LOT); ZMAX = max(z_sol(x, z) for x, z in D.LOT)
ARBRES_LOT = [t for t in D.Q['trees'] if t.get('inLot')]

SHAB = dict(T1=35, T2=54, T3=68, T4=84)       # cibles SIDR ; T4 en duplex R+2 / combles ≈ 54 + 30
REQ = dict(T1=1, T2=1, T3=2, T4=2)
K_SDP = 1.15                                    # SDP ≈ SHAB × 1,15 (murs, gaines ; coursives et varangues hors SDP)

# ───────────────────────── scénarios ─────────────────────────
def compter(bars, rez3, combles=None, duplex=0):
    lg = {k: 0 for k in SHAB}
    for b in bars:
        for c in b['cells']: lg[c['t'][:2]] += 2
    for t in rez3: lg[t] += 1
    if combles:
        for b in combles:
            for c in b['cells']: lg[c['t'][:2]] += 1
    lg['T2'] -= duplex; lg['T4'] += duplex
    return lg

S1 = P.scen_A(); S2 = P.scen_B()
st1, _ = P.stalls_A(S1); st2, socle2, al2, loc2 = P.stalls_B(S2)
for p in D.V['parks']:                                   # poche de B3 (8 places du v5) reprise au scénario 2
    if p.get('kind') == 'voie':
        for s in p.get('stalls') or []:
            g = Polygon(s['ring'])
            if g.intersection(socle2).area < 0.1: st2.append((g, bool(s.get('pmr'))))
# places complémentaires du scénario 1, dessinées : a sous l'extension de B2, b en créneau le long de la voie M, c poche de B3 étendue
def _rangee(poly, n, prof=5.0, larg=2.5, axe=None):
    """n places dans poly, alignées sur l'axe des barres (u) ; on balaie v et u, première bande qui en contient n"""
    bx = [uv(p) for p in poly.exterior.coords]; u0_, u1_ = min(p[0] for p in bx), max(p[0] for p in bx); v0_, v1_ = min(p[1] for p in bx), max(p[1] for p in bx)
    best = []
    for (lu, lv) in ((larg, prof), (prof, larg)):
        vv = v0_
        while vv + lv <= v1_ + 1e-6:
            row = []; uu = u0_
            while uu + lu <= u1_ + 1e-6:
                g = R(uu, uu + lu, vv, vv + lv)
                if poly.buffer(0.05).contains(g): row.append(g); uu += lu
                else: uu += 0.25
            if len(row) > len(best): best = row
            vv += 0.25
    return best[:n]
_b2 = S1['bars'][1]; _b3 = S1['bars'][2]
_vo = {v['id']: LineString(v['pts']) for v in D.Q['voiesLot']}
_ca = R(_b2['u0'] + 31.3, _b2['u0'] + 34.7, _b2['v0'] + 0.3, _b2['v0'] + 11.1)
_cb = _vo['op114'].buffer(2.6, cap_style=2).difference(_vo['op114'].buffer(0.1)).difference(_b2['poly'].buffer(1)).difference(_b3['poly'].buffer(1)).intersection(env)
_cc = Polygon([[20.7, -47.5], [31.5, -47.5], [31.5, -34.9], [20.7, -34.9]]).intersection(env.difference(r1)).difference(_b2['poly'].buffer(6))
_occ = unary_union([g for g, _ in st1] + [x['poly'] for x in S1['cores']])
EXTRA1 = []
for poly, n in ((_ca, 2), (_cb, 4), (_cc, 4)):
    for pg in sorted(getattr(poly, 'geoms', [poly]), key=lambda g: -g.area):
        if pg.geom_type != 'Polygon' or pg.area < 10: continue
        got = [g for g in _rangee(pg.difference(_occ.buffer(0.1)) if not pg.difference(_occ.buffer(0.1)).is_empty and pg.difference(_occ.buffer(0.1)).geom_type == 'Polygon' else pg, n) if g.intersection(_occ).area < 0.05]
        EXTRA1 += got; n -= len(got)
        if n <= 0: break
S1['extras'] = EXTRA1; st1 = st1 + [(g, False) for g in EXTRA1]
print('places complémentaires dessinées (scénario 1) :', len(EXTRA1))
CAND1 = 0                                               # places complémentaires du scénario 1 (sous B2 allongé, créneau voie M, poche B3)

# scénario 3 : socle du scénario 2, combles aménagés en logements (profondeur habitable ≈ 6,30 m sous 1,80 m), rez de B3 en stationnement
TRAME.update(T1c=5.6, T2c=8.6); COUL.update(T1c=COUL['T1'], T2c=COUL['T2'])
S3 = P.scen_B()
CB = [P.lame('B1', 0, 39.4, 0, False, ['T1c', 'T2c', 'T2c', 'T2c', 'T1c']),
      P.lame('B2', P.B2u0, 34.7, 11.4 + P.GAP, True, ['T1c', 'T2c', 'T1c', 'T2c', 'T1c']),
      P.lame('B3', P.B3u0n, P.B3L, P.B3v0, True, ['T1c', 'T2c', 'T2c', 'T1c'])]
S3['rez3'] = ['parking', 'hall', 'parking']
b3 = S3['bars'][2]; u0, L, v0 = b3['u0'], b3['L'], b3['v0']
hall = (u0 + L / 2 - 2.5, u0 + L / 2 + 2.5)
st3 = list(st2); n_b3 = 0; u = u0 + 0.4
while u + 2.5 <= u0 + L - 0.4:
    if not (u + 2.5 > hall[0] and u < hall[1]): st3.append((R(u, u + 2.5, v0 + 6.4, v0 + 11.4), False)); n_b3 += 1
    u += 2.5

SC = {
 1: dict(S=S1, places=st1, socle=None, allees=[], locaux=[], cand=CAND1, rez3=['T2', 'T2'], combles=None, duplex=3,
         nom='Scénario 1', titre='Trois bâtiments R+2 sur stationnement', court='trois bâtiments',
         intention=['Trois bâtiments parallèles en R+2 sur rez-de-chaussée de stationnement, orientés est-ouest, implantés hors de la zone R1 du PPRN.',
                    'Chaque bâtiment est desservi par un noyau (escalier + ascenseur) placé côté entrée, et par une coursive : tous les logements sont accessibles.',
                    'Les T4 sont des duplex R+2 / combles, éclairés par des lucarnes, dans le gabarit du PLU (9 m à l\'égout, 12 m au faîtage).',
                    'Trois accès véhicules depuis le chemin Grand Canal, mur de clôture en moellons sur rue, jardin commun au sud.']),
 2: dict(S=S2, places=st2, socle=socle2, allees=al2, locaux=loc2, cand=0, rez3=['T2', 'T2'], combles=None, duplex=P.DUPLEX,
         nom='Scénario 2', titre='Patio sur dalle végétalisée', court='patio sur dalle',
         intention=['B1 et B2 sont rapprochés et réunis sur un socle commun : le rez-de-chaussée devient un stationnement couvert continu, la dalle du premier niveau un patio planté.',
                    'Les coursives des deux bâtiments s\'ouvrent sur le patio ; un noyau commun (escalier + ascenseur) dessert B1 et B2, B3 a son propre ascenseur.',
                    'Le stationnement regroupé sous le patio libère le reste du terrain : moins de voirie, des jardins en pleine terre au nord et au sud.',
                    'Les T4 sont des duplex R+2 / combles, comme au scénario 1.']),
 3: dict(S=S3, places=st3, socle=socle2, allees=al2, locaux=loc2, cand=0, rez3=[], combles=CB, duplex=0,
         nom='Scénario 3', titre='Capacité maximale au gabarit du PLU', court='capacité maximale',
         intention=['Gabarit maximal du PLU (Ub1) : rez-de-chaussée de stationnement, deux étages, et un niveau de logements sous combles (égout 9 m, faîtage 12 m).',
                    'Base du scénario 2 (patio sur dalle) ; le rez-de-chaussée de B3 passe en stationnement pour tenir la règle SIDR (2 places dès le T3).',
                    'Les logements sous combles sont des T1 et des T2 desservis par la coursive du dernier niveau et éclairés par des lucarnes.',
                    'La capacité est bornée par la zone R1 du PPRN, les retraits et les 12 m entre bâtiments : les trois bâtiments sont à leur longueur maximale et aucun quatrième bâtiment collectif ne trouve place. La pleine terre (54 %) reste bien au-dessus du minimum de 30 %.']),
}
for k, c in SC.items():
    c['lg'] = compter(c['S']['bars'], c['rez3'], c['combles'], c['duplex'])
    c['n'] = sum(c['lg'].values()); c['req'] = sum(REQ[t] * v for t, v in c['lg'].items())
    c['pos'] = len(c['places']); c['pmr'] = sum(1 for _, p in c['places'] if p)
    c['shab'] = sum(SHAB[t] * v for t, v in c['lg'].items()); c['sdp'] = c['shab'] * K_SDP
    c['emprise'] = unary_union([b['poly'] for b in c['S']['bars']] + [x['poly'] for x in c['S']['cores']]).area
    pt, _ = P.pleine_terre(c['S'], c['places'], c['socle'], c['allees']); c['pt'] = pt
    c['asc'] = sum(1 for x in c['S']['cores'] if x['asc'] is not None)
    print(k, c['n'], c['lg'], 'places', c['pos'], '+', c['cand'], '/', c['req'], 'PT %.0f' % pt)

# ───────────────────────── dessins (SVG) ─────────────────────────
DEFS = ('<defs><pattern id="hR1" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="#c0392b" stroke-width="1"/></pattern>'
        '<pattern id="hR1w" width="2.2" height="2.2" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="2.2" stroke="#c0392b" stroke-width="0.25"/></pattern>'
        '<pattern id="hDem" width="1.6" height="1.6" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><line x1="0" y1="0" x2="0" y2="1.6" stroke="#888" stroke-width="0.15"/></pattern></defs>')

def plan_n2_svg(c):
    """niveau 2 : les T2 qui deviennent l'étage bas des T4 duplex (B1 d'abord, puis B2), en T4"""
    reste = {'B1': min(3, c['duplex']), 'B2': max(0, c['duplex'] - 3)}; bars = []
    for b in c['S']['bars']:
        n = reste.get(b['nom'], 0); cells = []
        for x in b['cells']:
            if n and x['t'] == 'T2': cells.append(dict(x, t='T4')); n -= 1
            else: cells.append(x)
        bars.append(dict(b, cells=cells))
    S = dict(c['S'], bars=bars)
    g = P.svg_plan(0, 0, S, 1, c['places'], c['socle'], c['allees'], c['locaux'])
    w, h = P.WW * P.S_, P.HH * P.S_
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%.1fmm" height="%.1fmm" font-family="Arial">%s%s</svg>' % (w, h, P.WW * 1000 / 400, P.HH * 1000 / 400, DEFS, g)

def plan_svg(c, niveau, combles=False):
    S = dict(c['S'])
    if combles: S = dict(S, bars=c['combles'])
    g = P.svg_plan(0, 0, S, niveau, c['places'], c['socle'], c['allees'], c['locaux'])
    w, h = P.WW * P.S_, P.HH * P.S_
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%.1fmm" height="%.1fmm" font-family="Arial">%s%s</svg>' % (w, h, P.WW * 1000 / 400, P.HH * 1000 / 400, DEFS, g)

# repère monde (m) : x vers l'est, z vers le sud ; cadre des plans
X0, Z0, WX, WZ = -38, -84, 95, 100
def pth(g, **kw):
    out = []
    for pg in getattr(g, 'geoms', [g]):
        if pg.is_empty or pg.geom_type != 'Polygon': continue
        for ring in [pg.exterior] + list(pg.interiors): out.append('M' + ' L'.join('%.2f %.2f' % (x, z) for x, z in ring.coords) + ' Z')
    return '<path d="%s" %s/>' % (' '.join(out), ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items())) if out else ''
def txt(x, z, s, size=1.6, rot=None, **kw):
    a = ' transform="rotate(%.1f %.2f %.2f)"' % (rot, x, z) if rot is not None else ''
    return '<text x="%.2f" y="%.2f" font-size="%.2f" text-anchor="middle" dominant-baseline="middle"%s %s>%s</text>' % (x, z, size, a, ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items()), s)
AZ = math.degrees(math.atan2(P.U[1], P.U[0]))
def nord_echelle(x0, z0, wz):
    return ('<g transform="translate(%.1f %.1f)"><polygon points="0,-4 1.4,1.6 0,0.6 -1.4,1.6" fill="#111"/><text x="0" y="-5" font-size="2" text-anchor="middle">N</text></g>' % (x0 + 5, z0 + 7) +
            '<g transform="translate(%.1f %.1f)"><rect width="10" height="0.8" fill="#111"/><rect x="10" width="10" height="0.8" fill="#fff" stroke="#111" stroke-width="0.15"/>'
            '<text x="0" y="3.2" font-size="1.6">0</text><text x="10" y="3.2" font-size="1.6" text-anchor="middle">10</text><text x="20" y="3.2" font-size="1.6" text-anchor="middle">20 m</text></g>' % (x0 + 4, z0 + wz - 6))

def svgbox(body, wmm, hmm, x0=X0, z0=Z0, wx=WX, wz=WZ):
    return '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="%.1f %.1f %.1f %.1f" width="%.1fmm" height="%.1fmm" font-family="Arial">%s%s</svg>' % (x0, z0, wx, wz, wmm, hmm, DEFS, body)

def plan_masse(c):
    o = []
    oj = json.load(open(os.path.join(D.ETU, 'report', 'plan_ortho.jpg.json')))
    ow, oh = oj['W'] * oj['mpp'], oj['H'] * oj['mpp']
    o.append('<image href="../plan_ortho.jpg" x="%.2f" y="%.2f" width="%.2f" height="%.2f" preserveAspectRatio="none" opacity="0.92"/>' % (oj['cx'] - ow / 2, oj['cz'] - oh / 2, ow, oh))
    o.append('<rect x="%d" y="%d" width="%d" height="%d" fill="#fff" opacity="0.18"/>' % (X0, Z0, WX, WZ))
    S = c['S']
    if c['socle'] is not None:
        o.append(pth(c['socle'], fill='#d8d8d8', fill_opacity=0.9, stroke='#555', stroke_width=0.2))
        for a in c['allees']: o.append(pth(a, fill='#cfcfcf', stroke='none'))
    else:
        for v in D.Q['voiesLot']: o.append(pth(LineString(v['pts']).buffer(v['w'] / 2, cap_style=2).intersection(lot.buffer(4)), fill='#d0d0d0', fill_opacity=0.95))
    for g, pm in c['places']:
        if c['socle'] is not None and g.intersection(c['socle']).area > 0.5: continue
        o.append(pth(g, fill='#f4f4f4', stroke='#777', stroke_width=0.08))
    if S['patio'] is not None:
        o.append(pth(S['patio'], fill='#9fcf86', stroke='#3d7a2c', stroke_width=0.25))
        for (pu, pv) in [(4, 14.5), (11, 18.5), (18, 14.5), (25, 18.5)]:
            x, z = W(pu, pv); o.append('<circle cx="%.2f" cy="%.2f" r="2.2" fill="#5f9e4a" stroke="#2f5f22" stroke-width="0.2"/>' % (x, z))
    o.append(pth(r1.intersection(lot), fill='url(#hR1w)', stroke='#c0392b', stroke_width=0.2))
    for b in S['bars']:
        o.append(pth(b['poly'], fill='#fbfbf8', stroke='#222', stroke_width=0.35))
        a, bb = W(b['u0'], b['v0'] + 5.7), W(b['u0'] + b['L'], b['v0'] + 5.7)
        o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#999" stroke-width="0.15"/>' % (a[0], a[1], bb[0], bb[1]))
    for x in S['cores']: o.append(pth(x['poly'], fill='#e9e9e4', stroke='#222', stroke_width=0.3))
    o.append(pth(lot, fill='none', stroke='#d0021b', stroke_width=0.45, stroke_dasharray='2.4 0.8 0.5 0.8'))
    # étiquettes programme (rouge gras italique, comme les faisabilités mgA)
    nb = {}
    for b in S['bars']:
        n = 2 * len(b['cells']) + (len(c['rez3']) if b['nom'] == 'B3' else 0)
        if c['combles']: n += len([cb for cb in c['combles'] if cb['nom'] == b['nom']][0]['cells'])
        nb[b['nom']] = n
        ce = b['poly'].centroid; haut = 'R+2 + combles' if c['combles'] else 'R+2'
        o.append(txt(ce.x, ce.y - 1.2, '%s · %s' % (b['nom'], haut), 2.1, rot=AZ, font_weight='bold', font_style='italic', fill='#d0021b'))
        o.append(txt(ce.x, ce.y + 1.4, '%d logements' % n, 1.8, rot=AZ, font_style='italic', fill='#222'))
    if S['patio'] is not None:
        ce = S['patio'].centroid; o.append(txt(ce.x, ce.y, 'Patio planté sur dalle', 1.7, rot=AZ, font_weight='bold', font_style='italic', fill='#1e4d12'))
    # accès
    acc = [(36.5, -63.5), (46.0, -41.0), (53.0, -27.5)] if c['S']['id'] == 'A' else None
    if acc is None:
        acc = []
        for a in c['allees'][2:]:
            mx = max(a.exterior.coords, key=lambda p: p[0] + 0 * p[1]); acc.append((a.centroid.x + 6, a.centroid.y - 3))
    for (x, z) in acc:
        o.append('<polygon points="%.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="#d0021b"/>' % (x, z - 1.6, x - 1.4, z + 1.0, x + 1.4, z + 1.0))
    o.append(txt(57, 2, 'Chemin Grand Canal', 2.0, rot=-62, fill='#333', font_weight='bold'))
    o.append(nord_echelle(X0, Z0, WZ))
    return svgbox(''.join(o), WX * 1000 / 400, WZ * 1000 / 400)

def plan_topo():
    from scipy.ndimage import gaussian_filter
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    Zs = gaussian_filter(MNT, 1.2)
    xs = MNTm['X0'] + np.arange(MNT.shape[1]) * MNTm['res']; zs = MNTm['Z0'] + np.arange(MNT.shape[0]) * MNTm['res']
    lv = np.arange(math.floor(Zs.min() * 4) / 4, Zs.max() + 0.25, 0.25)
    cs = plt.contour(xs, zs, Zs, levels=lv); o = []
    o.append(pth(lot, fill='#fbfaf4', stroke='none'))
    for r in D.Q['roads']: o.append(pth(LineString(r['pts']).buffer(r['w'] / 2), fill='#ececec'))
    for b in D.Q['blds']:
        try: o.append(pth(Polygon(b['fp']), fill='#e8e6df', stroke='#777', stroke_width=0.12))
        except Exception: pass
    for g in DEMOL: o.append(pth(g, fill='url(#hDem)', stroke='#555', stroke_width=0.15, stroke_dasharray='0.6 0.4'))
    for t in D.Q['trees']:
        if not lot.buffer(30).contains(Point(t['x'], t['z'])): continue
        o.append('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="#d7e8cc" fill-opacity="0.6" stroke="#8fb87d" stroke-width="0.1"/>' % (t['x'], t['z'], (t.get('r') or 2.5) * 0.85))
        o.append('<text x="%.2f" y="%.2f" font-size="0.7" fill="#3f7a2c" text-anchor="middle">+</text>' % (t['x'], t['z'] + 0.25))
    for lvl, segs in zip(cs.levels, cs.allsegs):
        maitre = abs(lvl - round(lvl)) < 1e-6
        for sgm in segs:
            if len(sgm) < 3: continue
            o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="%s"/>' % (' '.join('%.2f,%.2f' % (p[0], p[1]) for p in sgm[::1]), '#8a5a2b' if maitre else '#c9a98a', 0.16 if maitre else 0.07))
            if maitre and len(sgm) > 40:
                p = sgm[len(sgm) // 2]; o.append('<text x="%.2f" y="%.2f" font-size="1.0" fill="#8a5a2b" text-anchor="middle" paint-order="stroke" stroke="#fff" stroke-width="0.35">%d</text>' % (p[0], p[1], round(lvl)))
    plt.close('all')
    o.append(pth(r1.intersection(lot), fill='url(#hR1w)', stroke='#c0392b', stroke_width=0.15))
    # semis de points cotés tous les 5 m dans le lot
    for x in range(-35, 55, 5):
        for z in range(-80, 12, 5):
            if lot.buffer(-0.5).contains(Point(x, z)):
                o.append('<text x="%.2f" y="%.2f" font-size="0.75" fill="#333">×<tspan dx="0.2">%s</tspan></text>' % (x - 0.3, z + 0.3, ('%.2f' % z_sol(x, z)).replace('.', ',')))
    o.append(pth(lot, fill='none', stroke='#d0021b', stroke_width=0.35, stroke_dasharray='2.4 0.8 0.5 0.8'))
    for i, (x, z) in enumerate(D.LOT):
        o.append('<rect x="%.2f" y="%.2f" width="0.9" height="0.9" fill="#fff" stroke="#d0021b" stroke-width="0.15"/>' % (x - 0.45, z - 0.45))
        o.append('<text x="%.2f" y="%.2f" font-size="1.05" fill="#d0021b" font-weight="bold" paint-order="stroke" stroke="#fff" stroke-width="0.3">S%d · %s</text>' % (x + 0.9, z - 0.7, i + 1, ('%.2f' % z_sol(x, z)).replace('.', ',')))
    for a in range(len(D.LOT)):
        p, q = D.LOT[a], D.LOT[(a + 1) % len(D.LOT)]; L = math.hypot(q[0] - p[0], q[1] - p[1])
        if L < 6: continue
        ang = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]));
        if ang > 90: ang -= 180
        if ang < -90: ang += 180
        o.append(txt((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, ('%.2f' % L).replace('.', ','), 1.0, rot=ang, fill='#d0021b', paint_order='stroke', stroke='#fff', stroke_width=0.3))
    o.append(txt(57, 2, 'Chemin Grand Canal', 2.0, rot=-62, fill='#333', font_weight='bold'))
    o.append(nord_echelle(X0, Z0, WZ))
    return svgbox(''.join(o), WX * 1000 / 400, WZ * 1000 / 400)

def plan_regl():
    o = [pth(lot, fill='#fbfaf4', stroke='none')]
    for r in D.Q['roads']: o.append(pth(LineString(r['pts']).buffer(r['w'] / 2), fill='#ececec'))
    for b in D.Q['blds']:
        try: o.append(pth(Polygon(b['fp']), fill='#e8e6df', stroke='#999', stroke_width=0.12))
        except Exception: pass
    o.append(pth(lot.difference(env), fill='#f6e0b5', fill_opacity=0.7, stroke='none'))
    o.append(pth(r1.intersection(lot), fill='url(#hR1w)', stroke='#c0392b', stroke_width=0.2))
    o.append(pth(env.difference(r1), fill='#dcebd2', fill_opacity=0.6, stroke='#2e7d32', stroke_width=0.25, stroke_dasharray='1 0.6'))
    o.append(pth(lot, fill='none', stroke='#d0021b', stroke_width=0.4, stroke_dasharray='2.4 0.8 0.5 0.8'))
    o.append(txt(5, -45, 'Zone constructible', 1.9, rot=AZ, font_weight='bold', fill='#2e7d32'))
    o.append(txt(5, -42.4, 'retraits de 3 m en limites et sur voie', 1.4, rot=AZ, fill='#2e7d32'))
    o.append(txt(14, -24, 'PPRN · zone R1 inconstructible', 1.6, rot=AZ - 6, font_weight='bold', fill='#c0392b', paint_order='stroke', stroke='#fff', stroke_width=0.4))
    o.append(txt(57, 2, 'Chemin Grand Canal', 2.0, rot=-62, fill='#333', font_weight='bold'))
    o.append(nord_echelle(X0, Z0, WZ))
    return svgbox(''.join(o), WX * 1000 / 520, WZ * 1000 / 520)

def coupe(c):
    """coupe transversale B1 – cour / patio – B2, à mi-longueur de B1 (u = 18 m), cotes NGR"""
    S = c['S']; b1, b2 = S['bars'][0], S['bars'][1]; uc = 18.0
    vA, vB = -14, b2['v0'] + 11.4 + 14
    h1, h2 = round(sol_emprise(b1['poly']) + 0.15, 2), round(sol_emprise(b2['poly']) + 0.15, 2)
    if S['id'] == 'B': h1 = h2 = max(h1, h2)
    H0 = h1
    sol = [(v, z_sol(*W(uc, v))) for v in np.arange(vA, vB + 0.01, 0.5)]
    TOP = H0 + 14.6; BAS = min(z for _, z in sol) - 2.5
    sx = lambda v: (v - vA); sy = lambda zz: (TOP - zz)
    o = []
    o.append('<polyline points="%s" fill="none" stroke="#6b4f2a" stroke-width="0.18"/>' % ' '.join('%.2f,%.2f' % (sx(v), sy(z)) for v, z in sol))
    o.append('<polygon points="%s %.2f,%.2f %.2f,%.2f" fill="#efe6d6"/>' % (' '.join('%.2f,%.2f' % (sx(v), sy(z)) for v, z in sol), sx(vB), sy(BAS), sx(vA), sy(BAS)))
    he = 2.8; egout = 3 * he
    def batiment(b, h0):
        va, vb_ = b['v0'], b['v0'] + 11.4
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#f7f7f4" stroke="#222" stroke-width="0.12"/>' % (sx(va), sy(h0 + egout), 11.4, egout))
        for k in range(1, 4):
            o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="0.25" fill="#444"/>' % (sx(va), sy(h0 + k * he), 11.4))
        # toiture deux pans 31° (faîtage ≤ 12 m)
        f = h0 + egout + 5.7 * math.tan(math.radians(31))
        o.append('<polygon points="%.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="#e2e2dc" stroke="#222" stroke-width="0.12"/>' % (sx(va - 0.4), sy(h0 + egout - 0.2), sx((va + vb_) / 2), sy(f), sx(vb_ + 0.4), sy(h0 + egout - 0.2)))
        # bandes : coursive / logements / varangue
        if b['cn']: cour, var = (va, va + 1.4), (vb_ - 1.6, vb_)
        else: var, cour = (va, va + 1.6), (vb_ - 1.4, vb_)
        for k in (1, 2):
            zz = h0 + k * he
            o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#e3f1dc" stroke="none"/>' % (sx(var[0]), sy(zz + 2.5), var[1] - var[0], 2.25))
            o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#eeeeee" stroke="none"/>' % (sx(cour[0]), sy(zz + 2.5), cour[1] - cour[0], 2.25))
        nd = {'B1': min(3, c['duplex']), 'B2': max(0, c['duplex'] - 3)}.get(b['nom'], 0)
        lab_c = 'logements (combles)' if c['combles'] else ('T4 duplex (combles)' if nd else 'combles')
        if lab_c: o.append(txt(sx((va + vb_) / 2), sy(h0 + egout + 1.2), lab_c, 0.75, fill='#555'))
        o.append(txt(sx((va + vb_) / 2), sy(h0 + 1.3), 'stationnement', 0.8, fill='#555'))
        o.append(txt(sx((va + vb_) / 2), sy(h0 + he + 1.3), 'logements', 0.8, fill='#555'))
        o.append(txt(sx((va + vb_) / 2), sy(h0 + 2 * he + 1.3), 'logements', 0.8, fill='#555'))
        o.append(txt(sx((va + vb_) / 2), sy(f + 1.4), b['nom'], 1.2, font_weight='bold'))
        return f
    f1 = batiment(b1, H0); f2 = batiment(b2, h2)
    if S['patio'] is not None:
        va, vb_ = 11.4, b2['v0']
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#f1f1f1" stroke="#555" stroke-width="0.1"/>' % (sx(va), sy(H0 + 2.3), vb_ - va, 2.3))
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="0.3" fill="#444"/>' % (sx(va), sy(H0 + 2.3), vb_ - va))
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="0.55" fill="#8cc47a"/>' % (sx(va), sy(H0 + 2.85), vb_ - va))
        for vv in (va + 2.5, vb_ - 2.5):
            o.append('<circle cx="%.2f" cy="%.2f" r="1.6" fill="#6fae58" stroke="#3d7a2c" stroke-width="0.08"/><rect x="%.2f" y="%.2f" width="0.18" height="1.4" fill="#6b4f2a"/>' % (sx(vv), sy(H0 + 5.2), sx(vv) - 0.09, sy(H0 + 4.3)))
        o.append(txt(sx((va + vb_) / 2), sy(H0 + 1.15), 'stationnement couvert', 0.8, fill='#555'))
        o.append(txt(sx((va + vb_) / 2), sy(H0 + 7.6), 'patio planté (dalle)', 0.85, fill='#1e4d12', font_weight='bold'))
    else:
        o.append(txt(sx((11.4 + b2['v0']) / 2), sy(H0 + 1.0), 'cour · jardin', 0.85, fill='#2e7d32'))
    # gabarit PLU
    for hh, lab in ((9.0, 'égout max. 9,00 m (PLU Ub1)'), (12.0, 'faîtage max. 12,00 m')):
        o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#d0021b" stroke-width="0.08" stroke-dasharray="0.6 0.4"/>' % (sx(vA), sy(H0 + hh), sx(vB), sy(H0 + hh)))
        o.append('<text x="%.2f" y="%.2f" font-size="0.75" fill="#d0021b" text-anchor="end">%s</text>' % (sx(vB) - 0.3, sy(H0 + hh) - 0.3, lab))
    for k, lab in enumerate(['niveau 0', 'niveau 1', 'niveau 2', 'combles']):
        zz = H0 + k * he
        o.append('<text x="%.2f" y="%.2f" font-size="0.75" fill="#333">%s · %s NGR</text>' % (sx(vA) + 0.3, sy(zz) - 0.3, lab, ('%.2f' % zz).replace('.', ',')))
    o.append(txt(sx(vA) + 4, sy(BAS + 1.0), 'nord', 0.9, fill='#777')); o.append(txt(sx(vB) - 4, sy(BAS + 1.0), 'sud', 0.9, fill='#777'))
    w, h = vB - vA, TOP - BAS
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 %.1f %.1f %.1f" width="%.1fmm" height="%.1fmm" font-family="Arial">%s</svg>' % (0, w, h, w * 1000 / 300, h * 1000 / 300, ''.join(o))

# ───────────────────────── pages HTML ─────────────────────────
CSS = '''@page { size: 420mm 297mm; margin: 0 }
*{box-sizing:border-box} body{margin:0;font-family:Arial,Helvetica,sans-serif;color:#111}
.page{width:420mm;height:297mm;position:relative;page-break-after:always;overflow:hidden;background:#fff}
.cadre{position:absolute;left:8mm;top:8mm;right:8mm;bottom:8mm;border:0.35mm solid #222}
.zone{position:absolute;left:12mm;top:12mm;right:12mm;bottom:30mm}
.cart{position:absolute;left:8mm;right:8mm;bottom:8mm;height:17mm;border-top:0.35mm solid #222;display:flex;align-items:stretch}
.cart .logo{width:62mm;position:relative;border-right:0.3mm solid #222}
.cart .logo .mga{position:absolute;left:24mm;bottom:0.5mm;font-family:'Book Antiqua',Palatino,serif;font-size:31pt;line-height:1}
.cart .logo .mgt{position:absolute;left:2mm;top:1mm;font-family:'Book Antiqua',Palatino,serif;font-size:7.5pt}
.cart .etude{width:118mm;padding:2.5mm 4mm;border-right:0.3mm double #222;font-weight:bold;font-size:11.5pt;line-height:1.25;outline:0.3mm solid #222;outline-offset:-1.6mm}
.cart .titre{flex:1;text-align:right;padding:2mm 4mm 0 0;font-family:'Arial Rounded MT Bold','Arial Black',Arial;font-weight:bold;color:#777;font-size:17pt;border-right:0.3mm solid #222;position:relative}
.cart .titre .ech{position:absolute;right:4mm;bottom:1.2mm;font-family:Arial;font-size:8pt;color:#111}
.cart .date{width:30mm;border-right:0.3mm solid #222;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;font-size:8pt;font-weight:bold;padding-bottom:1.2mm}
.cart .num{width:26mm;display:flex;align-items:center;justify-content:center;font-family:'Arial Black',Arial;font-weight:bold;font-size:21pt;color:#777}
.cart .sidr{width:17mm;display:flex;align-items:center;justify-content:center}
.cart .sidr img{height:14mm}
h2{font-size:13pt;margin:0 0 3mm 0;text-transform:uppercase} h3{font-size:11pt;margin:4mm 0 2mm 0}
p,li{font-size:10.5pt;line-height:1.45;margin:0 0 2mm 0} ul{margin:0;padding-left:5mm}
.u{text-decoration:underline}
table.t{border-collapse:collapse;font-size:9.5pt;width:100%} table.t th{background:#111;color:#fff;font-weight:bold;padding:1.2mm 2mm;text-align:right}
table.t th:first-child,table.t td:first-child{text-align:left} table.t td{white-space:nowrap;border-bottom:0.2mm solid #bbb;padding:1.1mm 2mm;text-align:right}
table.t tr.tot td{font-weight:bold;border-top:0.4mm solid #111;background:#f2f2f2}
.leg{display:grid;grid-template-columns:1fr 1fr;gap:1.6mm 5mm;font-size:9pt}
.leg span{display:inline-block;width:6mm;height:3.4mm;border:0.2mm solid #555;vertical-align:middle;margin-right:2mm}
.fig{position:absolute} .cap{font-size:8.5pt;border:0.25mm solid #222;padding:0.6mm 2mm;display:inline-block;background:#fff}
.chiffres{font-size:10.5pt;line-height:1.6} .chiffres b{display:inline-block;min-width:44mm}
'''
def cartouche(titre, num, ech=''):
    return ('<div class="cadre"></div><div class="cart"><div class="logo"><div class="mgt">Mathias Giraud Architecture</div><div class="mga">mgA.</div></div>'
            '<div class="etude">%s<br>%s</div><div class="titre">%s%s</div><div class="date">%s</div><div class="num">%s</div>'
            '<div class="sidr"><img src="img/sidr.png"></div></div>') % (ETUDE, ADRESSE, html.escape(titre), ('<div class="ech">%s</div>' % ech) if ech else '', DATE, num)
pages = []; NUM = [1]
def page(titre, corps, ech=''):
    NUM[0] += 1; pages.append('<div class="page"><div class="zone">%s</div>%s</div>' % (corps, cartouche(titre, 'A.%d' % NUM[0], ech)))

# couverture
pages.append('''<div class="page"><div class="cadre"></div>
<div style="position:absolute;left:60mm;top:92mm"><div style="font-size:26pt;padding-left:68mm">Etude de Faisabilité</div>
<div style="font-size:46pt;color:#6e6e6e;margin-top:2mm">Grand Canal <span style="font-size:24pt">%s</span></div>
<div style="font-size:12pt;color:#6e6e6e;margin-top:6mm;padding-left:2mm">Saint-André · Chemin Grand Canal · parcelles AX 255 et AX 256 · étude de capacité</div>
<div style="font-size:10pt;color:#6e6e6e;margin-top:3mm;padding-left:2mm">%s</div></div>
<div style="position:absolute;left:20mm;bottom:20mm;font-family:'Book Antiqua',Palatino,serif"><div style="font-size:9pt">Mathias Giraud Architecture</div><div style="font-size:44pt;line-height:1">mgA.</div></div>
<img src="img/sidr.png" style="position:absolute;right:22mm;bottom:20mm;height:26mm"></div>''' % (IND, DATE))

# A.2 situation
page('Situation', '''
<div style="display:flex;gap:2mm;height:120mm"><img src="img/situation-commune.jpg" style="width:50%%;height:120mm;object-fit:cover"><img src="img/situation-quartier.jpg" style="width:50%%;height:120mm;object-fit:cover"></div>
<div style="position:absolute;left:152mm;top:57mm;width:5mm;height:5mm;border-radius:50%%;background:#e00;border:0.4mm solid #600"></div>
<div style="position:absolute;left:293mm;top:57mm;width:6mm;height:6mm;border-radius:50%%;background:#e00;border:0.4mm solid #600"></div>
<div style="display:flex;justify-content:space-between;margin-top:1mm"><div class="cap"><b>Plan de Situation</b> Saint-André</div><div class="cap"><b>Plan de Situation</b> du quartier (Plan IGN)</div></div>
<div style="display:flex;gap:16mm;margin-top:8mm;padding:0 6mm">
<div style="width:120mm"><h2>Localisation</h2>
<p><span class="u">Références cadastrales</span> : AX 255 et AX 256 (unité foncière de %d m²)</p>
<p><span class="u">Altitude</span> : %s à %s m NGR</p>
<p><span class="u">Situation géographique :</span><br>Le terrain se situe sur la commune de Saint-André, chemin Grand Canal, entre le centre-ville et le littoral (lotissement Delmas, chapelle de l'Immaculée Conception).</p>
<p><span class="u">Environnement et alentour du terrain :</span><br>Quartier résidentiel composé principalement de maisons individuelles en R+1, desservi par le chemin Grand Canal à l'est.</p></div>
<div style="width:150mm"><h2>Atouts et contraintes</h2>
<p>Situé dans un quartier constitué, à proximité des équipements et des commerces du chemin Grand Canal et de la zone d'activités voisine.</p>
<p>Le terrain est quasiment plat (pente moyenne de l'ordre de 2 %%) et très arboré.</p>
<p>Il est bordé à l'est par le chemin Grand Canal, sur lequel se font tous les accès.</p>
<p>Une bande classée R1 au PPRN (inondation) traverse le terrain et longe la voie : elle reste libre de construction et accueille jardins, noues et passages.</p>
<p>Le voisinage de maisons basses invite à une hauteur limitée (R+2) et à des transitions plantées en limites.</p></div></div>
''' % (LOT_M2, ('%.1f' % ZMIN).replace('.', ','), ('%.1f' % ZMAX).replace('.', ',')))

# A.3 le site (topo)
page('Le site · plan topographique', '''
<div class="fig" style="left:0;top:0">%s</div>
<div class="fig" style="left:252mm;top:4mm;width:132mm">
<h2>Le site</h2>
<p>Unité foncière de <b>%d m²</b> (AX 255 + AX 256), de forme irrégulière, bordée à l'est par le chemin Grand Canal.</p>
<p>Altitudes du sol de <b>%s à %s m NGR</b> : terrain quasiment plat, légère pente vers l'est et le chemin.</p>
<p>Lot très arboré : %d arbres relevés sur la parcelle, dont 8 abattus au projet ; les autres sont conservés dans les jardins.</p>
<p>Deux constructions existantes sur le terrain, à démolir.</p>
<h3>Légende</h3>
<div class="leg" style="grid-template-columns:1fr">
<div><span style="border:0;border-top:0.5mm dashed #d0021b;height:0"></span>Limite de propriété (cadastre), sommets cotés S1 à S12</div>
<div><span style="border:0;border-top:0.4mm solid #8a5a2b;height:0"></span>Courbe maîtresse (1 m), cotée en m NGR</div>
<div><span style="border:0;border-top:0.3mm solid #c9a98a;height:0"></span>Courbe intermédiaire (0,25 m)</div>
<div><span style="border:0;width:6mm;text-align:center">×</span>Point coté (semis de 5 m)</div>
<div><span style="background:#f3cdc7;border-color:#c0392b"></span>PPRN zone R1 (inconstructible)</div>
<div><span style="background:#e8e6df"></span>Bâti existant (BD TOPO)</div>
<div><span style="background:#e2e2e2;border-style:dashed"></span>Bâti existant sur le lot, à démolir</div>
<div><span style="background:#d7e8cc;border-radius:50%%"></span>Arbre (LiDAR), houppier</div></div>
<p style="font-size:8.5pt;color:#555;margin-top:5mm">Plan établi d'après le LiDAR HD de l'IGN (MNT au pas de 1 m, courbes lissées), le cadastre et la BD TOPO. Système RGR92 / UTM 40 S, altitudes NGR. Ne vaut pas relevé de géomètre-expert.</p>
</div>''' % (plan_topo(), LOT_M2, ('%.2f' % ZMIN).replace('.', ','), ('%.2f' % ZMAX).replace('.', ','), len(ARBRES_LOT)), 'ECHELLE 1/400')

# A.4 cadre réglementaire
page('Cadre réglementaire', '''
<div style="display:flex;gap:10mm">
<div style="width:190mm"><h2>PLU de Saint-André (2025) · zone Ub, secteur Ub1</h2>
<ul>
<li><b>Destination</b> : logements collectifs admis.</li>
<li><b>Hauteur</b> : 9,00 m à l'égout du toit, 12,00 m au faîtage (soit R+2 + combles).</li>
<li><b>Implantation sur voie</b> : alignement ou retrait ; retrait de 3 m retenu sur le chemin Grand Canal.</li>
<li><b>Limites séparatives</b> : retrait de 3 m minimum.</li>
<li><b>Entre bâtiments collectifs</b> : 12 m.</li>
<li><b>Longueur de façade</b> : 40 m au plus.</li>
<li><b>Espaces perméables</b> : 30 %% de la parcelle au moins, hors stationnement.</li>
<li><b>Stationnement</b> : 1 place par logement aidé au PLU ; règle SIDR retenue : 1 place par T1 / T2, 2 places à partir du T3.</li>
</ul>
<h2 style="margin-top:7mm">PPRN approuvé le 16/04/2026</h2>
<ul>
<li><b>Zone R1</b> (bande traversant le terrain et liseré le long du chemin) : inconstructible ; voirie, accès et espaces verts admis.</li>
<li><b>Zone B2</b> (reste du terrain) : constructible ; planchers habitables au-dessus de la cote de référence (+1 m), stationnement collectif au-dessus de la cote, sous-sol interdit.</li>
</ul>
<h2 style="margin-top:7mm">Conséquences pour le projet</h2>
<ul><li>Bâtiments en R+2 sur un rez-de-chaussée de stationnement, combles habitables sous un toit à deux pans.</li>
<li>Zone constructible de %d m² hors R1 et hors retraits ; la bande R1 devient le jardin et le passage des accès.</li></ul>
</div>
<div style="padding-top:4mm">%s<div class="leg" style="grid-template-columns:1fr;margin-top:3mm">
<div><span style="background:#dcebd2;border:0.3mm dashed #2e7d32"></span>Zone constructible (retraits de 3 m)</div>
<div><span style="background:#f6e0b5"></span>Retraits réglementaires</div>
<div><span style="background:#f3cdc7;border-color:#c0392b"></span>PPRN zone R1</div></div></div></div>
''' % (round(env.difference(r1).area), plan_regl()))

def programme(c):
    S = c['S']; lignes = ''
    def cpt(cells):
        d = {}
        for x in cells: d[x['t'][:2]] = d.get(x['t'][:2], 0) + 1
        return d
    for b in S['bars']:
        niv = [('niveau 0', {'T2': len(c['rez3'])} if (b['nom'] == 'B3' and c['rez3']) else 'stationnement')]
        base = cpt(b['cells']); niv.append(('niveau 1', base))
        nd = {'B1': min(3, c['duplex']), 'B2': max(0, c['duplex'] - 3)}.get(b['nom'], 0)
        if nd:
            d2 = dict(base); d2['T2'] = d2.get('T2', 0) - nd; d2['T4 duplex'] = nd; niv.append(('niveau 2 + combles', d2))
        else: niv.append(('niveau 2', base))
        if c['combles']: niv.append(('combles', cpt([cb for cb in c['combles'] if cb['nom'] == b['nom']][0]['cells'])))
        for i, (n, d) in enumerate(niv):
            t_ = d if isinstance(d, str) else ' · '.join('%d %s' % (v, t) for t, v in sorted(d.items()) if v)
            nb = '' if isinstance(d, str) else str(sum(d.values()))
            lignes += '<tr><td>%s</td><td style="text-align:left">%s</td><td style="text-align:left">%s</td><td>%s</td></tr>' % (b['nom'] if i == 0 else '', n, t_, nb)
    return '<h2 style="margin-top:8mm">Programme par bâtiment et par niveau</h2><table class="t" style="width:200mm"><tr><th>Bâtiment</th><th style="text-align:left">Niveau</th><th style="text-align:left">Logements</th><th>Nombre</th></tr>%s</table>' % lignes

def tableau(c):
    rows = ''.join('<tr><td>%s%s</td><td>%d</td><td>%d m²</td><td>%d m²</td><td>%d</td></tr>' % (t, ' duplex' if (t == 'T4' and c['duplex']) else '', v, SHAB[t], SHAB[t] * v, REQ[t] * v) for t, v in c['lg'].items() if v)
    tot = '<tr class="tot"><td>Total</td><td>%d</td><td></td><td>%d m²</td><td>%d</td></tr>' % (c['n'], c['shab'], c['req'])
    t1 = '<table class="t"><tr><th>Typologie</th><th>Nombre</th><th>SHAB cible</th><th>SHAB totale</th><th>Places</th></tr>%s%s</table>' % (rows, tot)
    pl = c['pos'] + c['cand']
    t2 = ('<table class="t" style="margin-top:5mm"><tr><th>Opération</th><th></th></tr>'
          '<tr><td>Nombre de logements</td><td>%d</td></tr><tr><td>Surface habitable (SHAB)</td><td>%d m²</td></tr><tr><td>Surface de plancher estimée</td><td>%d m²</td></tr>'
          '<tr><td>Emprise bâtie</td><td>%d m²</td></tr><tr><td>Places de stationnement (%d requises)</td><td>%d dont %d PMR</td></tr>'
          '<tr><td>Ascenseurs · logements accessibles</td><td>%d · %d / %d</td></tr><tr><td>Espaces en pleine terre</td><td>%d %% du terrain</td></tr></table>') % (
          c['n'], c['shab'], round(c['sdp'], -1), round(c['emprise'], -1), c['req'], pl, c['pmr'], c['asc'], c['n'], c['n'], round(c['pt']))
    return t1 + t2

LEG_PLAN = '''<div class="leg" style="margin-top:4mm"><div><span style="background:#f7d9a6"></span>T1</div><div><span style="background:#cfe1f6"></span>T2</div>
<div><span style="background:#f4c6c0"></span>T3</div><div><span style="background:#e3f1dc"></span>Varangue</div><div><span style="background:#eeeeee"></span>Coursive</div>
<div><span style="background:#ffe9a8"></span>Ascenseur</div><div><span style="background:#fff"></span>Place de stationnement</div><div><span style="background:#cbd6ec"></span>Place PMR</div>
<div><span style="background:#f3cdc7;border-color:#c0392b"></span>PPRN zone R1</div></div>'''

def panneau(c, quoi):
    lg = c['lg']; mix = ' · '.join('%d %s' % (v, t) for t, v in lg.items() if v)
    return ('<div class="fig" style="left:252mm;top:4mm;width:132mm"><h2>%s · %s</h2>%s'
            '<p class="chiffres" style="margin-top:4mm"><b>Logements</b>%d (%s)<br><b>Stationnement</b>%d places<br><b>Accessibilité</b>%d ascenseurs, tous les logements</p>%s</div>') % (
            c['nom'], c['titre'], quoi, c['n'], mix, c['pos'] + c['cand'], c['asc'], LEG_PLAN)

for k in (1, 2, 3):
    c = SC[k]
    page('%s · Plan masse' % c['nom'], '<div class="fig" style="left:0;top:0">%s</div><div class="fig" style="left:252mm;top:4mm;width:132mm"><h2>%s · %s</h2><h3>Intentions</h3><ul>%s</ul></div>' % (
        plan_masse(c), c['nom'], c['titre'], ''.join('<li>%s</li>' % s for s in c['intention'])), 'ECHELLE 1/400')
    rez = {1: '<p>Stationnement sous B1 et B2 (rez-de-chaussée sur poteaux), rangée dans la cour et poche près de B3 ; B3 accueille deux T2 de plain-pied et son hall.</p><p>Halls et noyaux (escalier + ascenseur) côté entrée ; escaliers de secours aux extrémités.</p>',
           2: '<p>Le socle de B1 et B2 forme un stationnement couvert continu, desservi par deux allées depuis le chemin Grand Canal ; locaux vélos et ordures ménagères au pied du patio.</p><p>B3 accueille deux T2 de plain-pied et son hall ; la poche de B3 complète le stationnement.</p>',
           3: '<p>Même socle qu\'au scénario 2. Le rez-de-chaussée de B3 passe en stationnement (%d places) de part et d\'autre de son hall.</p>' % n_b3}[k]
    page('%s · Plan du rez-de-chaussée' % c['nom'], '<div class="fig" style="left:0;top:0">%s</div>%s' % (plan_svg(c, 0), panneau(c, rez)), 'ECHELLE 1/400')
    et = {1: '<p>Étage courant (niveau 1) : coursives au nord, varangues au sud ; T1, T2 et T3 traversants.</p>',
          2: '<p>Étage courant (niveau 1) : B1 et B2 se font face par leurs coursives, de part et d\'autre du patio planté. Le noyau commun relie les deux bâtiments.</p>',
          3: '<p>Niveau des combles : T1 et T2 sous un toit à deux pans, desservis par la coursive et éclairés par des lucarnes. Les niveaux 1 et 2 sont ceux du scénario 2 (sans duplex).</p>'}[k]
    page('%s · Plan %s' % (c['nom'], 'type étages' if k < 3 else 'des combles'), '<div class="fig" style="left:0;top:0">%s</div>%s' % (plan_svg(c, 1, combles=(k == 3)), panneau(c, et)), 'ECHELLE 1/400')
    if c['duplex']:
        rep = {1: 'trois T2 de B1', 2: 'cinq T2 (trois dans B1, deux dans B2)'}[k]
        n2 = ("<p>Niveau 2 : même trame que le niveau 1 ; %s deviennent l'étage bas de T4 en duplex (séjour, cuisine, une chambre, salle d'eau), "
              "desservi par la coursive et l'ascenseur. Les autres chambres sont sous les combles, éclairées par des lucarnes.</p>") % rep
        page('%s · Plan du niveau 2' % c['nom'], '<div class="fig" style="left:0;top:0">%s</div>%s' % (plan_n2_svg(c), panneau(c, n2).replace('<div><span style="background:#f4c6c0"></span>T3</div>', '<div><span style="background:#f4c6c0"></span>T3</div><div><span style="background:#d9ccf0"></span>T4 duplex (étage bas)</div>')), 'ECHELLE 1/400')
    page('%s · Surfaces et coupe' % c['nom'], '<div style="display:flex;gap:12mm"><div style="width:150mm"><h2>Tableau des surfaces</h2>%s<p style="font-size:8.5pt;color:#555;margin-top:3mm">SHAB : surfaces cibles SIDR (T1 35, T2 54, T3 68, T4 81 m² ; T4 duplex 84 m²). Surface de plancher estimée à SHAB × 1,15.</p></div>'
         '<div style="padding-top:2mm"><h2>Coupe type</h2>%s<p style="font-size:8.5pt;color:#555">Coupe transversale à mi-longueur de B1, du nord au sud ; sol d\'après le LiDAR HD.</p>%s</div></div>' % (tableau(c), coupe(c), programme(c)), 'COUPE 1/300')

# synthèse
rows = ''
for lab, f in [('Logements', lambda c: '%d' % c['n']), ('T1 · T2 · T3 · T4', lambda c: ' · '.join(str(c['lg'][t]) for t in ('T1', 'T2', 'T3', 'T4'))),
               ('Surface habitable', lambda c: '%d m²' % c['shab']), ('Surface de plancher estimée', lambda c: '%d m²' % round(c['sdp'], -1)),
               ('Hauteur', lambda c: 'R+2 + combles'), ('Places de stationnement', lambda c: '%d / %d requises' % (c['pos'] + c['cand'], c['req'])),
               ('Ascenseurs', lambda c: '%d' % c['asc']), ('Pleine terre', lambda c: '%d %%' % round(c['pt']))]:
    rows += '<tr><td>%s</td>%s</tr>' % (lab, ''.join('<td>%s</td>' % f(SC[k]) for k in (1, 2, 3)))
SYN_IMG = ''.join('<div style="text-align:center">%s<div class="cap" style="margin-top:1mm">%s · %s</div></div>' % (plan_masse(SC[k]).replace('width="%.1fmm" height="%.1fmm"' % (WX * 1000 / 400, WZ * 1000 / 400), 'width="118mm" height="124mm"'), SC[k]['nom'], SC[k]['court']) for k in (1, 2, 3))
page('Synthèse', '''<div style="display:flex;gap:10mm"><div><h2>Synthèse des scénarios</h2>
<table class="t" style="width:150mm;font-size:10pt"><tr><th>Scénario</th><th>1 · trois bâtiments</th><th>2 · patio sur dalle</th><th>3 · capacité maximale</th></tr>%s</table>
<div style="width:150mm;margin-top:7mm">
<p><b>Scénario 1</b> : la solution la plus simple à réaliser ; trois bâtiments autonomes, chacun avec son accès, son noyau et son ascenseur.</p>
<p><b>Scénario 2</b> : le stationnement regroupé sous un patio planté donne un cœur d'îlot plus généreux et moins de voirie, avec deux ascenseurs pour l'ensemble.</p>
<p><b>Scénario 3</b> : la capacité maximale autorisée par le PLU, en occupant les combles des trois bâtiments.</p>
<p style="margin-top:6mm">Les trois scénarios respectent la hauteur R+2 + combles du secteur Ub1, laissent libre la zone R1 du PPRN et rendent tous les logements accessibles.</p></div></div><div style="display:grid;grid-template-columns:108mm 108mm;gap:4mm">%s</div></div>''' % (rows, SYN_IMG))

out = os.path.join(V7, 'rapport-v7.html')
open(out, 'w', encoding='utf-8').write('<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Grand Canal · étude de capacité · v7</title><style>%s</style></head><body>%s</body></html>' % (CSS, '\n'.join(pages)))
json.dump({k: {kk: (vv if not isinstance(vv, float) else round(vv, 1)) for kk, vv in c.items() if kk in ('n', 'lg', 'req', 'pos', 'cand', 'pmr', 'shab', 'sdp', 'emprise', 'pt', 'asc')} for k, c in SC.items()}, open(os.path.join(V7, 'chiffres-v7.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(out, len(pages), 'pages')
