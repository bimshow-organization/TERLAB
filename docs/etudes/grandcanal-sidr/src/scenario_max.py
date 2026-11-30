# Scénario max (décisions du 04/11/2026) : R+2 + combles en NIVEAU EN PLUS, B3 monté en R+2 + combles, déficit de places chiffré seulement.
# Deux formes comparées (même accès) : « deux pans + lucarnes » (croquis de Mathias) et « mansart ». Côté accès, le toit est ARRÊTÉ AU NU DU MUR
# (égout au plafond PLU sur le mur) : la coursive des combles est à l'air libre, une lucarne-porte par logement ; côté varangue, lucarnes à l'aplomb du mur.
# Estimation par gabarit sur la géométrie du projet retenu (planche BVE) : le moteur houseg ne pose pas encore les combles (lot L3 du plan d'intégration).
# Lu dans la planche : profondeurs coursive / logement / varangue (coupes dessinées), niveaux, hauteur d'étage, logements et SHAB par niveau.
# Lu dans la règle : égout (plu.hMax), faîtage (plu.hMaxFaitage), ascenseur (pmr.ascenseurObligatoireAuDessusDeNEtages).
# Hypothèses (écrites dans la page) : complexe de toiture 0,25 m ; lucarnes sur 1/2 de la façade côté varangue et 1/3 côté accès ; brisis 75°, terrasson 12° ;
# même trame que le niveau courant ; SHAB au-dessus de 1,80 m ; types d'après les cibles SIDR à 3 m² près.
import os, re, json, math
from shapely.geometry import Polygon, LineString

SIDR = {'T1': 35, 'T2': 54, 'T3': 68, 'T4': 81}
TOL = 3.0
E_TOIT = 0.25
LUC_V, LUC_C = 0.5, 1 / 3                 # part de la longueur de façade sous lucarne : côté varangue, côté accès
H_LUC = 2.40                              # hauteur libre sous lucarne au droit du mur
BRISIS = 75.0; TERRASSON = 12.0
H_SHAB, H_PIECE, H_PASSAGE, L_PASSAGE = 1.80, 2.20, 2.00, 1.20
FORMES = ('lucarnes', 'mansart')
TITRES = {'lucarnes': 'Deux pans + lucarnes', 'mansart': 'Mansart', 'deux-pans': 'Deux pans sans lucarne'}

def f1(x): return ('%.1f' % x).replace('.', ',')
def f2(x): return ('%.2f' % x).replace('.', ',')

def profondeurs(pieces, key):
    """(coursive, logement, varangue) lus sur la cote de la coupe transversale dessinée par la planche."""
    s = open(os.path.join(pieces, 'dessin-v1-%s-coupe.svg' % key), encoding='utf-8').read()
    v = [float(x.replace(',', '.')) for x in re.findall(r'>(\d{1,2},\d{2})<', s)]
    return v[0], v[1], v[2]

def profil(forme, x0, D, E, H):
    """Contour extérieur du toit de x0 (nu du mur côté accès) à D (bord de la varangue), cotes au-dessus du sol fini."""
    L = D - x0
    if forme in ('lucarnes', 'deux-pans'):
        return [(x0, E), (x0 + L / 2, H), (D, E)], {'pente': math.degrees(math.atan((H - E) / (L / 2)))}
    t, k = math.tan(math.radians(TERRASSON)), 1 / math.tan(math.radians(BRISIS))
    B = (H - t * L / 2 - t * k * E) / (1 - t * k); r = (B - E) * k
    return [(x0, E), (x0 + r, B), (x0 + L / 2, H), (D - r, B), (D, E)], {'brisis': BRISIS, 'terrasson': TERRASSON, 'cote_brisis': B}

def sous_toit(pts, z0):
    outer = Polygon([(pts[0][0], z0)] + pts + [(pts[-1][0], z0)])
    return outer.buffer(-E_TOIT, join_style=2).union(Polygon([(pts[0][0], z0), (pts[-1][0], z0), (pts[-1][0], z0 + 0.01), (pts[0][0], z0 + 0.01)])).intersection(outer)

def hauteur(inner, z0, x):
    g = inner.intersection(LineString([(x, z0), (x, z0 + 20)]))
    return 0.0 if g.is_empty else g.bounds[3] - z0

def largeur(inner, z0, x0, x1, h, pas=0.01):
    n = 0; x = x0 + pas / 2
    while x < x1:
        if hauteur(inner, z0, x) >= h: n += 1
        x += pas
    return n * pas

def type_de(shab):
    t = None
    for k in ('T1', 'T2', 'T3', 'T4'):
        if shab >= SIDR[k] - TOL: t = k
    return t or 'T1'

def places_sidr(t): return 1 if t in ('T1', 'T2') else 2

def calcul(scen, regles):
    plu = regles['plu']; E, H = float(plu['hMax']), float(plu['hMaxFaitage'])
    asc_n = regles.get('pmr', {}).get('ascenseurObligatoireAuDessusDeNEtages', 3)
    lg = {b['name']: b for b in scen.LG['blocs']}
    bats = []
    for b in scen.BLOCKS:
        key = 'Bt' + b['name'].replace('Bât.', '').strip()
        c, d, v = profondeurs(scen.PIECES, key)
        niv = next(x for x in scen.F['batiments'] if x['name'] == b['name'])['niveaux']
        haut = [n for n in niv if sum(n['logements'].values())][-1]          # niveau courant le plus haut = trame des combles
        pt = lg[b['name']]['resume']['parType']
        logs = [(t, pt[t]['shabMoy']) for t, n in sorted(haut['logements'].items()) for _ in range(n)]
        bats.append(dict(name=b['name'], key=key, c=c, d=d, v=v, D=c + d + v, len=b['len'], z0=3 * b['hEtage'], hEtage=b['hEtage'], nlev=b['nlev'],
                         logs=logs, ajout_r2=list(logs) if b['nlev'] < 3 else []))
    out = {'E': E, 'H': H, 'asc_n': asc_n, 'formes': {}, 'bats': bats}
    for forme in ('deux-pans',) + FORMES:
        F = {'bats': [], 'ajout': {}, 'shab': 0.0, 'places_sup': 0}
        for bt in bats:
            c, d, z0 = bt['c'], bt['d'], bt['z0']
            pts, par = profil(forme, c, bt['D'], E, H)
            inner = sous_toit(pts, z0); xr = c + (bt['D'] - c) / 2
            dead_c = (xr - c) - largeur(inner, z0, c, xr, H_SHAB)            # bande sous 1,80 m le long du mur côté accès
            dead_v = (c + d - xr) - largeur(inner, z0, xr, c + d, H_SHAB)    # et le long du mur côté varangue
            lc, lv = (LUC_C, LUC_V) if forme == 'lucarnes' else (0, 0)
            w18 = d - (1 - lc) * dead_c - (1 - lv) * dead_v
            w22_entre = largeur(inner, z0, c, c + d, H_PIECE)
            wv = largeur(inner, z0, c + d, bt['D'], H_PIECE)                  # varangue sous le toit des combles
            fr = w18 / d
            comb = [(type_de(s * fr), s * fr) for _, s in bt['logs']]
            r2 = [(t, s) for t, s in bt['ajout_r2']]
            for t, _ in r2 + comb: F['ajout'][t] = F['ajout'].get(t, 0) + 1
            F['shab'] += sum(s for _, s in r2 + comb); F['places_sup'] += sum(places_sidr(t) for t, _ in r2 + comb)
            z_luc = z0 + H_LUC + E_TOIT
            F['bats'].append(dict(name=bt['name'], pts=pts, par=par, inner=inner, xr=xr, dead_c=dead_c, dead_v=dead_v, w18=w18, w22_entre=w22_entre,
                                  wv=wv, fr=fr, comb=comb, r2=r2, sommet=max(p[1] for p in pts), egout=E, z_luc=z_luc))
        out['formes'][forme] = F
    return out

def bilan(M, scen):
    T0 = dict(scen.T['logements']); n0 = sum(T0.values()); req0 = sum(places_sidr(t) * n for t, n in T0.items())
    res = {}
    for forme, F in M['formes'].items():
        T = dict(T0)
        for t, n in F['ajout'].items(): T[t] = T.get(t, 0) + n
        n = sum(T.values()); req = req0 + F['places_sup']
        res[forme] = dict(T=T, n=n, ajout=n - n0, req=req, plu=n, places=scen.places, deficit=max(0, req - scen.places),
                          shab_ajout=F['shab'], pmr=math.ceil(0.05 * req))
    return res, dict(T=T0, n=n0, req=req0, places=scen.places)


# ── dessin : deux coupes types côte à côte, à l'échelle ──
def svg_coupes(M, bat='Bât. B1', w=1180, h=470):
    S = 27.0; base = h - 58
    bt = next(b for b in M['bats'] if b['name'] == bat)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="100%%" font-family="Arial, sans-serif">' % (w, h),
           '<defs><pattern id="hs" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="#d08a1e" stroke-width="1.6"/></pattern></defs>']
    for i, forme in enumerate(FORMES):
        F = next(b for b in M['formes'][forme]['bats'] if b['name'] == bat)
        ox = 20 + i * w / 2; X = lambda x, ox=ox: ox + 100 + x * S; Y = lambda z: base - z * S
        c, d, D, z0 = bt['c'], bt['d'], bt['D'], bt['z0']
        g = []
        tit = ('%s · pente %s°' % (TITRES[forme], f1(F['par']['pente']))) if forme == 'lucarnes' else ('Mansart · brisis %d° jusqu’à +%s, terrasson %d°' % (F['par']['brisis'], f2(F['par']['cote_brisis']), F['par']['terrasson']))
        g.append('<text x="%.1f" y="18" font-size="14.5" font-weight="bold" fill="#222">%s</text>' % (ox, tit))
        for z, lab in ((M['E'], 'égout max. %s m (Ub1)' % f1(M['E'])), (M['H'], 'faîtage max. %s m (Ub1)' % f1(M['H']))):
            g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#c0392b" stroke-dasharray="6 4" stroke-width="1"/>' % (X(-0.6), Y(z), X(D + 0.6), Y(z)))
            g.append('<text x="%.1f" y="%.1f" font-size="9.5" fill="#c0392b">%s</text>' % (X(D + 0.5), Y(z) + 3, lab))
        g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#555" stroke-width="1.2"/>' % (X(-0.6), Y(0), X(D + 0.6), Y(0)))
        for k in range(4):
            z = k * bt['hEtage']
            if k: g.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#333"/>' % (X(0), Y(z), D * S, 0.2 * S))
            lab = ['RDC · stationnement', 'R+1 · +%s' % f2(z), 'R+2 · +%s' % f2(z), 'Combles · +%s' % f2(z)][k]
            g.append('<text x="%.1f" y="%.1f" font-size="9.5" fill="%s" text-anchor="end" font-weight="%s">%s</text>' % (X(0) - 6, Y(z) - 4, '#b5651d' if k == 3 else '#333', 'bold' if k == 3 else 'normal', lab))
        for xw in (c, c + d):
            g.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#777"/>' % (X(xw) - 0.1 * S, Y(z0), 0.2 * S, (z0 - 0.2) * S))
        for xp in (0, c + d + bt['v']):   # poteaux / garde-corps des coursives et varangues inférieures
            for k in (1, 2, 3):
                g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#999" stroke-width="1"/>' % (X(xp), Y(k * bt['hEtage']) - 0.2 * S, X(xp), Y(k * bt['hEtage'] + 1.0)))
        # surface des combles au-dessus de 1,80 m : entre lucarnes (plein) et sous lucarne (hachuré)
        x18a, x18b = c + F['dead_c'], c + d - F['dead_v']
        g.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#f6e7a8"/>' % (X(x18a), Y(z0 + H_SHAB), (x18b - x18a) * S, H_SHAB * S))
        if forme == 'lucarnes':
            for xa, xb in ((c, x18a), (x18b, c + d)):
                g.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="url(#hs)"/>' % (X(xa), Y(z0 + H_SHAB), (xb - xa) * S, H_SHAB * S))
        # toit principal
        g.append('<polyline points="%s" fill="none" stroke="#222" stroke-width="2.4"/>' % ' '.join('%.1f,%.1f' % (X(x), Y(z)) for x, z in F['pts']))
        for pg in getattr(F['inner'], 'geoms', [F['inner']]):
            ix, iz = pg.exterior.xy
            g.append('<polygon points="%s" fill="none" stroke="#aaa" stroke-width="0.7"/>' % ' '.join('%.1f,%.1f' % (X(x), Y(z)) for x, z in zip(ix, iz)))
        if forme == 'lucarnes':   # lucarnes à l'aplomb des murs (orange) : front vertical, toit plat jusqu'au pan
            pts = F['pts']; pente = math.tan(math.radians(F['par']['pente'])); zl = F['z_luc']
            xc = pts[0][0] + (zl - M['E']) / pente; xv = pts[-1][0] - (zl - M['E']) / pente
            g.append('<polyline points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="none" stroke="#e8921c" stroke-width="3" stroke-dasharray="7 4"/>' % (X(c), Y(M['E']), X(c), Y(zl), X(xc), Y(zl)))
            g.append('<polyline points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="none" stroke="#e8921c" stroke-width="3"/>' % (X(c + d), Y(z0 + 0.6), X(c + d), Y(zl), X(xv), Y(zl)))
            g.append('<text x="%.1f" y="%.1f" font-size="9" fill="#b5651d" text-anchor="middle">lucarne-porte (1 par logement)</text>' % (X(c) - 4, Y(zl) - 6))
            g.append('<text x="%.1f" y="%.1f" font-size="9" fill="#b5651d" text-anchor="middle">lucarne (1/2 de la façade)</text>' % (X(c + d) + 6, Y(zl) - 6))
        # coursive des combles à l'air libre
        g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#999" stroke-width="1"/>' % (X(0), Y(z0), X(0), Y(z0 + 1.0)))
        g.append('<text x="%.1f" y="%.1f" font-size="8.5" fill="#555" text-anchor="middle">coursive</text><text x="%.1f" y="%.1f" font-size="8.5" fill="#555" text-anchor="middle">à l’air libre</text>' % (X(c / 2), Y(z0 + 1.6), X(c / 2), Y(z0 + 1.25)))
        yy = Y(M['H']) - 16; acc = 0
        for lab, dx in (('coursive', c), ('logement', d), ('varangue', bt['v'])):
            g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#999"/><line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#999"/>' % (X(acc), yy, X(acc + dx), yy, X(acc), yy - 3, X(acc), yy + 3))
            g.append('<text x="%.1f" y="%.1f" font-size="9" fill="#555" text-anchor="middle">%s %s</text>' % (X(acc + dx / 2), yy - 4, lab, f2(dx)))
            acc += dx
        txt = ['SHAB (≥ 1,80 m) : %s m de profondeur moyenne sur %s, soit %d %%' % (f2(F['w18']), f2(d), round(100 * F['fr'])),
               ('≥ 2,20 m entre lucarnes : %s m · sous lucarne : toute la profondeur' % f2(F['w22_entre'])) if forme == 'lucarnes' else ('≥ 2,20 m : %s m' % f2(F['w22_entre'])),
               'varangue sous les combles (≥ 2,20 m) : %s m' % f2(F['wv'])]
        for k, t in enumerate(txt):
            g.append('<text x="%.1f" y="%.1f" font-size="10.5" fill="#222">%s</text>' % (ox + 10, base + 20 + k * 13, t))
        out += g
    out.append('</svg>'); return '\n'.join(out)

if __name__ == '__main__':
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import gc_data as D
    R = json.load(open('C:/GITHUB/code-runner/data/collectif/regles/saint-andre-ub1-sidr.json', encoding='utf-8'))
    sc = D.Scen(D.PL); M = calcul(sc, R); B, B0 = bilan(M, sc)
    for forme, F in M['formes'].items():
        print('==', forme)
        for b in F['bats']: print(' ', b['name'], {k: round(b[k], 2) for k in ('dead_c', 'dead_v', 'w18', 'w22_entre', 'wv', 'fr', 'sommet', 'z_luc')}, b['par'],
                                  'combles', [(t, round(s, 1)) for t, s in b['comb']], 'R+2', [(t, round(s, 1)) for t, s in b['r2']])
        print('  bilan', B[forme])
    print('v5', B0)
    if len(sys.argv) > 1: open(sys.argv[1], 'w', encoding='utf-8').write(svg_coupes(M))
