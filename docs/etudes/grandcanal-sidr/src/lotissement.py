# lotissement.py — Grand Canal (SIDR) · scénario 4 « lotissement dense » (v4, 30/11/2026, croquis de Mathias)
# Parti :
#   · NORD du jardin R1 : stationnement commun le long du chemin (deux rangées + allée, poches plantées) ; deux PLOTS regroupés sur un
#     parking couvert « standard » (> 100 m², isolé selon les règles des parcs couverts), sous une DALLE HAUTE commune qui garde la
#     lecture de deux volumes ; les plots vont jusqu'au bout des places côté rue (retrait de 3 m tenu) : à chaque niveau, un logement
#     côté rue et un logement côté cour de part et d'autre d'une coursive centrale (chacun garde son pignon) ;
#     maisons R+1 en bande adossées aux limites et à la rive nord du jardin R1 ; la paire de la limite nord recule vers la cour et se
#     serre contre la maison isolée (ouest) ; le dernier T2 au sud de la rangée ouest est retiré ;
#   · SUD du jardin R1 : MAISONS SUR LA RUE (porte côté chemin, jardin à l'arrière) ; derrière elles, un stationnement et son PLOT,
#     desservis par une allée qui part de l'accès et longe la rive sud du jardin R1 ; rangée de trois maisons au sud-ouest ;
#   · CHEMINEMENTS piétons (2 m) devant les portes et le long des deux rives du jardin R1 ; objectif 32 logements, cible SIDR 5/40/40/15.
# Usage : GC_PLANCHE=C:/GITHUB/code-runner/docs/bve-pro/planches/grandcanal-v47r-rapport5 python -X utf8 src/lotissement.py
import sys, os, math, json, itertools
sys.path.insert(0, os.path.dirname(__file__))
import plans_n0_n1 as P
from plans_n0_n1 import D, lot, env, r1
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, nearest_points

OUT = os.path.join(D.ETU, 'report', 'lotissement'); os.makedirs(OUT, exist_ok=True)

JARDIN, JARDIN_R1, RECUL_NORD = 5.0, 2.0, 7.0
PROF, DEVANT, CHEMIN = 10.5, 1.5, 2.0
COMBLES = os.environ.get('COMBLES', '1') == '1'    # maisons R + combles (chambres sous le toit, murs bas) ; 0 : maisons R+1
# escalier des maisons : volée droite CONFORME de 1,20 × 4,40 m le long du mitoyen (moteur d'escalier houseg, étage 2,70 m ;
# la cage de 1,20 × 3,00 m d'avant n'était qu'un pas-de-loup non conforme : 2h+g 0,52, girons de 12 cm) — Mathias, 30/11 : « attention aux escaliers »
ESC_MAISON = dict(w=1.4, d=3.6)   # 30/11 soir : « quarts tournants aux deux bouts » (escalierDe, conforme et logé à 2,70 m) : le départ tourne vers l'entrée,
                                  # l'arrivée vers le dégagement (Mathias : « palier de départ, palier d'arrivée qui tourne pour aller vers les dégagements »)
if COMBLES:   # toit à deux pans parallèle à la rue, surcroît 1,30 m, pente 35° (houseg duplex.combles + hautComblesEtroit, 30/11)
    TRAMES = {'T2': 3.90, 'T3': 4.20, 'T4': 5.40}; PROF_T = {'T2': 8.75, 'T3': 10.0, 'T4': 9.25}   # SHAB houseg 53 / 68 / 82 (cage tournante 1,50 × 3,60)
else:
    TRAMES = {'T2': 3.40, 'T3': 4.00, 'T4': 5.40}; PROF_T = {'T2': 9.0, 'T3': 9.5, 'T4': 8.0}     # R+1 : SHAB houseg 55 / 69 / 79
TOIT = dict(type='deux-pans', hauteurEgout=1.3, pente=35) if COMBLES else None
VAR = 2.4                                          # varangue au rez, côté jardin, en saillie sous auvent (l'étage garde la profondeur du corps)
SHAB = {'T1': 35, 'T2': 54, 'T3': 68, 'T4': 81}
# stationnement exigé : 'plu' = grille du PLU (1 place T1/T2, 2 places T3/T4) ; 'lls' = logements locatifs financés par un prêt aidé de
# l'État : au plus UNE place par logement, nonobstant le PLU (C. urb. L151-35) — à confirmer avec la SIDR (financement, programme)
STATIONNEMENT = os.environ.get('STATIONNEMENT', 'plu')
REQ = {'T1': 1, 'T2': 1, 'T3': 2, 'T4': 2} if STATIONNEMENT == 'plu' else {'T1': 1, 'T2': 1, 'T3': 1, 'T4': 1}
CIBLE = {'T1': 0.05, 'T2': 0.40, 'T3': 0.40, 'T4': 0.15}
OBJECTIF, TOLERANCE_PLACES = int(os.environ.get('OBJECTIF', 32)), 1
STRICT = os.environ.get('STRICT', '1') == '1'          # nombre de logements imposé (Mathias, 30/11 : « on doit retrouver 32 »)
BANDE_MAX, PASSAGE = 6, 2.4
SERIE = os.environ.get('SERIE', 'T2,T4,T2,T3').split(',')
R1M = r1.buffer(0.3)
PTS = list(lot.exterior.coords)[:-1]
ROUTE = LineString([PTS[3], PTS[4], PTS[5], PTS[6]])
ARETE_NORD = ((14.5, -78.6), (-9.8, -61.1))

def rect(p0, u, n, w, d):
    return Polygon([p0, (p0[0] + u[0] * w, p0[1] + u[1] * w), (p0[0] + u[0] * w + n[0] * d, p0[1] + u[1] * w + n[1] * d), (p0[0] + n[0] * d, p0[1] + n[1] * d)])

# repère de la rue : s le long du chemin (depuis la pointe nord), d vers l'intérieur
a0, b0 = PTS[3], PTS[6]; Lr = math.dist(a0, b0)
U = ((b0[0] - a0[0]) / Lr, (b0[1] - a0[1]) / Lr); N = (-U[1], U[0])
if not lot.contains(Point(a0[0] + U[0] * Lr / 2 + N[0] * 8, a0[1] + U[1] * Lr / 2 + N[1] * 8)): N = (-N[0], -N[1])
REP = (U, N, a0)
def RB(s, d0, w, d): return rect((a0[0] + U[0] * s + N[0] * d0, a0[1] + U[1] * s + N[1] * d0), U, N, w, d)
def PT(s, d): return (a0[0] + U[0] * s + N[0] * d, a0[1] + U[1] * s + N[1] * d)
proj = lambda p: (p[0] - a0[0]) * U[0] + (p[1] - a0[1]) * U[1]
DANS = lot.buffer(-3.0).buffer(0.01)

def morceaux():
    return sorted([g for g in getattr(lot.difference(R1M), 'geoms', [lot.difference(R1M)]) if g.area > 150], key=lambda g: -g.area)
NORD, SUD = morceaux()[0], morceaux()[1]

# où la bande R1 coupe la bande de stationnement (le long de la rue)
bande_brute = RB(-5, 8.5, Lr + 10, 6.0).intersection(lot.buffer(-0.3)).difference(R1M)
pa = sorted(getattr(bande_brute, 'geoms', [bande_brute]), key=lambda g: -g.area)[:2]
ext = sorted([(min(proj(c) for c in g.exterior.coords), max(proj(c) for c in g.exterior.coords)) for g in pa])
GAP = (ext[0][1], ext[1][0])
SM = (GAP[0] + GAP[1]) / 2

# ───────── 1. stationnement nord (le long de la rue) ─────────
# gabarit des parkings de projet (règle BVE du 21/10, Mille Roches) : places 2,30 × 5,00, allée 5,00, en bataille de part et d'autre
PW, PD, AL = 2.30, 5.00, 5.00
def rangees(d_rows, s_min, s_max, zone, bloc=None, arbre=6):
    """rangées de places le long de U (places PW le long de la rue, PD vers l'intérieur)"""
    pl, ar = [], []
    for (d0, d1) in d_rows:
        s, k = s_min, 0
        while s < s_max:
            g = RB(s, d0, PW, d1 - d0)
            if zone.contains(g) and not g.intersects(R1M) and (bloc is None or not g.intersects(bloc)):
                if arbre and k % arbre == arbre - 1: ar.append(g.centroid)
                else: pl.append(g)
                k += 1; s += PW
            else: s += 0.25; k = 0
    return pl, ar
def rangees_t(s_rows, d_min, d_max, zone, arbre=6):
    """rangées de places le long de N (allée transversale) : PD le long de la rue, PW vers l'intérieur"""
    pl, ar = [], []
    for (s0, s1) in s_rows:
        d, k = d_min, 0
        while d < d_max:
            g = RB(s0, d, s1 - s0, PW)
            if zone.contains(g) and not g.intersects(R1M):
                if arbre and k % arbre == arbre - 1: ar.append(g.centroid)
                else: pl.append(g)
                k += 1; d += PW
            else: d += 0.25; k = 0
    return pl, ar
# Croquis de Mathias (30/11 soir) : accès VÉHICULES par le HAUT (pointe nord) et par le BAS (voie le long de la limite sud) ; l'ancien accès
# du milieu devient l'ENTRÉE PIÉTONNE commune : une artère paysagée qui mène à une PLACETTE (locaux techniques, poubelles, vélos) ;
# bande verte le long de la mitoyenneté nord ; deux places PMR (près de l'accès nord, près de l'entrée piétonne).
LIM_NORD = LineString(PTS[0:4])
# stationnement nord EN T (croquis de Mathias, 30/11 nuit) : une allée TRANSVERSALE (A) depuis l'entrée sur rue, perpendiculaire à la rue,
# places de part et d'autre ; entre sa rangée haute et la mitoyenneté, une bande plantée (le triangle vert) ; l'allée LONGITUDINALE (B)
# part du T vers le sud jusqu'au jardin R1, places de part et d'autre.
S_A0 = float(os.environ.get('ALLEE_A_S', 9.5)); D_A1 = float(os.environ.get('ALLEE_A_D', 31.0))
ALLEE_A = RB(S_A0, -2.0, AL, D_A1 + 2.0).intersection(lot.buffer(2))
ACCES_N = RB(S_A0, -2.0, AL, 3.5).intersection(lot.buffer(2))
R1N, R2N = (3.5, 3.5 + PD), (3.5 + PD + AL, 3.5 + 2 * PD + AL)      # rangées de l'allée B : côté rue, côté cour
VERT_N = lot.intersection(RB(-10.0, -2.0, S_A0 - PD + 10.0, D_A1 + 2.0))   # entre la mitoyenneté nord et la rangée haute de l'allée A
S_PL0 = GAP[0]                                        # le stationnement nord va jusqu'au jardin R1
# placette au carrefour de l'entrée piétonne, dans la traversée du jardin R1 (espace ouvert, aucune construction en R1) ;
# les LOCAUX (poubelles, vélos, technique) juste au sud, hors R1, au début du stationnement sud
PLACETTE = RB(GAP[0] - 1.0, 8.5, GAP[1] - GAP[0] + 2.0, 12.0).intersection(lot.buffer(-0.3))
ENTREE = RB(SM - 2.0, -2.0, 4.0, 10.5).intersection(lot.buffer(2))
zone_n = NORD.buffer(-0.2).difference(ALLEE_A).difference(PLACETTE.buffer(0.3))
PL_A, AR_A = rangees_t([(S_A0 - PD - 0.01, S_A0 - 0.01)], 0.5, D_A1, zone_n)                          # rangée haute de l'allée A
PL_A2, AR_A2 = rangees_t([(S_A0 + AL + 0.01, S_A0 + AL + PD + 0.01)], R2N[1] + 0.01, D_A1, zone_n)            # rangée basse, au-delà de la rangée côté cour de B
PL_B, AR_B = rangees([R1N, R2N], S_A0 + AL, S_PL0, zone_n)
PL_N, ARBRES_P = PL_A + PL_A2 + PL_B, AR_A + AR_A2 + AR_B
VERT_N = VERT_N.difference(unary_union(PL_A).buffer(0.01)) if PL_A else VERT_N
ALLEE_N = unary_union([ALLEE_A.difference(ACCES_N), RB(S_A0, R1N[1], S_PL0 - S_A0, AL).intersection(NORD.buffer(-0.2))])
ACCES = ACCES_N
BANDE_N = unary_union(PL_N + [ALLEE_N, PLACETTE, ACCES_N] + [c.buffer(1.3) for c in ARBRES_P]).buffer(0.5)

def faire_pmr(places, pres):
    """une place PMR (3,30 m + passage) : la place la plus proche de `pres` absorbe sa voisine de rangée"""
    if not places: return places, None
    a = min(places, key=lambda g: g.centroid.distance(Point(pres)))
    v = [g for g in places if g is not a and abs(g.centroid.distance(a.centroid) - PW) < 0.15]
    if not v: return places, None
    b = min(v, key=lambda g: g.centroid.distance(Point(pres)))
    return [g for g in places if g is not a and g is not b], unary_union([a, b]).buffer(0.02, join_style=2).buffer(-0.02, join_style=2)
PMR_N = PMR_C = None                                   # (les places PMR se posent à la fin : 5 % du total, règle BVE du 21/10)

# ───────── 2. maisons ─────────
def jardin_de(p0, u, n, w, J):
    return rect((p0[0] - n[0] * J, p0[1] - n[1] * J), u, n, w, J).intersection(lot).difference(R1M)

def maisons_nord(serie):
    out, occ, k = [], [BANDE_N.buffer(1.0), ACCES.buffer(1.0), ENTREE.buffer(1.0)], 0
    pts = list(NORD.exterior.coords)[:-1]
    if Polygon(pts).exterior.is_ccw: pts = pts[::-1]
    aretes = sorted([(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))], key=lambda e: -math.dist(*e))
    for (a, b) in aretes:
        L = math.dist(a, b)
        if L < 7: continue
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if ROUTE.distance(Point(m)) < 4: continue
        sur_limite = lot.exterior.distance(Point(m)) < 0.4
        nord = Point(m).distance(LineString(ARETE_NORD)) < 1.0
        if nord:                                     # la paire nord se serre contre la maison isolée, à l'ouest : on part de l'extrémité ouest
            if a[0] > b[0]: a, b = b, a
        Js = [JARDIN + RECUL_NORD] if nord else ([JARDIN, 3.2] if sur_limite else [JARDIN_R1])
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-u[1], u[0])
        if not NORD.contains(Point(m[0] + n[0], m[1] + n[1])): n = (-n[0], -n[1])
        for J in Js:
            k0 = len(out); s, nb = 0.0, 0
            while s < L:
                t = serie[k % len(serie)]; w = TRAMES[t]
                dt = PROF_T[t] + VAR; Jt = J + PROF - dt              # façade d'entrée alignée, le jardin prend le reste
                p0 = (a[0] + u[0] * s + n[0] * Jt, a[1] + u[1] * s + n[1] * Jt)
                g = rect(p0, u, n, w, dt)
                if Jt >= 0 and DANS.contains(g) and not g.intersects(R1M) and all(g.intersection(o).area < 0.02 for o in occ):
                    porte = (p0[0] + u[0] * w / 2 + n[0] * (dt + DEVANT), p0[1] + u[1] * w / 2 + n[1] * (dt + DEVANT))
                    out.append(dict(t=t, poly=g, porte=porte, u=u, n=n, J=Jt, var=VAR, var_mode='saillie', jardin=jardin_de(p0, u, n, w, Jt), piece=0))
                    occ.append(g.buffer(0.01)); k += 1; nb += 1; s += w
                    if nb >= BANDE_MAX: s += PASSAGE; nb = 0
                else: s += 0.4; nb = 0
            if len(out) > k0: break
    ouest = [m for m in out if abs(m['u'][0]) < 0.6 and m['poly'].centroid.x < -10]
    if ouest:
        sud = max(ouest, key=lambda m: m['poly'].centroid.y)
        if sud['t'] == 'T2': out.remove(sud)
    return out

SO_TRAMES, SO_PROF, SO_VAR = {'T3': 5.6, 'T4': 6.4}, 7.8, 1.5   # rangée sud-ouest : 10,9 m entre limite et jardin R1 ; varangue SOUS l'étage
SO_ESC = {'T3': dict(w=1.8, d=2.4), 'T4': dict(w=2.0, d=2.4)}    # demi-tour balancé conforme (la volée droite de 4,40 m n'entre pas sur 7,8 m) ; SHAB houseg T3 70, T4 80
# (pas de T2 : à 7,8 m, une varangue rentrée ne laisse pas la place au séjour d'un T2 ; SHAB houseg T3 65, T4 81)
def rangee_sud_ouest(occ, groupes=(['T3', 'T4', 'T3'], ['T3', 'T3', 'T3'], ['T3', 'T4'], ['T3', 'T3'])):
    a, b = (-3.4, 10.7), (11.3, -1.9); L_ = math.dist(a, b); u = ((b[0] - a[0]) / L_, (b[1] - a[1]) / L_); n = (-u[1], u[0])
    if not lot.contains(Point((a[0] + b[0]) / 2 + n[0], (a[1] + b[1]) / 2 + n[1])): n = (-n[0], -n[1])
    for grp in groupes:
        W = sum(SO_TRAMES[t] for t in grp)
        for s0 in [x * 0.25 for x in range(-80, 120)]:
            for J in (3.0, 3.5, 4.0):
                p0 = (a[0] + u[0] * s0 + n[0] * J, a[1] + u[1] * s0 + n[1] * J)
                bloc = rect(p0, u, n, W, SO_PROF)
                if DANS.contains(bloc) and not bloc.intersects(R1M) and not bloc.intersects(occ):
                    out, s = [], 0.0
                    for t in grp:
                        w = SO_TRAMES[t]; q0 = (p0[0] + u[0] * s, p0[1] + u[1] * s)
                        porte = (q0[0] + u[0] * w / 2 + n[0] * (SO_PROF + 0.6), q0[1] + u[1] * w / 2 + n[1] * (SO_PROF + 0.6))
                        out.append(dict(t=t, poly=rect(q0, u, n, w, SO_PROF), porte=porte, u=u, n=n, J=J, var=SO_VAR, var_mode='sous', esc=SO_ESC[t], jardin=jardin_de(q0, u, n, w, J), piece=1, sud_ouest=True))
                        s += w
                    return out
    return []

RUE_SERIE = os.environ.get('RUE_SERIE', 'T2,T4,T2,T4,T2,T3').split(',')
RUE_J = 3.3
VOIE_S, VERT_S, P4_W = 4.5, 1.2, 2.0                 # voie basse (double sens apaisé), bande végétale côté limite sud, places longitudinales côté maisons
S_VOIE1 = Lr - VERT_S; S_VOIE0 = S_VOIE1 - VOIE_S; S_P4 = S_VOIE0 - P4_W
BLOC_VOIE_S = RB(S_P4 - 0.3, -3.0, Lr, 70.0)
DEVANT_RUE, CHEMIN_RUE = 0.3, 1.5                  # seuil, puis cheminement des portes le long du stationnement
def maisons_rue():
    """maisons au sud du jardin R1, RETOURNÉES (Mathias, 30/11) : jardin et varangue côté rue principale (dans le retrait de 3 m),
    porte côté intérieur, sur un cheminement qui longe le stationnement ; façades d'entrée alignées"""
    out, s, k, nb = [], GAP[1] + 0.5, 0, 0
    while s < Lr + 5:
        t = RUE_SERIE[k % len(RUE_SERIE)]; w = TRAMES[t]; dt = PROF_T[t] + VAR
        g = None
        for d0 in [3.2 + 0.25 * i for i in range(0, 16)]:      # la limite sur rue n'est pas droite : on recule jusqu'à tenir le retrait
            df = d0 + PROF_T['T3'] + VAR                         # ligne des portes (alignée sur la maison la plus profonde)
            p0 = PT(s, df - dt); gg = rect(p0, U, N, w, dt)
            if DANS.contains(gg) and not gg.intersects(R1M) and not gg.intersects(BLOC_VOIE_S) and SUD.contains(gg) and all(gg.intersection(o['poly']).area < 0.02 for o in out): g = gg; break
        if g is not None:
            Jt = df - dt                                         # jardin jusqu'à la limite sur rue (découpé par le terrain)
            porte = (p0[0] + U[0] * w / 2 + N[0] * (dt + DEVANT_RUE), p0[1] + U[1] * w / 2 + N[1] * (dt + DEVANT_RUE))
            out.append(dict(t=t, poly=g, porte=porte, u=U, n=N, J=Jt, var=VAR, var_mode='saillie', jardin=jardin_de(p0, U, N, w, Jt), piece=1, rue=True, df=df))
            k += 1; nb += 1; s += w
            if nb >= 5: s += PASSAGE; nb = 0
        else: s += 0.4; nb = 0
    return out

M = maisons_nord(SERIE)
RUE = maisons_rue()
SO = rangee_sud_ouest(unary_union([m['poly'].buffer(1.0) for m in M + RUE]))
M = M + RUE + SO
print('maisons :', len(M), '(dont sur rue %d, sud-ouest %d)' % (len(RUE), len(SO)))
BATI_M = unary_union([m['poly'] for m in M]); JARDINS = unary_union([m['jardin'] for m in M])

# ───────── 3. stationnement sud (derrière les maisons sur rue) et son allée ─────────
D_SUD = max([m['df'] for m in RUE] + [3.2 + PROF]) + DEVANT_RUE + CHEMIN_RUE      # portes des maisons sur rue, leur cheminement, puis le stationnement
zone_sud = SUD.buffer(-0.3).difference(BATI_M.buffer(1.0)).difference(JARDINS.buffer(0.2))
LOCAUX = RB(GAP[1] + 0.4, D_SUD + 0.3, 4.0, 5.0).intersection(zone_sud).difference(R1M)   # locaux poubelles / vélos / technique, hors R1, au bout de la rangée
# voie basse : de la rue le long de la limite sud jusqu'à l'allée du stationnement sud ; 4 places longitudinales côté nord, bande végétale côté sud
ROUTE_S = RB(S_VOIE0, -2.0, VOIE_S, D_SUD + PD + AL + 2.0).intersection(lot.buffer(2))
VEG_S = RB(S_VOIE1, 0.0, VERT_S + 1.0, D_SUD + 16.0).intersection(lot.buffer(-0.1))
P4 = [g for g in (RB(S_P4, 2.0 + 5.5 * i, P4_W, 5.0) for i in range(4)) if lot.buffer(-0.2).contains(g) and not g.intersects(BATI_M.buffer(0.3))]
zone_s2 = zone_sud.difference(ROUTE_S.buffer(0.3)).difference(RB(S_P4 - 0.3, -3.0, P4_W + 0.6, 30.0)).difference(LOCAUX.buffer(0.5))
PL_S, AR_S = rangees([(D_SUD, D_SUD + PD), (D_SUD + PD + AL, D_SUD + 2 * PD + AL)], GAP[1], S_VOIE0, zone_s2)
ARBRES_P += AR_S
ALLEE_S = RB(GAP[1], D_SUD + PD, S_VOIE1 - GAP[1], AL).intersection(zone_sud)
LIEN_S = Polygon()                                    # (l'ancien lien véhicules depuis l'accès du milieu : devenu piéton)
PL_S, PMR_S = PL_S, None
ACCES = unary_union([ACCES_N, ROUTE_S])
ALLEES = unary_union([ALLEE_N, ALLEE_S])
# places PMR : 5 % des places (arrêté du 24/12/2015, règle BVE), au plus près des accès piétons : entrée nord, placette, locaux
N_PMR = math.ceil(0.05 * (len(PL_N) + len(PL_S) + len(P4)))
PMR = []
for pres, liste in [(PT(S_A0 + AL + 1.0, 6.0), 'N'), (PT(S_PL0 - 1.0, 16.0), 'N'), (PT(GAP[1] + 6.0, D_SUD + 2.0), 'S')][:N_PMR]:
    if liste == 'N': PL_N, g = faire_pmr(PL_N, pres)
    else: PL_S, g = faire_pmr(PL_S, pres)
    if g is not None: PMR.append(g)
PLACES = PL_N + PL_S + P4 + PMR

# ───────── 4. plots ─────────
LP, ESC_W, ESC_L = 10.5, 2.6, 5.4
P_PROF_N = 21.4 - 3.5                                # du bout des places côté rue (retrait 3 m) jusqu'au débord côté cour
def plot_nord(s):
    return RB(s, 3.5, LP, P_PROF_N)
bloc_n = unary_union([m['poly'].buffer(0.3) for m in M])
okn = lambda g: DANS.contains(g) and not g.intersects(R1M) and not g.intersects(bloc_n)
# côtés d'un plot (10,5 m le long de la coursive) : cellules houseg et profondeur donnant les SHAB cibles (varangue 1,5 m comprise)
COTES = {'T2': ([('T2', 10.5)], 6.5), 'T3': ([('T3', 10.5)], 8.0), 'T4': ([('T4', 10.5)], 9.25),
         'T1+T1': ([('T1', 5.25), ('T1', 5.25)], 8.0), 'T1+T2': ([('T1', 4.2), ('T2', 6.3)], 9.75)}
COURSIVE = 1.6
PAIRES = sorted({(a, b) for a in COTES for b in COTES if COTES[a][1] == COTES[b][1]})   # (niveau 1, niveau 2) : même profondeur
PLOTS = []
s = -5.0
# Mathias (30/11 nuit) : « tous les plots ensemble ; on s'économise une cage d'escalier, on les relie » : UNE cage entre les deux plots, dans
# la rangée côté cour (jamais sur l'allée), une passerelle la relie à la coursive de chaque plot à chaque niveau
s = S_A0 + AL
while s < GAP[0] and len(PLOTS) < 1:
    g1 = plot_nord(s); e1 = RB(s + LP, R2N[0] - 0.2, ESC_W, ESC_L); g2 = plot_nord(s + LP + ESC_W)
    if all(okn(x) for x in (g1, e1, g2)) and not g1.intersects(ALLEE_A) and not g2.intersects(ALLEE_A):
        PLOTS = [dict(nom='nord 1', poly=g1, escalier=e1, s0=s, prof=P_PROF_N, d0=3.5), dict(nom='nord 2', poly=g2, escalier=e1, s0=s + LP + ESC_W, prof=P_PROF_N, d0=3.5, partage=True)]
    s += 0.25
DALLE = unary_union([p['poly'] for p in PLOTS] + [RB(PLOTS[0]['s0'], 3.5, PLOTS[1]['s0'] + LP - PLOTS[0]['s0'], P_PROF_N)]) if PLOTS else Polygon()
LIEN_DALLE = DALLE.difference(unary_union([p['poly'] for p in PLOTS])) if PLOTS else Polygon()
# plot sud : au-dessus de la rangée intérieure et de l'allée du stationnement sud, REDESCENDU au bout du stationnement
# (Mathias, 30/11 : « le bloc en bas est trop présent ») : la position la plus au sud qui tient, escalier d'un côté ou de l'autre
P_PROF_S = 16.0 + 1.1
bloc_s = unary_union([m['poly'].buffer(0.3) for m in M]).union(JARDINS.buffer(0.1))
s, cand = GAP[1], None
while s < Lr + 5:
    for pf in [P_PROF_S - 0.5 * i for i in range(6)]:      # profondeur du plot : la plus grande qui tient (côtés de plot 6,5 à 9,75 m)
        g = RB(s, D_SUD + 0.0, LP, pf)
        if SUD.contains(g) and DANS.contains(g) and not g.intersects(R1M) and not g.intersects(bloc_s) and not g.intersects(ROUTE_S):
            # l'escalier ne va pas sur l'allée (Mathias) : dans la rangée de places côté cheminement des maisons sur rue, d'un côté ou de l'autre du plot
            for e in (RB(s + LP, D_SUD - 0.8, ESC_W, ESC_L), RB(s - ESC_W, D_SUD - 0.8, ESC_W, ESC_L)):   # (la volée de 5,40 m déborde de 0,8 m sur le cheminement)
                if e.intersects(ROUTE_S) or e.intersects(ALLEE_S.buffer(-0.05)): continue
                if DANS.contains(e) and not e.intersects(bloc_s): cand = dict(nom='sud', poly=g, escalier=e, s0=s, prof=pf, d0=D_SUD); break
            break
    s += 0.5
if cand and os.environ.get('PLOT_SUD') == '1': PLOTS.append(cand)   # tous les plots ensemble au nord (Mathias, 30/11 nuit)
perdues = [p for p in PL_N + PL_S if any(p.intersection(x['escalier']).area > 0.5 for x in PLOTS)]
PLACES = [p for p in PLACES if p not in perdues]
print('plots :', [x['nom'] for x in PLOTS], 'places perdues sous escaliers :', len(perdues))

# composition : un côté rue et un côté cour de part et d'autre de la coursive ; chaque côté garde sa profondeur aux deux niveaux
def options_plot(pmax):
    out = []
    for pr in PAIRES:
        for pc in PAIRES:
            Dr, Dc = COTES[pr[0]][1], COTES[pc[0]][1]
            if Dr + COURSIVE + Dc <= pmax + 1e-6:
                lst = [t for c in (pr[0], pc[0], pr[1], pc[1]) for (t, _) in COTES[c][0]]
                out.append(dict(rue=pr, cour=pc, Dr=Dr, Dc=Dc, lst=lst))
    return out
def compter(liste):
    lg = {t: 0 for t in SHAB}
    for t in liste: lg[t] += 1
    return lg
base = [m['t'] for m in M]
best, PAR_N = None, {}
TOUS_PLOTS, TOUTES_PLACES = list(PLOTS), list(PLACES)
for k in range(len(TOUS_PLOTS), -1, -1):
    for sub in itertools.combinations(range(len(TOUS_PLOTS)), k):
        esc = [TOUS_PLOTS[i]['escalier'] for i in sub]
        npl = len([p for p in PL_N + PL_S if not any(p.intersection(e).area > 0.5 for e in esc)]) + len(P4) + len(PMR)
        for combo in itertools.product(*[options_plot(TOUS_PLOTS[i]['prof']) for i in sub]):
            lst = base + [t for o in combo for t in o['lst']]
            lg = compter(lst); n = len(lst); req = sum(REQ[t] * v for t, v in lg.items())
            if req > npl + TOLERANCE_PLACES: continue
            if STRICT and n != OBJECTIF:
                ecart = sum(abs(lg[t] / n - CIBLE[t]) for t in CIBLE)
                if n not in PAR_N or ecart < PAR_N[n][0]: PAR_N[n] = (ecart, dict(lg), req, npl, [TOUS_PLOTS[i]['nom'] for i in sub], [o['rue'] + o['cour'] for o in combo])
                continue
            ecart = sum(abs(lg[t] / n - CIBLE[t]) for t in CIBLE)
            score = ecart + 0.008 * abs(OBJECTIF - n) + 0.01 * max(0, req - npl)
            if best is None or score < best[0]: best = (score, combo, lg, n, req, ecart, sub)
            if n not in PAR_N or ecart < PAR_N[n][0]: PAR_N[n] = (ecart, dict(lg), req, npl, [TOUS_PLOTS[i]['nom'] for i in sub], [o['rue'] + o['cour'] for o in combo])
for n in sorted(PAR_N): print('  %2d logements : écart %.3f' % (n, PAR_N[n][0]), PAR_N[n][1], 'places %d/%d' % (PAR_N[n][2], PAR_N[n][3]), PAR_N[n][4], PAR_N[n][5])
if best is not None:
    PLOTS = [TOUS_PLOTS[i] for i in best[6]]
    PLACES = [p for p in PL_N + PL_S if not any(p.intersection(x['escalier']).area > 0.5 for x in PLOTS)] + P4 + PMR
    best = best[:6]
if best is None:
    base_req = sum(REQ[t] for t in base)
    print('AUCUNE composition : maisons', len(M), 'places', len(PLACES), 'besoin des maisons seules', base_req, 'PL_N', len(PL_N), 'PL_S', len(PL_S), 'D_SUD %.1f' % D_SUD, [m['t'] for m in RUE])
    sys.exit(1)
_, COMBO, LG, NLOG, REQT, ECART = best
for p, o in zip(PLOTS, COMBO):
    p['Dr'], p['Dc'], p['rue'], p['cour'] = o['Dr'], o['Dc'], o['rue'], o['cour']
    p['prof'] = o['Dr'] + COURSIVE + o['Dc']; p['poly'] = RB(p['s0'], p['d0'], LP, p['prof'])
    p['n1'], p['n2'] = '%s | %s' % (o['rue'][0], o['cour'][0]), '%s | %s' % (o['rue'][1], o['cour'][1])
    p['prog'] = o['lst']; p['compo'] = 'N1 %s · N2 %s' % (p['n1'], p['n2'])
# passerelles : la cage partagée entre les deux plots rejoint la coursive de chacun (bande de coursive prolongée jusqu'à la cage)
PASSERELLES = []
_pn0 = [p for p in PLOTS if p['nom'].startswith('nord')]
if _pn0:
    e = _pn0[0]['escalier']; se0 = min(proj(c) for c in e.exterior.coords); se1 = max(proj(c) for c in e.exterior.coords)
    for p in _pn0:
        dc = p['d0'] + p['Dr']
        PASSERELLES.append(RB(se0, dc, se1 - se0, max(COURSIVE, (R2N[0] - 0.2) - dc)))   # palier entre les plots : coursives → arrivée de la volée
# dalle haute : seulement si les DEUX plots nord sont retenus (sinon chaque plot garde sa propre dalle)
_pn = [p for p in PLOTS if p['nom'].startswith('nord')]
if len(_pn) == 2:
    DALLE = unary_union([p['poly'] for p in _pn] + [RB(_pn[0]['s0'], 3.5, _pn[1]['s0'] + LP - _pn[0]['s0'], min(p['prof'] for p in _pn))])
else:
    DALLE = unary_union([p['poly'] for p in PLOTS]) if PLOTS else Polygon()

# ───────── 5. cheminements ─────────
def cheminements():
    fronts = []
    for m in M:
        c = list(m['poly'].exterior.coords); n = m['n']; p3, p2 = c[3], c[2]
        dv = DEVANT_RUE if m.get('rue') else 0.6 if m.get('sud_ouest') else DEVANT
        lc = CHEMIN_RUE if m.get('rue') else CHEMIN
        if m.get('rue'):                                 # les portes des maisons sur rue sont alignées sur df (maisons de profondeurs différentes)
            k = m['df'] - ((p3[0] - a0[0]) * N[0] + (p3[1] - a0[1]) * N[1]); p3 = (p3[0] + N[0] * k, p3[1] + N[1] * k); p2 = (p2[0] + N[0] * k, p2[1] + N[1] * k)
        fronts.append(Polygon([(p3[0] + n[0] * dv, p3[1] + n[1] * dv), (p2[0] + n[0] * dv, p2[1] + n[1] * dv),
                               (p2[0] + n[0] * (dv + lc), p2[1] + n[1] * (dv + lc)), (p3[0] + n[0] * (dv + lc), p3[1] + n[1] * (dv + lc))]))
    f = unary_union([x.buffer(0.8, join_style=2) for x in fronts]).buffer(-0.8, join_style=2)
    jr = r1.intersection(lot)
    rives = jr.difference(jr.buffer(-CHEMIN, join_style=2)).intersection(unary_union(morceaux()).buffer(CHEMIN + 0.5))
    liens = []
    for g in getattr(f, 'geoms', [f]):
        autres = unary_union([rives, ENTREE, PLACETTE, ALLEES] + [h for h in getattr(f, 'geoms', [f]) if h is not g])
        p, q = nearest_points(g, autres)
        if p.distance(q) > 0.3: liens.append(LineString([p, q]).buffer(CHEMIN / 2, cap_style=2))
    base = unary_union([f, rives, ENTREE, PLACETTE] + liens)
    for x in PLOTS:                                    # chaque escalier de plot rejoint le réseau piéton
        p, q = nearest_points(x['escalier'], base)
        if p.distance(q) > 0.3: liens.append(LineString([p, q]).buffer(CHEMIN / 2, cap_style=2))
    return unary_union([f, rives] + liens).difference(BATI_M).difference(unary_union([x['poly'] for x in PLOTS])).difference(ENTREE).difference(PLACETTE).intersection(lot.buffer(-0.2))
CHEMINS = cheminements()
# ARTÈRE paysagée (croquis de Mathias) : de la placette de l'entrée piétonne vers les maisons du haut, 3 m de large, rejoint le cheminement
# qui dessert le plus de portes du nord
_nord = [m for m in M if not m.get('rue') and not m.get('sud_ouest')]
_pieces = [g for g in getattr(CHEMINS, 'geoms', [CHEMINS]) if g.area > 5]
def _sert(g): return sum(1 for m in _nord if Point(m['porte']).distance(g) < 2.5)
ARTERE = Polygon()
if _pieces and _nord and not PLACETTE.is_empty:
    cible = max(_pieces, key=_sert)
    a_, b_ = nearest_points(PLACETTE, cible)
    if a_.distance(b_) > 0.5:
        ARTERE = LineString([a_, b_]).buffer(1.5, cap_style=2).difference(BATI_M).difference(JARDINS).intersection(lot.buffer(-0.2))
        CHEMINS = unary_union([CHEMINS, ARTERE])

# ───────── 5 bis. tracés de circulation (Mathias, 30/11 nuit : « dessiner les tracés de circulation ») ─────────
# Véhicules : les axes des voies depuis les deux accès (haut, bas). Piétons : depuis l'entrée piétonne commune, le plus court chemin vers
# chaque porte de maison et vers l'escalier des plots, calculé sur une grille de 0,5 m (règle BVE : piétons et véhicules séparés,
# traversée de voie seulement si nécessaire) : cheminement 1, espace commun planté 3, voie 6, place de parking 10 ; maisons, jardins
# privés et locaux infranchissables. On mesure ce que chaque parcours fait HORS cheminement (un cheminement manque) et sur la voie.
def circulations(pas=0.5):
    import heapq
    import numpy as np
    import shapely
    minx, miny, maxx, maxy = lot.bounds
    xs = np.arange(minx, maxx + pas, pas); ys = np.arange(miny, maxy + pas, pas)
    X, Y = np.meshgrid(xs, ys); nx_, ny_ = len(xs), len(ys)
    def masque(g):
        return shapely.contains_xy(g, X, Y) if g is not None and not g.is_empty else np.zeros(X.shape, bool)
    pied = unary_union([CHEMINS, ENTREE, PLACETTE]).buffer(0.3)
    voie = unary_union([ALLEES, ACCES])
    places = unary_union(PLACES) if PLACES else None
    bloque = unary_union([BATI_M, JARDINS.buffer(-0.2), LOCAUX] + [x['poly'].buffer(0) for x in []])
    cout = np.full(X.shape, 3.0)
    cout[masque(voie)] = 6.0
    if places is not None: cout[masque(places)] = 10.0
    cout[masque(pied)] = 1.0
    cout[masque(bloque)] = np.inf
    cout[~masque(lot.buffer(-0.1))] = np.inf
    def cellule(pt):
        i = int(round((pt[1] - miny) / pas)); j = int(round((pt[0] - minx) / pas))
        best, bd = None, 1e9                                         # la cellule franchissable la plus proche (porte au ras du mur)
        for di in range(-6, 7):
            for dj in range(-6, 7):
                a, b = i + di, j + dj
                if 0 <= a < ny_ and 0 <= b < nx_ and np.isfinite(cout[a, b]) and di * di + dj * dj < bd: best, bd = (a, b), di * di + dj * dj
        return best
    src = cellule(PT(SM, 0.5))
    dist = np.full(X.shape, np.inf); prev = {}
    dist[src] = 0.0; h = [(0.0, src)]
    V8 = [(-1, 0, 1), (1, 0, 1), (0, -1, 1), (0, 1, 1), (-1, -1, 1.414), (-1, 1, 1.414), (1, -1, 1.414), (1, 1, 1.414)]
    while h:
        dd, (i, j) = heapq.heappop(h)
        if dd > dist[i, j]: continue
        for di, dj, w in V8:
            a, b = i + di, j + dj
            if 0 <= a < ny_ and 0 <= b < nx_ and np.isfinite(cout[a, b]):
                nd = dd + w * pas * (cout[i, j] + cout[a, b]) / 2
                if nd < dist[a, b]: dist[a, b] = nd; prev[(a, b)] = (i, j); heapq.heappush(h, (nd, (a, b)))
    pmask, vmask = masque(pied), masque(voie)
    pietons = []
    cibles = [('M%d' % (k + 1), m['porte']) for k, m in enumerate(M)]
    vus = set()
    for x in PLOTS:
        c = x['escalier'].centroid.coords[0]
        if c not in vus: vus.add(c); cibles.append(('escalier des plots', c))
    for nom, pt in cibles:
        c = cellule(pt)
        if c is None or not np.isfinite(dist[c]): pietons.append(dict(cible=nom, pts=[], longueur=None, hors_chemin_m=None, sur_voie_m=None)); continue
        chemin = [c]
        while chemin[-1] != src: chemin.append(prev[chemin[-1]])
        chemin.reverse()
        hors = sum(pas for (a, b) in chemin if not pmask[a, b]); voie_m = sum(pas for (a, b) in chemin if vmask[a, b])
        ligne_ = LineString([(xs[b], ys[a]) for (a, b) in chemin] + [tuple(pt)]).simplify(0.35)
        pietons.append(dict(cible=nom, pts=[[round(x, 2), round(y, 2)] for x, y in ligne_.coords], longueur=round(ligne_.length, 1),
                            hors_chemin_m=round(hors, 1), sur_voie_m=round(voie_m, 1)))
    ax = lambda s_, d_: [round(v, 2) for v in PT(s_, d_)]
    vehicules = [dict(nom='accès haut, allée transversale', pts=[ax(S_A0 + AL / 2, -2.0), ax(S_A0 + AL / 2, D_A1 - 1.0)]),
                 dict(nom='allée longitudinale nord', pts=[ax(S_A0 + AL / 2, R1N[1] + AL / 2), ax(S_PL0 - 1.0, R1N[1] + AL / 2)]),
                 dict(nom='accès bas, voie le long de la limite sud', pts=[ax(S_VOIE0 + VOIE_S / 2, -2.0), ax(S_VOIE0 + VOIE_S / 2, D_SUD + PD + AL / 2)]),
                 dict(nom='allée du stationnement sud', pts=[ax(S_VOIE0 + VOIE_S / 2, D_SUD + PD + AL / 2), ax(GAP[1] + 3.0, D_SUD + PD + AL / 2)])]
    return dict(vehicules=vehicules, pietons=pietons, entree=ax(SM, -1.0), acces_vehicules=[ax(S_A0 + AL / 2, -2.0), ax(S_VOIE0 + VOIE_S / 2, -2.0)])
CIRC = circulations()

park = unary_union(PLACES)
dists = [Point(m['porte']).distance(park) for m in M] + [Point(p['escalier'].centroid).distance(park) for p in PLOTS]
pt = 100 * (1 - unary_union([BATI_M, ALLEES, ACCES, CHEMINS, park, ENTREE, PLACETTE] + [p['poly'] for p in PLOTS] + [p['escalier'] for p in PLOTS]).intersection(lot).area / lot.area)
PARC_COUVERT_N = DALLE.intersection(unary_union(PL_N + [ALLEE_N])).area if PLOTS else 0
CH = dict(logements=NLOG, typologies=LG, parts={t: round(100 * v / NLOG) for t, v in LG.items()}, places=len(PLACES), places_requises=REQT,
          places_detail=dict(nord=len([p for p in PLACES if p in PL_N]), sud=len([p for p in PLACES if p in PL_S]), voie_basse=len(P4), pmr=len(PMR)),
          maisons=len(M), maisons_rue=len(RUE), maisons_sud_ouest=len(SO), plots=[(p['nom'], p['compo']) for p in PLOTS],
          parc_couvert_nord_m2=round(PARC_COUVERT_N), porte_place_max=round(max(dists), 1), au_dela_30m=[round(d, 1) for d in dists if d > 30],
          pleine_terre_pct=round(pt, 1), stationnement=STATIONNEMENT,
          parcours_pietons=dict(max_m=max([q['longueur'] for q in CIRC['pietons'] if q['longueur']] or [0]), hors_chemin=[(q['cible'], q['hors_chemin_m']) for q in CIRC['pietons'] if (q['hors_chemin_m'] or 0) > 3],
                                sur_voie=[(q['cible'], q['sur_voie_m']) for q in CIRC['pietons'] if (q['sur_voie_m'] or 0) > 1], inaccessibles=[q['cible'] for q in CIRC['pietons'] if q['longueur'] is None]), combles=COMBLES, serie=','.join(SERIE), rue_serie=','.join(RUE_SERIE), shab=sum(SHAB[t] * v for t, v in LG.items()), ecart_cible=round(ECART, 3))
print(json.dumps(CH, ensure_ascii=False))

def geometrie():
    """tout ce que le script des plans de niveau (plans_lotissement.mjs) relit"""
    P2 = lambda g: [[round(x, 3), round(y, 3)] for x, y in g.exterior.coords][:-1]
    PM = lambda g: [P2(x) for x in getattr(g, 'geoms', [g]) if x.geom_type == 'Polygon' and not x.is_empty]
    maisons = []
    for m in M:
        c = P2(m['poly']); w = math.dist(c[0], c[1]); d = math.dist(c[1], c[2])
        maisons.append(dict(t=m['t'], p0=c[0], u=list(m['u']), n=list(m['n']), w=round(w, 3), d=round(d, 3), rue=bool(m.get('rue')), sud_ouest=bool(m.get('sud_ouest')),
                            porte=list(m['porte']), jardin=PM(m['jardin']), var=m['var'], var_mode=m['var_mode'],
                            combles=(TOIT if not m.get('sud_ouest') else None), esc=m.get('esc', ESC_MAISON)))
    plots = [dict(nom=p['nom'], poly=P2(p['poly']), escalier=P2(p['escalier']), s0=p['s0'], d0=p['d0'], prof=p['prof'], lp=LP, n1=p['n1'], n2=p['n2'], prog=p['prog'],
                  Dr=p['Dr'], Dc=p['Dc'], coursive=COURSIVE, rue=[COTES[c][0] for c in p['rue']], cour=[COTES[c][0] for c in p['cour']]) for p in PLOTS]
    return dict(U=list(U), N=list(N), a0=list(a0), lot=P2(lot), r1=PM(r1.intersection(lot)), places=[P2(p) for p in PLACES if p not in PMR], pmr=[PM(p) for p in PMR],
                allees=PM(ALLEES), acces=PM(ACCES), entree=PM(ENTREE), placette=PM(PLACETTE), locaux=PM(LOCAUX), vert=PM(unary_union([VERT_N, VEG_S])),
                chemins=PM(CHEMINS), dalle=PM(DALLE), maisons=maisons, plots=plots, arbres=[[c.x, c.y] for c in ARBRES_P],
                routes=[dict(pts=r['pts'], w=r['w']) for r in D.Q['roads']], voisins=[b['fp'] for b in D.Q['blds']],
                arbres_lidar=[dict(x=t['x'], z=t['z'], r=t.get('r') or 2.5) for t in D.Q['trees'] if not t.get('felled')], chiffres=CH, circulations=CIRC,
                passerelles=[P2(g) for g in PASSERELLES], artere=PM(ARTERE) if not ARTERE.is_empty else [])

if __name__ == '__main__':
    json.dump(CH, open(os.path.join(OUT, 'chiffres.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(geometrie(), open(os.path.join(OUT, 'geometrie.json'), 'w', encoding='utf-8'), ensure_ascii=False)
