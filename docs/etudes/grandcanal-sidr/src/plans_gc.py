# Plan masse coloré 1/500 du rapport Grand Canal : orthophoto IGN (Géoplateforme, EPSG:2975, même calage que ppr_ind1 / topo_overlay_ind1)
# + calque SVG dans le repère maquette (x = E − E0, z = −(N − N0)), tout lu dans la planche BVE du projet (pcmi.json, result.json) et dans scenarios.json (voies du scénario retenu).
# Rien n'est inventé : les corps, les places, les voies, les portails et les portillons sont ceux du projet ; la zone R1 du PPRN est celle du WFS PEIGEO.
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gc_data as D, plan_couleur_ind1 as PC, ppr_ind1 as PP
from shapely.geometry import Polygon, LineString
P = PC.P; txt = PC.txt

SCEN = os.environ.get('GC_SCENARIOS', 'C:/GITHUB/code-runner/docs/bve-pro/planches/grandcanal-v47r-niveau0/scenarios.json')

def build(out_svg, scen='2', ortho_name='plan_ortho.jpg', W=118.0, H=100.0, data=None):
    S = D; lot = Polygon(S.LOT); b = lot.bounds; cx, cz = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    ok = PC.fetch_ortho(cx, cz, os.path.join(D.OUT, ortho_name), S)
    meta = json.load(open(os.path.join(D.OUT, ortho_name + '.json'))); Wm, Hm = meta['W'] * meta['mpp'], meta['H'] * meta['mpp']; X0, Z0 = meta['cx'] - Wm / 2, meta['cz'] - Hm / 2
    xv, zv = cx - W / 2, cz - H / 2
    if data: SC = {'portillons': data['portillons']}; sc = {'voies': data['voies'], 'portails': data['portails']}
    else: SC = json.load(open(SCEN, encoding='utf-8')); sc = SC['scenarios'][scen]
    Z = PP.zones(); r1 = Z.get('R1')
    E = ['<image href="%s" x="%.2f" y="%.2f" width="%.2f" height="%.2f" preserveAspectRatio="none"/>' % (ortho_name, X0, Z0, Wm, Hm)]
    E.append('<defs><pattern id="r1h" width="1.4" height="1.4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="1.4" stroke="#e23b2e" stroke-width="0.28"/></pattern></defs>')
    def path(g):
        d = ''
        for pg in (g.geoms if hasattr(g, 'geoms') else [g]):
            if pg.geom_type != 'Polygon' or pg.area < 0.5: continue
            d += 'M' + ' L'.join('%.2f,%.2f' % p for p in pg.exterior.coords) + ' Z '
        return d
    if r1 is not None and not r1.is_empty:
        E.append('<path d="%s" fill="#e23b2e" fill-opacity="0.22"/><path d="%s" fill="url(#r1h)" fill-opacity="0.95" stroke="#e23b2e" stroke-width="0.25" stroke-dasharray="1.2 0.8"/>' % (path(r1), path(r1)))
    E.append('<polygon points="%s" fill="#ffffff" fill-opacity="0.10" stroke="#ff8a1f" stroke-width="0.8"/>' % P(S.LOT))
    if S.ENV: E.append('<polygon points="%s" fill="none" stroke="#ffe29a" stroke-width="0.3" stroke-dasharray="1.8 1"/>' % P(S.ENV))
    # voies du scénario (largeur 5,00 m, double sens : valeur « à valider » du squelette BVE)
    for v in sc['voies']:
        E.append('<polyline points="%s" fill="none" stroke="#f2f2f2" stroke-opacity="0.6" stroke-width="5" stroke-linecap="butt" stroke-linejoin="round"/>' % P(v['pts']))
        E.append('<polyline points="%s" fill="none" stroke="#333" stroke-width="0.2" stroke-dasharray="1.6 1.2"/>' % P(v['pts']))
    if data and data.get('mur'):
        E.append('<polyline points="%s" fill="none" stroke="#fff" stroke-width="1.3" stroke-linecap="round"/><polyline points="%s" fill="none" stroke="#6b4a2b" stroke-width="0.9" stroke-linecap="round"/>' % (P(data['mur']), P(data['mur'])))
    # places posées (RDC sur poteaux de B1 et B2, poche extérieure)
    for p in S.V['parks']:
        E.append('<polygon points="%s" fill="#3d3d3d" fill-opacity="0.38" stroke="none"/>' % P(p['poly']))
        for s in p['stalls']: E.append('<polygon points="%s" fill="%s" fill-opacity="0.7" stroke="#fff" stroke-width="0.12"/>' % (P(s['ring']), '#2f78c8' if s.get('pmr') else '#ffffff'))
    # corps
    for bl in S.BLOCKS:
        col = '#c7663b' if bl['nlev'] >= 3 else '#d9a23b'
        E.append('<polygon points="%s" fill="%s" fill-opacity="0.5" stroke="#2b1a0c" stroke-width="0.4"/>' % (P(bl['fp']), col))
        pg = Polygon(bl['fp']); c = pg.centroid; ang = bl['az'] - 90; ang = ang if abs(ang) < 90 else ang + 180
        nL = S.F['batiments'] and next((x['totaux']['nLogts'] for x in S.F['batiments'] if x['name'] == bl['name']), None)
        lab = '%s · R+%d%s' % (bl['name'].upper(), bl['nlev'] - 1 + (0 if 'B3' in bl['name'] else 0), (' · %d logts' % nL) if nL else '')
        E.append(txt(c.x, c.y, lab, 1.7, rot=ang))
    # arbres abattus
    felled = [t for t in S.Q['trees'] if t.get('felled')]
    for t in felled:
        r = 0.9; E.append('<g stroke="#e23b2e" stroke-width="0.35"><line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f"/><line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f"/></g>' % (t['x'] - r, t['z'] - r, t['x'] + r, t['z'] + r, t['x'] - r, t['z'] + r, t['x'] + r, t['z'] - r))
    # portails véhicules et portillons piétons
    cen = lot.centroid
    def tri(pt, col, lab, dz=0):
        ix, iz = cen.x - pt[0], cen.y - pt[1]; L = math.hypot(ix, iz) or 1; ix, iz = ix / L, iz / L; px, pz = -iz, ix
        tip = (pt[0] + ix * 1.2, pt[1] + iz * 1.2); b1 = (pt[0] - ix * 2.4 + px * 1.6, pt[1] - iz * 2.4 + pz * 1.6); b2 = (pt[0] - ix * 2.4 - px * 1.6, pt[1] - iz * 2.4 - pz * 1.6)
        E.append('<polygon points="%s" fill="%s" stroke="#fff" stroke-width="0.25"/>' % (P([tip, b1, b2]), col))
        E.append(txt(pt[0] - ix * 4.6, pt[1] - iz * 4.6 + dz, lab, 1.3, color=col, weight=700))
    for i, p in enumerate(sc['portails']): tri(p, '#c0392b', 'PORTAIL ' + ('NMS'[i] if len(sc['portails']) == 3 else ('N', 'M')[i] if len(sc['portails']) == 2 else 'M'))
    for k, p in SC['portillons'].items(): tri(p, '#1f5fa8', 'portillon ' + k)
    # nord, échelle
    nx, nz = xv + W - 7, zv + 9
    E.append('<g transform="translate(%.2f,%.2f)"><path d="M0,-4 L1.6,2 L0,1 L-1.6,2 Z" fill="#fff" stroke="#111" stroke-width="0.2"/>%s</g>' % (nx, nz, txt(0, 5.2, 'N', 1.8)))
    sx, sz = xv + W - 30, zv + H - 5
    E.append('<rect x="%.2f" y="%.2f" width="27" height="6" fill="#fff" fill-opacity="0.88"/>' % (sx - 2, sz - 3.4))
    for i in range(4): E.append('<rect x="%.2f" y="%.2f" width="5" height="0.9" fill="%s" stroke="#111" stroke-width="0.12"/>' % (sx + 5 * i, sz, '#111' if i % 2 == 0 else '#fff'))
    E.append('<g font-size="1.3" fill="#111"><text x="%.2f" y="%.2f" text-anchor="middle">0</text><text x="%.2f" y="%.2f" text-anchor="middle">10</text><text x="%.2f" y="%.2f" text-anchor="middle">20 m</text></g>' % (sx, sz - 0.7, sx + 10, sz - 0.7, sx + 20, sz - 0.7))
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="%.2f %.2f %.2f %.2f" font-family="Helvetica, Arial, sans-serif" preserveAspectRatio="xMidYMid slice">'
           '<clipPath id="cvp"><rect x="%.2f" y="%.2f" width="%.2f" height="%.2f"/></clipPath><g clip-path="url(#cvp)">%s</g></svg>') % (xv, zv, W, H, xv, zv, W, H, ''.join(E))
    open(out_svg, 'w', encoding='utf-8').write(svg)
    return dict(ar=W / H, felled=len(felled), ortho=ok)

if __name__ == '__main__':
    print(build(os.path.join(D.OUT, 'plan_couleur.svg')))
