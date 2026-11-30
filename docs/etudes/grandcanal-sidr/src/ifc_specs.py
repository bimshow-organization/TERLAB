# Réglages des IFC Grand Canal pour code-runner/tools/city/bimshow/export-ifc.mjs (04/11/2026) :
#  - toiture-monopente.json : pan monopente de chaque bâtiment mesuré sur la maquette GLB de la planche (repère de l'export bimshow-house, cotes au-dessus du sol fini) ;
#  - combles-lucarnes.json, combles-mansart.json : scénario max (R+2 + combles, B3 monté), gabarit lu dans la règle saint-andre-ub1-sidr.json, hypothèses de scenario_max.py.
# Usage : python -I -X utf8 src/ifc_specs.py <dossier de sortie>   (planche : variable GC_PLANCHE, par défaut grandcanal-v47r-rapport5)
import os, sys, json, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('GC_PLANCHE', 'C:/GITHUB/code-runner/docs/bve-pro/planches/grandcanal-v47r-rapport5')
import gc_data as D, facade_glb as GL, scenario_max as SM

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
T, C, R, _ = GL.projet_triangles()
toits = {}
for b in D.BLOCKS:
    m = np.array([b['name'] in r and 'toiture' in r.lower() for r in R])
    V = T[m].reshape(-1, 3)                                  # GLB : x est, y haut (NGR), z sud (repère BVE)
    az = math.radians(b['az']); u = np.array([math.sin(az), -math.cos(az)]); v = np.array([math.cos(az), math.sin(az)]); P0 = np.array(b['fp'][0])
    q = V[:, [0, 2]] - P0; xs, ys, zs = q @ u, q @ v, V[:, 1]
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    z_at = lambda yy: float(zs[np.abs(ys - yy) < 0.35].max())   # face supérieure au droit du bord
    sol = b['rdc']
    toits[b['name']] = dict(type='monopente', x0=round(float(x0), 3), x1=round(float(x1), 3), y0=round(float(y0), 3), y1=round(float(y1), 3),
                            zY0=round(z_at(y0) - sol, 3), zY1=round(z_at(y1) - sol, 3), source='maquette GLB de la planche (toiture du bâtiment)')
    print(b['name'], toits[b['name']])
json.dump(toits, open(os.path.join(OUT, 'toiture-monopente.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

plu = json.load(open('C:/GITHUB/code-runner/data/collectif/regles/saint-andre-ub1-sidr.json', encoding='utf-8'))['plu']
for forme in ('lucarnes', 'mansart'):
    spec = dict(forme=forme, egout=float(plu['hMax']), faitage=float(plu['hMaxFaitage']), eToit=SM.E_TOIT, brisis=SM.BRISIS, terrasson=SM.TERRASSON, hLucarne=SM.H_LUC,
                debord=0.3, marge=0.25, cibles=SM.SIDR, tolerance=SM.TOL,
                blocs={b['name']: {'ajouterNiveaux': max(0, 3 - b['nlev'])} for b in D.BLOCKS},
                note='Scénario max (décisions du 04/11/2026) : combles en niveau en plus, toit arrêté au mur côté accès, coursive à l\u2019air libre, lucarnes autour des baies ; estimation.')
    json.dump(spec, open(os.path.join(OUT, 'combles-%s.json' % forme), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', OUT)
