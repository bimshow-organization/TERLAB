# Analyse du site — reportage photographique de Pierre (mgA, 04/10/2026) : plan de repérage sur l'orthophoto du rapport + planches de vignettes (A.3, A.4 de l'ind 1).
# Usage par le rapport : import photos_site_ind1 as PH ; PH.build() → dict(plan_svg, page1, page2, css, date, ...).
# Extraction (une fois, nécessite D:) : python -I -X utf8 src/photos_site_ind1.py --extract
#   → lit les EXIF (GPS, cap, date) des JPEG pleine qualité (lecture seule, aucun programme du dossier n'est lancé) et copie les JPEG compressés réduits dans report-ind1/photos/.
# Repère : maquette x = E − E0, z = −(N − N0), RGR92 UTM 40S (EPSG:2975), comme plan_couleur_ind1.py / topo_overlay_ind1.py.
# Calage du guide photo de Pierre (PDF rendu à 150 dpi, 2481 × 1754 px) sur l'orthophoto : affine mesurée sur 8 angles de bâtiments (photos/calage_guide_photo.json).
import os, sys, json, math, glob, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ind1_data as D
from shapely.geometry import Polygon
from shapely.ops import unary_union

PH_DIR = os.path.join(D.OUT, 'photos')
SRC = 'D:/2026/SEMAC FJT MILLE ROCHES/ETUD FAISA MILLE ROCHE/IMAGE JPEG/'
ORTHO = os.path.join(D.OUT, 'plan_ortho_photos.jpg')
ORTHO_META = dict(cx=-8, cz=-22, mpp=0.1, W=2400, H=2300)      # 240 × 230 m, mêmes source et calage que plan_ortho.jpg (A.2 / A.4), emprise élargie vers le nord et le sud
VIEW = (-102.0, -122.0, 204.0, 210.0)                           # x0, z0, largeur, hauteur (m) : 1/1000 sur A3 (1 m = 1 mm)
CONE_DEG, CONE_LEN = 60, 10.0
PIERRE = 'Photos : Pierre (mgA)'

# Points du guide, en pixels du guide rendu à 150 dpi (détection des pastilles par couleur, voir calage_guide_photo.json) ; cap = axe du triangle dessiné sur le guide (°, depuis le nord).
GUIDE = {'1': (875, 292, 197), '2': (984, 331, 243), '3': (711, 262, 126), '4': (822, 487, 14), '5': (1784, 824, 221), '6': (1566, 1122, 21), '7': (1541, 1136, 240), '8': (1401, 1234, 196),
         '9': (1455, 1347, 291), '10': (1321, 1381, 38), '11': (1201, 1395, 204), '12': (1218, 1358, 17), '13': (1118, 1298, 74), '14': (1065, 1305, 328), '15': (831, 1233, 62),
         '16': (832, 1055, 127), '17': (772, 791, 109), 'ESC1': (1383, 1512, 38), 'ESC2': (1378, 1451, 102), 'PANO': (1012, 1054, None)}
ARMOIRE_PX = (1425, 1193)
ESCALIER_PX = [(1413, 1471), (1473, 1482), (1510, 1505), (1545, 1529)]

POINTS16 = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE', 'S', 'SSO', 'SO', 'OSO', 'O', 'ONO', 'NO', 'NNO']
def pt16(b): return POINTS16[int(((b % 360) + 11.25) // 22.5) % 16]

# Légendes : (long pour la page 1, court pour la page 2). Direction = cap du guide (extérieur) ou cap EXIF (intérieur) ; rien n'est affirmé au-delà de ce qui se voit.
EXT = {
 '1': ('Voie au nord, loin du terrain : carrefour, passage piéton, maisons individuelles clôturées', 'Voie nord : carrefour, passage piéton, maisons clôturées'),
 '2': ('Voie au nord : murets, clôtures pleines et maisons individuelles', 'Voie nord : murets et clôtures pleines des maisons'),
 '3': ('Voie au nord : arrêt de bus, passage piéton, maisons individuelles', 'Voie nord : arrêt de bus, passage piéton'),
 '4': ('Rue au nord-ouest : mur de clôture voisin à gauche, bâtiment institutionnel au fond', 'Rue nord-ouest : mur voisin, bâtiment au fond'),
 '5': ('Chemin Mille Roches à l\'est : haie dense côté ravine, mur et portail vert d\'une propriété voisine', ''),
 '6': ('Friche vue depuis le chemin à l\'est : fourré dense en bord de voirie, bordure béton', ''),
 '7': ('Angle est de la friche : fourré de lianes ; armoire électrique (coffret gris) au pied d\'un mur de moellons', ''),
 '8': ('Carrefour au sud-est : chemin en pente, résidence collective voisine sur mur de moellons avec brise-vue', ''),
 '9': ('Carrefour au sud-est : mur de moellons de la résidence voisine ; friche arborée à droite', 'Carrefour sud-est : mur de moellons, friche à droite'),
 '10': ('Chemin à l\'est : muret de moellons et friche à gauche, haie de bambous dense à droite (talus)', ''),
 '11': ('Voie de desserte de la résidence collective au sud : façades bardées, stationnement', 'Voie de la résidence collective au sud'),
 '12': ('Limite sud : muret de moellons bas surmonté d\'un fourré dense de lianes et d\'arbustes', ''),
 '13': ('Limite sud-ouest : muret de moellons, bornes, arbres envahis de lianes', 'Limite sud-ouest : muret, arbres envahis de lianes'),
 '14': ('Voie au sud-ouest : muret de moellons en limite de friche, bornes, trottoir', ''),
 '15': ('Carrefour au sud-ouest : îlot planté d\'arbres, voirie large à marquage jaune', 'Carrefour sud-ouest : îlot planté, voirie large'),
 '16': ('Angle ouest de la parcelle : muret de moellons, bornes ; la friche dépasse le muret', ''),
 '17': ('Voie étroite à l\'ouest : clôtures grillagées et brise-vue vert de propriétés voisines', 'Voie ouest : clôtures grillagées et brise-vue'),
 'ESC1': ('Escalier public vu depuis la voie : marches et garde-corps dans le talus boisé', 'Escalier public : marches et garde-corps dans le talus boisé'),
 'ESC2': ('Escalier public : marches en béton, main courante métallique, talus boisé (bambous)', 'Escalier public : marches, main courante, talus boisé'),
}
INT = {
 'A': 'Friche : lianes et herbes hautes, arbres isolés ; toiture voisine au fond',
 'B': 'Buttes de lianes recouvrant le sol ; toit voisin à gauche',
 'C': 'Herbes hautes ; résidence collective visible au loin à gauche',
 'D': 'Lianes à hauteur d\'épaule, arbres isolés ; toits voisins à gauche',
 'E': 'Buttes de végétation dense, sol invisible',
 'F': 'Herbes et lianes denses ; toit rouge au loin',
 'G': 'Lianes et buttes ; végétation de bord de parcelle au fond',
 'H': 'Friche dense ; tuyau métallique cintré dans les lianes',
 'I': 'Grands arbres à droite ; résidence collective au fond',
 'J': 'Herbes hautes, bosquet de lianes ; toiture voisine à gauche',
 'K': 'Friche ; résidence collective visible au fond à droite',
 'L': 'Friche ; résidence collective visible au fond à gauche',
 'M': 'Friche, relief de montagne au fond',
 'N': 'Lianes et arbres envahis ; toitures blanches au fond',
}
PAGE1 = ['5', '6', '7', '8', '10', '12', '14', '16']
PAGE2_EXT = ['1', '2', '3', '4', '9', '11', '13', '15', '17', 'ESC1', 'ESC2']

def dm(t, ref): return (float(t[0]) + float(t[1]) / 60 + float(t[2]) / 3600) * (-1 if ref in 'SW' else 1)

# zones floutées (fractions de l'image : x0, y0, x1, y1) : plaques d'immatriculation lisibles ; décision de Mathias du 24/10 (photo 11 : 4×4, plaque arrière)
FLOUS = {'11': [(0.0, 0.88, 0.085, 0.985)]}
def flouter(n, im):
    from PIL import ImageFilter
    for x0, y0, x1, y1 in FLOUS.get(n, []):
        bx = (round(x0 * im.width), round(y0 * im.height), round(x1 * im.width), round(y1 * im.height))
        im.paste(im.crop(bx).filter(ImageFilter.GaussianBlur(max(4, (bx[3] - bx[1]) // 3))), bx[:2])
    return im

def extract():
    """Lit les EXIF des JPEG pleine qualité (D:, lecture seule) et copie les JPEG compressés réduits dans report-ind1/photos/."""
    from PIL import Image
    from pyproj import Transformer
    Image.MAX_IMAGE_PIXELS = None
    T = Transformer.from_crs('EPSG:4326', 'EPSG:2975', always_xy=True); o = D.ORIGIN; meta = {}
    os.makedirs(PH_DIR, exist_ok=True)
    for sub, pre in (('EXT', 'e'), ('INT', 'i')):
        for f in sorted(glob.glob(SRC + 'FULL/' + sub + '/*.jpg')):
            n = os.path.basename(f)[:-4]; im = Image.open(f); ex = im.getexif(); g = ex.get_ifd(0x8825); key = n if sub == 'EXT' else n
            if g:
                lat, lon = dm(g[2], g[1]), dm(g[4], g[3]); e, nn = T.transform(lon, lat)
                meta[n] = dict(lat=lat, lon=lon, x=round(e - o['E0'], 2), z=round(-(nn - o['N0']), 2), cap_exif=round(float(g.get(17, -1)), 1), err_m=round(float(g.get(31, -1)), 1),
                               date=str(ex.get_ifd(0x8769).get(36867)), dossier=sub)
            else: meta[n] = dict(dossier=sub)
            src = SRC + 'COMPRESSED/' + sub + '/' + n + '.jpg'; dst = os.path.join(PH_DIR, pre + n + '.jpg')
            c = Image.open(src); w = 3200 if n == 'PANO' else 1280 if (sub == 'EXT' and n in PAGE1) else 800     # affichage : 86 mm (page 1), 42 mm (page 2), 396 mm (panorama) sur A3 ; PDF < 25 Mo
            c = flouter(n, c.resize((w, round(c.height * w / c.width)), Image.LANCZOS)); c.save(dst, quality=82, optimize=True)
    json.dump(meta, open(os.path.join(PH_DIR, 'exif_photos.json'), 'w'), indent=1, ensure_ascii=False)
    print('EXIF :', len(meta), 'photos ; GPS :', sum('x' in v for v in meta.values()))

def fetch_ortho():
    m = ORTHO_META; meta = ORTHO + '.json'
    if os.path.exists(ORTHO) and os.path.exists(meta) and json.load(open(meta)) == m: return True
    o = D.ORIGIN; x0 = o['E0'] + m['cx'] - m['W'] * m['mpp'] / 2; x1 = o['E0'] + m['cx'] + m['W'] * m['mpp'] / 2; y0 = o['N0'] - m['cz'] - m['H'] * m['mpp'] / 2; y1 = o['N0'] - m['cz'] + m['H'] * m['mpp'] / 2
    u = ('https://data.geopf.fr/wms-r/wms?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=ORTHOIMAGERY.ORTHOPHOTOS&STYLES=&CRS=EPSG:2975&BBOX=%f,%f,%f,%f&WIDTH=%d&HEIGHT=%d&FORMAT=image/jpeg') % (x0, y0, x1, y1, m['W'], m['H'])
    try:
        d = urllib.request.urlopen(u, timeout=90).read()
        if d[:2] != b'\xff\xd8': raise ValueError('pas une image')
        open(ORTHO, 'wb').write(d); json.dump(m, open(meta, 'w')); return True
    except Exception as e:
        print('  ortho IGN indisponible (%s) : repli sur l\'image existante si présente' % e); return os.path.exists(ORTHO)

def load():
    cal = json.load(open(os.path.join(PH_DIR, 'calage_guide_photo.json'), encoding='utf-8')); A = cal['affine']['matrice_guide_px_vers_local_m']
    ex = json.load(open(os.path.join(PH_DIR, 'exif_photos.json'), encoding='utf-8'))
    g2l = lambda px, py: (A[0][0] * px + A[0][1] * py + A[0][2], A[1][0] * px + A[1][1] * py + A[1][2])
    return cal, ex, g2l

HALO = 'paint-order:stroke;stroke:#000;stroke-opacity:.85;stroke-linejoin:round'
def vec(b, L): return math.sin(math.radians(b)) * L, -math.cos(math.radians(b)) * L
def f2(x): return ('%.2f' % x).replace('.', ',')

def plan_svg(out_svg):
    cal, ex, g2l = load(); fetch_ortho(); m = ORTHO_META; Wm, Hm = m['W'] * m['mpp'], m['H'] * m['mpp']; X0, Z0 = m['cx'] - Wm / 2, m['cz'] - Hm / 2
    x0, z0, W, H = VIEW; E = ['<image href="plan_ortho_photos.jpg" x="%.2f" y="%.2f" width="%.2f" height="%.2f" preserveAspectRatio="none"/>' % (X0, Z0, Wm, Hm)]
    lot = Polygon(D.LOT); sidr = Polygon(D.R['division']['parts'][1]['ring']); parc = unary_union([lot, sidr])
    ring = lambda p: ' '.join('%.2f,%.2f' % xy for xy in p.exterior.coords)
    E.append('<polygon points="%s" fill="#fff" fill-opacity=".10" stroke="#fff" stroke-width=".5" stroke-dasharray="2 1.2"/>' % ring(sidr))
    E.append('<polygon points="%s" fill="#ff8a1f" fill-opacity=".16" stroke="#ff8a1f" stroke-width=".9"/>' % ring(lot))
    for g in (parc.geoms if hasattr(parc, 'geoms') else [parc]): E.append('<polygon points="%s" fill="none" stroke="#000" stroke-opacity=".55" stroke-width="2.1" stroke-linejoin="round"/><polygon points="%s" fill="none" stroke="#e53935" stroke-width="1.1" stroke-linejoin="round"/>' % (ring(g), ring(g)))
    txt = lambda x, z, s, size=3.4, col='#fff', anchor='middle', w=700: '<text x="%.2f" y="%.2f" font-size="%.1f" font-weight="%d" fill="%s" text-anchor="%s" style="%s;stroke-width:%.2fpx">%s</text>' % (x, z, size, w, col, anchor, HALO, size * .28, s)
    c1 = lot.representative_point(); c2 = sidr.representative_point()
    E.append(txt(36, -3, 'Assiette FJT', 3.8, '#ffc27a')); E.append(txt(-25, -12, 'Lot SIDR (cession)', 3.2))
    # escalier
    pts = [g2l(*p) for p in ESCALIER_PX]
    E.append('<polyline points="%s" fill="none" stroke="#000" stroke-opacity=".6" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/><polyline points="%s" fill="none" stroke="#ff8a00" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>' % (' '.join('%.2f,%.2f' % p for p in pts), ' '.join('%.2f,%.2f' % p for p in pts)))
    E.append(txt(pts[-1][0] + 1.5, pts[-1][1] + 5.5, 'Escalier', 3.2, '#ffb347'))
    # armoire
    ax, az = g2l(*ARMOIRE_PX); E.append('<rect x="%.2f" y="%.2f" width="3" height="3" fill="#b300cc" stroke="#fff" stroke-width=".5"/>' % (ax - 1.5, az - 1.5)); E.append(txt(ax - 14, az - 3.2, 'armoire électrique', 2.9, '#e08cff', 'start'))
    # cônes extérieurs (rouge) + escalier (orange) ; cap d'après le guide
    def cone(px, py, brg, col, label, lcol, L=CONE_LEN):
        X, Z = g2l(px, py); a, b = vec(brg - CONE_DEG / 2, L), vec(brg + CONE_DEG / 2, L)
        s = '<polygon points="%.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="%s" fill-opacity=".30" stroke="%s" stroke-width=".55" stroke-linejoin="round"/>' % (X, Z, X + a[0], Z + a[1], X + b[0], Z + b[1], col, col)
        s += '<circle cx="%.2f" cy="%.2f" r="1.15" fill="%s" stroke="#fff" stroke-width=".35"/>' % (X, Z, col)
        if label.startswith('ESC'): bx, bz = vec(brg + 180, 2.2); s += txt(X + bx, Z + bz + 1.0, label, 3.0, lcol, 'end')   # hors du cône (deux vues à 6 m l'une de l'autre)
        else: bx, bz = vec(brg, L * 0.55); s += txt(X + bx, Z + bz + 1.3, label, 3.4, lcol)     # numéro dans le cône
        return s
    for k, (px, py, brg) in GUIDE.items():
        if k == 'PANO': continue
        if k.startswith('ESC'): E.append(cone(px, py, brg, '#ff8a00', 'ESC.' + k[3:], '#ffc266', 8))
        else: E.append(cone(px, py, brg, '#ff2a2a', k, '#fff'))
    # panorama (bleu) : position du guide, cône large indicatif sur le cap EXIF
    px, py, _ = GUIDE['PANO']; X, Z = g2l(px, py); pb = ex['PANO']['cap_exif']; a, b = vec(pb - 50, 11), vec(pb + 50, 11)
    E.append('<polygon points="%.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="#3b3bff" fill-opacity=".30" stroke="#6f6fff" stroke-width=".55"/><circle cx="%.2f" cy="%.2f" r="1.3" fill="#3b3bff" stroke="#fff" stroke-width=".35"/>' % (X, Z, X + a[0], Z + a[1], X + b[0], Z + b[1], X, Z))
    E.append(txt(X - 1, Z + 5.2, 'PANORAMA', 3.2, '#a9a9ff'))
    # vues intérieures A–N : position GPS (indicative), flèches de cap EXIF ; regroupement des prises à moins de 3 m
    ints = sorted(k for k, v in ex.items() if v['dossier'] == 'INT' and k != 'PANO' and 'x' in v); groups = []
    for k in ints:
        for g in groups:
            if math.hypot(ex[k]['x'] - ex[g[0]]['x'], ex[k]['z'] - ex[g[0]]['z']) < 3: g.append(k); break
        else: groups.append([k])
    for g in groups:
        cx = sum(ex[k]['x'] for k in g) / len(g); cz = sum(ex[k]['z'] for k in g) / len(g)
        for k in g:
            La = 5.0 if len(g) >= 3 else 7.0; dx, dz = vec(ex[k]['cap_exif'], La); tx, tz = vec(ex[k]['cap_exif'], La + 2.4)
            E.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#000" stroke-opacity=".6" stroke-width="1.5" stroke-linecap="round"/><line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#33e0ff" stroke-width=".8" stroke-linecap="round"/>' % (cx, cz, cx + dx, cz + dz, cx, cz, cx + dx, cz + dz))
            E.append(txt(cx + tx, cz + tz + 1.1, k, 3.0, '#8ff0ff'))
        E.append('<circle cx="%.2f" cy="%.2f" r="1.2" fill="#33e0ff" stroke="#000" stroke-width=".35"/>' % (cx, cz))
    # nord, échelle 1/1000 (barre de 20 m = 20 mm)
    E.append('<g transform="translate(%.1f,%.1f)"><path d="M0,-6 L2.2,3 L0,1.2 L-2.2,3 Z" fill="#fff" stroke="#000" stroke-width="0.3"/><text y="8" font-size="3.4" fill="#fff" text-anchor="middle" style="%s;stroke-width:0.9px">N</text></g>' % (x0 + W - 7, z0 + 10, HALO))
    sx, sy = x0 + W - 28, z0 + H - 5
    E.append('<rect x="%.1f" y="%.1f" width="20" height="1.2" fill="#fff" stroke="#000" stroke-width=".25"/><rect x="%.1f" y="%.1f" width="10" height="1.2" fill="#000"/><text x="%.1f" y="%.1f" font-size="2.8" fill="#fff" style="%s;stroke-width:.8px">0</text><text x="%.1f" y="%.1f" font-size="2.8" fill="#fff" text-anchor="end" style="%s;stroke-width:.8px">20 m</text>' % (sx, sy, sx, sy, sx, sy - 1.2, HALO, sx + 20, sy - 1.2, HALO))
    E.append('<text x="%.1f" y="%.1f" font-size="2.4" fill="#fff" style="%s;stroke-width:.7px">Orthophoto IGN · RGR92 UTM 40S · 1/1000 sur A3</text>' % (x0 + 3, z0 + H - 2.5, HALO))
    svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="%.2f %.2f %.2f %.2f" width="%.0fmm" height="%.0fmm" font-family="Helvetica, Arial, sans-serif"><clipPath id="cph"><rect x="%.2f" y="%.2f" width="%.2f" height="%.2f"/></clipPath><g clip-path="url(#cph)">%s</g></svg>' % (x0, z0, W, H, W, H, x0, z0, W, H, ''.join(E))
    open(out_svg, 'w', encoding='utf-8').write(svg)
    return svg

def fig(name, cap, cls=''):
    return '<figure class="ph %s"><div class="im"><img src="photos/%s.jpg"></div><figcaption>%s</figcaption></figure>' % (cls, name, cap)

def build():
    cal, ex, g2l = load(); svg = plan_svg(os.path.join(D.OUT, 'plan_photos_ind1.svg'))
    dates = sorted({v['date'][:10] for v in ex.values() if v.get('date')}); date = '/'.join(reversed(dates[0].split(':'))) if len(dates) == 1 else ''
    credit = '%s, %s' % (PIERRE, date) if date else PIERRE
    brg = lambda k: GUIDE[k][2]
    def ecap(k, long):
        c = EXT[k][0 if long else 1] or EXT[k][0]
        if k.startswith('ESC'): lab = 'ESC.' + k[3:]
        else: lab = k
        return '<b>%s</b> · vers %s — %s' % (lab, pt16(brg(k)), c)
    leg = ('<div class="phleg"><span><i class="dr"></i>photo extérieure (numéro du guide) · cône de 60°, cap du guide de Pierre</span><span><i class="db"></i>panorama</span><span><i class="dv"></i>armoire électrique</span>'
           '<span><i class="do"></i>escalier et vues ESC.</span><span><i class="dc"></i>vues intérieures A à N : position GPS du téléphone (± 4 à 9 m annoncés, indicative), cap EXIF</span>'
           '<span><i class="dp"></i>parcelle BH 513 (cadastre : assiette FJT + lot SIDR)</span></div>')
    body1 = ('<div class="ph1"><div class="phplan"><div class="fig white">%s</div>%s<div class="note">Calage du guide photo de Pierre sur l\'orthophoto du rapport : affine sur 8 angles de bâtiments, résidu %s m (max %s m). %s.</div></div>'
             '<div class="phg2">%s</div></div>') % (svg, leg, f2(cal['affine']['residu_rms_m']), f2(cal['affine']['residu_max_m']), credit, ''.join(fig('e' + k, ecap(k, True)) for k in PAGE1))
    # page 2
    icap = lambda k: '<b>%s</b> · cap EXIF %d° (%s) — %s' % (k, round(ex[k]['cap_exif']), pt16(ex[k]['cap_exif']), INT[k])
    lecture = LECTURE
    body2 = ('<div class="ph2"><figure class="panof"><div class="pim"><img src="photos/iPANO.jpg"></div><figcaption><b>Panorama</b> (prise à l\'intérieur de la parcelle, repérée sur le guide) — friche vue de l\'intérieur : lianes et herbes hautes continues, arbres isolés, résidences collectives voisines au fond à droite. %s.</figcaption></figure>'
             '<div class="ph2b"><div class="ph2l"><h3>Autres vues extérieures</h3><div class="phg6">%s</div><h3 style="margin-top:3mm">Vues intérieures (A à N)</h3><div class="phg6">%s</div></div>'
             '<div class="ph2r"><h3>Lecture du site</h3>%s<p class="note" style="margin-top:2mm">%s. Les directions des vues extérieures sont celles des triangles du guide ; la boussole du téléphone s\'en écarte de plus de 30° pour les vues 7, 16 et 17.</p></div></div></div>') % (
             credit, ''.join(fig('e' + k, ecap(k, False)) for k in PAGE2_EXT), ''.join(fig('i' + k, icap(k)) for k in INT), lecture, credit)
    return dict(body1=body1, body2=body2, css=CSS, date=date, credit=credit)

LECTURE = ('<ul class="lect">'
 '<li><b>Friche très dense.</b> Dans toutes les vues intérieures (A à N, panorama), lianes, herbes hautes et arbustes couvrent entièrement le sol, avec des buttes végétalisées et quelques arbres isolés ; aucun sol nu n\'est visible. Le sol LiDAR (classe 2) est donc peu fiable sous la friche, comme noté en A.2 : le MNT RGE ALTI reste la référence et un relevé géomètre est à prévoir.</li>'
 '<li><b>Talus et ravine à l\'est.</b> Le chemin longe la friche en rive est, en pente vers le sud, avec bordure béton et fourré en bord de voirie (6, 7) ; de l\'autre côté, talus boisé de bambous et de grands arbres (5, 10), côté ravine.</li>'
 '<li><b>Interface avec le chemin et les voisins.</b> Au sud et à l\'ouest : muret de moellons bas surmonté d\'un fourré (12 à 16). Au sud-est : résidence collective voisine (R+1 à R+2 environ) avec mur de moellons et brise-vue (8, 9, 11). Au nord : maisons individuelles sur murets pleins (1 à 4) ; à l\'ouest : clôtures grillagées de propriétés voisines (17).</li>'
 '<li><b>Accès existants.</b> Aucun portail ni entrée aménagée n\'apparaît sur les vues prises depuis le chemin : muret continu au sud et à l\'ouest, bordure et fourré à l\'est. Les accès sont à créer.</li>'
 '<li><b>Armoire électrique.</b> Coffret en limite est, près du point 8 (photo 7), au pied d\'un mur de moellons envahi de lianes : contrainte à vérifier avec le concessionnaire (accès libre, déplacement éventuel) avant de fixer l\'accès véhicules.</li>'
 '<li><b>Escalier public.</b> Escalier en béton à main courante métallique qui descend dans le talus boisé, au sud-est du carrefour (ESC.1, ESC.2), hors de l\'assiette : à préserver et à signaler sur le plan masse.</li></ul>')

CSS = '''
.ph1{display:grid;grid-template-columns:204mm 1fr;gap:6mm;height:100%}.phplan .fig{border:1px solid #999;width:204mm;height:210mm;overflow:hidden}.phplan svg{display:block}
.phleg{display:flex;flex-wrap:wrap;gap:.8mm 4mm;font-size:7.4pt;margin-top:1.6mm;line-height:1.25}.phleg span{display:inline-flex;align-items:center;gap:1.2mm}.phleg i{display:inline-block;width:3.2mm;height:3.2mm;border-radius:50%}
.phleg i.dr{background:#ff2a2a}.phleg i.db{background:#3b3bff}.phleg i.dv{background:#b300cc;border-radius:0}.phleg i.do{background:#ff8a00}.phleg i.dc{background:#33e0ff}.phleg i.dp{background:none;border:.5mm solid #e53935;border-radius:0}
.phg2{display:grid;grid-template-columns:1fr 1fr;gap:3mm 4mm;align-content:start}
figure.ph{margin:0}figure.ph .im{aspect-ratio:16/9;overflow:hidden;border:1px solid #ccc;background:#ddd}figure.ph img{width:100%;height:100%;object-fit:cover;display:block;border:none}
figure.ph figcaption{font-size:8.2pt;line-height:1.25;color:#222;padding:.8mm 0 0}.phg6 figure.ph figcaption{font-size:6.4pt;line-height:1.2}
.ph2{display:flex;flex-direction:column;gap:2mm;height:100%}.panof{margin:0}.panof .pim{height:66mm;overflow:hidden;border:1px solid #ccc}.panof img{width:100%;height:100%;object-fit:cover;object-position:50% 100%;display:block;border:none}
.panof figcaption{font-size:8pt;color:#222;padding:.8mm 0 0}
.ph2b{display:grid;grid-template-columns:1fr 118mm;gap:6mm}.ph2 h3{margin:1mm 0 1.5mm}.phg6{display:grid;grid-template-columns:repeat(6,1fr);gap:2.2mm 2.6mm;align-content:start}
.lect{padding-left:4mm;font-size:9.3pt}.lect li{line-height:1.3;margin:0 0 1.8mm}
'''

if __name__ == '__main__':
    if '--extract' in sys.argv: extract()
    r = build(); print('date', r['date'], '| plan', os.path.join(D.OUT, 'plan_photos_ind1.svg'))
