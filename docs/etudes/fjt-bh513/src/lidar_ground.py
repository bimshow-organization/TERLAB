# Lecture du cache LiDAR HD (src/_cache/lidar_pts.bin, produit par lidar_fetch.mjs) et MNT SOL (classe 2) lissé.
# Repère maquette : x = E − E0, z = −(N − N0) ; altitudes en m NGR (REUN89).
import json, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); CACHE = os.path.join(HERE, '_cache')
_P = None
def points():
    global _P
    if _P is None:
        m = json.load(open(os.path.join(CACHE, 'lidar_pts.json'))); n = m['n']; b = open(os.path.join(CACHE, 'lidar_pts.bin'), 'rb').read()
        x = np.frombuffer(b, '<f4', n, 0).astype(float); y = np.frombuffer(b, '<f4', n, 4 * n).astype(float); z = np.frombuffer(b, '<f4', n, 8 * n).astype(float); c = np.frombuffer(b, 'u1', n, 12 * n)
        _P = dict(x=x, z=-y, h=z, c=c, meta=m)
    return _P

def dtm(res=1.0, sigma_m=1.5):
    """MNT sol : médiane des points classe 2 par cellule (res m), trous comblés par interpolation linéaire (puis plus proche), lissage gaussien σ. Retourne (fn(x,z), grille)."""
    from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator, RegularGridInterpolator
    from scipy.ndimage import gaussian_filter
    P = points(); k = P['c'] == 2; x, z, h = P['x'][k], P['z'][k], P['h'][k]
    x0, x1, z0, z1 = x.min(), x.max(), z.min(), z.max()
    nx, nz = int((x1 - x0) / res) + 1, int((z1 - z0) / res) + 1
    ix = ((x - x0) / res).astype(int); iz = ((z - z0) / res).astype(int)
    key = iz * nx + ix; o = np.argsort(key); key, hh = key[o], h[o]
    u, st = np.unique(key, return_index=True); med = np.array([np.median(a) for a in np.split(hh, st[1:])])
    cx = (u % nx) * res + x0 + res / 2; cz = (u // nx) * res + z0 + res / 2
    gx = np.arange(nx) * res + x0 + res / 2; gz = np.arange(nz) * res + z0 + res / 2; X, Z = np.meshgrid(gx, gz)
    G = LinearNDInterpolator(np.c_[cx, cz], med)(X, Z); bad = ~np.isfinite(G)
    if bad.any(): G[bad] = NearestNDInterpolator(np.c_[cx, cz], med)(X[bad], Z[bad])
    G = gaussian_filter(G, sigma_m / res, mode='nearest')
    R = RegularGridInterpolator((gz, gx), G, bounds_error=False, fill_value=None)
    return (lambda xx, zz: R(np.c_[np.atleast_1d(zz), np.atleast_1d(xx)])), dict(gx=gx, gz=gz, G=G, res=res)
