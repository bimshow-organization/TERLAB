# Carte PPRN (zonage réglementaire BRGM 2026, PEIGEO enquete_2025_97409_ppr) sur l'orthophoto, calée sur la planche de l'ind 1 (assiette = pcmi.json → lot, lames du projet).
# Repère maquette : x = E − E0, z = −(N − N0) avec (E0, N0) = pcmi.json → origin (RGR92 UTM 40S, EPSG:2975). Même calage orthophoto que plan_couleur_ind1.py (plan_ortho.jpg + .json : cx, cz, mpp, W, H).
# Le zonage est lu dans src/_cache/ppr_wfs_large.json (WFS PEIGEO, bbox ≈ 2 km) ; absent → téléchargé.
import os, sys, json, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ind1_data as D
import plan_couleur_ind1 as PC
from pyproj import Transformer
from shapely.geometry import shape, Polygon, box
from shapely.ops import transform, unary_union

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '_cache'); os.makedirs(CACHE, exist_ok=True)
URL = 'http://peigeo.re:8080/geoserver/wfs?service=WFS&version=1.1.0&request=GetFeature&typeName=peigeo:enquete_2025_97409_ppr&outputFormat=application/json&srsName=EPSG:4326&bbox=55.640,-20.980,55.660,-20.962,EPSG:4326'
STY = {'R1': ('#d7301f', '#a50f15', 'R1 — aléa fort, interdiction'), 'R2': ('#f16913', '#b8470a', 'R2 — inondation + mouvement de terrain, interdiction'),
       'B2': ('#6baed6', '#2171b5', 'B2 — inondation + mouvement de terrain, prescriptions'), 'B2u': ('#9e9ac8', '#6a51a3', 'B2u — idem, secteur urbain, prescriptions'),
       'B3': ('#c7e9c0', '#41ab5d', 'B3 — inondation, aléa faible, prescriptions')}
ORDER = ['B3', 'B2', 'B2u', 'R2', 'R1']

def zones():
    f = os.path.join(CACHE, 'ppr_wfs_large.json')
    if not os.path.exists(f): open(f, 'wb').write(urllib.request.urlopen(URL, timeout=90).read())
    T = Transformer.from_crs('EPSG:4326', 'EPSG:2975', always_xy=True); o = D.ORIGIN
    loc = lambda x, y, z=None: (T.transform(x, y)[0] - o['E0'], -(T.transform(x, y)[1] - o['N0']))
    out = {}
    for ft in json.load(open(f, encoding='utf-8'))['features']:
        c = ft['properties'].get('code_degre')
        if c in STY: out.setdefault(c, []).append(transform(loc, shape(ft['geometry'])).buffer(0))
    return {c: unary_union(v) for c, v in out.items()}

def build(out_svg):
    Z = zones(); lot = Polygon(D.LOT)
    parts = D.R['division']['parts']; sidr = [Polygon(p['ring']) for p in parts if p['id'] != D.R['site']['id']]
    parcel = unary_union([lot] + sidr)
    meta = json.load(open(os.path.join(D.OUT, 'plan_ortho.jpg.json'))); Wm, Hm = meta['W'] * meta['mpp'], meta['H'] * meta['mpp']; X0, Z0 = meta['cx'] - Wm / 2, meta['cz'] - Hm / 2
    b = parcel.bounds; Wv, Hv = 150.0, 100.0; cx, cz = (b[0] + b[2]) / 2 + 4, (b[1] + b[3]) / 2 + 3; xv, zv = cx - Wv / 2, cz - Hv / 2; view = box(xv, zv, xv + Wv, zv + Hv)
    P = lambda pts: ' '.join('%.2f,%.2f' % (x, z) for x, z in pts)
    def path(g):
        d = ''
        for pg in (g.geoms if hasattr(g, 'geoms') else [g]):
            if pg.geom_type != 'Polygon' or pg.area < 0.5: continue
            d += 'M' + ' L'.join('%.2f,%.2f' % p for p in pg.exterior.coords) + ' Z '
            for h in pg.interiors: d += 'M' + ' L'.join('%.2f,%.2f' % p for p in h.coords) + ' Z '
        return d
    E = ['<image href="plan_ortho.jpg" x="%.2f" y="%.2f" width="%.2f" height="%.2f" preserveAspectRatio="none"/>' % (X0, Z0, Wm, Hm)]
    present = []; stats = {}
    for c in ORDER:
        if c not in Z: continue
        g = Z[c]; stats[c] = dict(parcelle=g.intersection(parcel).area, assiette=g.intersection(lot).area)
        gv = g.intersection(view)
        if gv.is_empty: continue
        present.append(c); fill, stroke, _ = STY[c]
        E.append('<path d="%s" fill="%s" fill-opacity="0.5" fill-rule="evenodd" stroke="%s" stroke-width="0.35"/>' % (path(gv), fill, stroke))
    for s in sidr: E.append('<polygon points="%s" fill="#fff" fill-opacity="0.12" stroke="#fff" stroke-width="0.5" stroke-dasharray="2 1.2"/>' % P(list(s.exterior.coords)))
    E.append('<polygon points="%s" fill="#ff8a1f" fill-opacity="0.10" stroke="#ff8a1f" stroke-width="0.9"/>' % P(D.LOT))
    for bl in D.BLOCKS: E.append('<polygon points="%s" fill="#fff" fill-opacity="0.55" stroke="#222" stroke-width="0.3"/>' % P(bl['fp']))
    halo = 'paint-order:stroke;stroke:#000;stroke-opacity:.75;stroke-width:0.7px;stroke-linejoin:round'
    c = lot.centroid; E.append('<text x="%.1f" y="%.1f" font-size="3.4" font-weight="700" fill="#ffb15c" text-anchor="middle" style="%s">Assiette FJT · %s m²</text>' % (c.x, lot.bounds[3] + 5, halo, '{:,.0f}'.format(lot.area).replace(',', ' ')))
    s0 = sidr[0].centroid; E.append('<text x="%.1f" y="%.1f" font-size="3" fill="#fff" text-anchor="middle" style="%s">lot SIDR</text>' % (s0.x, s0.y, halo))
    # légende
    seen = [c_ for c_ in ORDER[::-1] if c_ in present]; lx, ly = xv + 3, zv + 10
    E.append('<rect x="%.1f" y="%.1f" width="74" height="%.1f" fill="#fff" fill-opacity="0.93" stroke="#999" stroke-width="0.2"/>' % (lx - 1.5, ly - 6.5, 5.6 * len(seen) + 8.5))
    E.append('<text x="%.1f" y="%.1f" font-size="2.7" font-weight="700" fill="#222">PPRN Saint-André (BRGM 2026)</text>' % (lx, ly - 2.2))
    for i, c_ in enumerate(seen):
        fill, stroke, lab = STY[c_]; y = ly + 5.6 * i
        E.append('<rect x="%.1f" y="%.1f" width="5" height="3" fill="%s" fill-opacity="0.55" stroke="%s" stroke-width="0.2"/><text x="%.1f" y="%.1f" font-size="2.5" fill="#222">%s</text>' % (lx, y, fill, stroke, lx + 6.5, y + 2.6, lab))
    E.append('<g transform="translate(%.1f,%.1f)"><path d="M0,-6 L2.2,3 L0,1.2 L-2.2,3 Z" fill="#fff" stroke="#000" stroke-width="0.3"/><text y="8" font-size="3.2" fill="#fff" text-anchor="middle" style="%s">N</text></g>' % (xv + Wv - 7, zv + 9, halo))
    sx, sy = xv + Wv - 28, zv + Hv - 4
    E.append('<rect x="%.1f" y="%.1f" width="20" height="1.1" fill="#fff" stroke="#000" stroke-width="0.2"/><rect x="%.1f" y="%.1f" width="10" height="1.1" fill="#000"/><text x="%.1f" y="%.1f" font-size="2.6" fill="#fff" style="%s">0</text><text x="%.1f" y="%.1f" font-size="2.6" fill="#fff" text-anchor="end" style="%s">20 m</text>' % (sx, sy, sx, sy, sx, sy - 1, halo, sx + 20, sy - 1, halo))
    svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="%.2f %.2f %.2f %.2f" font-family="Helvetica, Arial, sans-serif"><clipPath id="cv"><rect x="%.2f" y="%.2f" width="%.2f" height="%.2f"/></clipPath><g clip-path="url(#cv)">%s</g></svg>' % (xv, zv, Wv, Hv, xv, zv, Wv, Hv, ''.join(E))
    open(out_svg, 'w', encoding='utf-8').write(svg)
    return dict(stats={k: {a: round(v) for a, v in d.items()} for k, d in stats.items()}, lot=round(lot.area), parcelle=round(parcel.area), ar=Wv / Hv)

if __name__ == '__main__':
    print(json.dumps(build(os.path.join(D.OUT, 'ppr_map_ind1.svg')), indent=1))
