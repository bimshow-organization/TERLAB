# MNT autour du lot Grand Canal : IGN WMS-R, BIL float32, EPSG:2975, grille 1 m calée sur le repère maquette (x = E − E0, z = −(N − N0)).
#   python -I -X utf8 src/mnt_fetch.py → src/_cache/mnt_<couche>.npy (ligne 0 = nord) + .json
import os, json, struct, urllib.request, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); CACHE = os.path.join(HERE, '_cache'); os.makedirs(CACHE, exist_ok=True)
import sys; sys.path.insert(0, HERE); import gc_data as D
E0, N0 = D.ORIGIN['E0'], D.ORIGIN['N0']
_xs = [p[0] for p in D.LOT]; _zs = [p[1] for p in D.LOT]
X0, X1, Z0, Z1 = int(min(_xs)) - 90, int(max(_xs)) + 90, int(min(_zs)) - 90, int(max(_zs)) + 90     # m maquette (lot + 90 m)
LAYERS = {'lidarmnt': 'IGNF_LIDAR-HD_MNT_ELEVATION.ELEVATIONGRIDCOVERAGE.RGR92UTM40S', 'rgealti': 'ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES'}
def fetch(name, layer):
    W, H = X1 - X0, Z1 - Z0
    bbox = (E0 + X0, N0 - Z1, E0 + X1, N0 - Z0)
    u = ('https://data.geopf.fr/wms-r?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=%s&STYLES=&CRS=EPSG:2975&BBOX=%s&WIDTH=%d&HEIGHT=%d&FORMAT=image/x-bil;bits=32') % (layer, ','.join(map(str, bbox)), W, H)
    d = urllib.request.urlopen(u, timeout=120).read()
    if len(d) != W * H * 4: print(name, 'réponse inattendue', len(d), d[:200]); return
    a = np.frombuffer(d, '<f4').reshape(H, W).astype(float)
    if not (np.nanmin(a[a > -1000]) > -50 and np.nanmax(a) < 4000): a = np.frombuffer(d, '>f4').reshape(H, W).astype(float)
    a[a < -1000] = np.nan
    np.save(os.path.join(CACHE, 'mnt_%s.npy' % name), a); json.dump(dict(X0=X0, X1=X1, Z0=Z0, Z1=Z1, res=1, layer=layer), open(os.path.join(CACHE, 'mnt_%s.json' % name), 'w'))
    print(name, a.shape, np.nanmin(a), np.nanmax(a), 'nan', int(np.isnan(a).sum()))
if __name__ == '__main__':
    for k, v in LAYERS.items():
        try: fetch(k, v)
        except Exception as e: print(k, 'ERREUR', e)
