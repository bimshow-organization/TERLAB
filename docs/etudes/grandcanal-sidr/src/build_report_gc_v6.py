# Rapport Grand Canal AX 255 + 256 (SIDR) — VERSION 6 (04/11/2026) : v5 (projet rdc11, 22 logements, idéal R+2) + page A.16 « scénario max » (R+2 + combles, scenario_max.py).
# Généré par _patch_v6.py depuis build_report_gc_v4.py. Commande : python -I -X utf8 src/build_report_gc_v6.py --ver=v6 --planche=C:/GITHUB/code-runner/docs/bve-pro/planches/grandcanal-v47r-rapport5
#   --projet=C:/GITHUB/code-runner/data/projets/p_grandcanalv47rap11.json --mesures-dir=C:/GITHUB/code-runner/docs/bve-pro/planches/grandcanal-v47r-rdc11 --mesures=mesures-RDC2.json --choix=src/choix_v5.json
# Une commande : python -I -X utf8 src/build_report_gc_v3.py   → report/v3/rapport-v3.html (+ copie report/rapport-v3.html) puis report/rapport-grandcanal-v3.pdf
# Tout est relu de la planche C:/GITHUB/code-runner/docs/bve-pro/planches/grandcanal-v47r-rapport3 (projet p_grandcanalv47rap), des mesures grandcanal-v47r-rdc7/mesures-RDC2.json,
# du projet et de la règle saint-andre-ub1-sidr.json ; ce qui est estimé est marqué « estimé », ce qui manque est dit. Gabarit de texte : remplacement @@CLÉ@@ (jamais de % sur du HTML).
import os, sys, json, re, shutil, subprocess, datetime, math
HERE = os.path.dirname(os.path.abspath(__file__)); ETU = os.path.dirname(HERE)
CR = 'C:/GITHUB/code-runner'
def arg(k, d=None):
    a = [x for x in sys.argv[1:] if x.startswith('--' + k + '=')]
    return a[0].split('=', 1)[1] if a else d
VER = arg('ver', 'v6')                                                    # nom de la version : report/<ver>/, rapport-grandcanal-<ver>.pdf
PL3 = arg('planche', CR + '/docs/bve-pro/planches/grandcanal-v47r-rapport3')   # planche complète du projet (pieces-projet : sonde/result.json, pcmi.json, pièces, maquette.json)
PROJET = arg('projet', CR + '/data/projets/p_grandcanalv47rap.json')            # projet BVE (ops, masters SIDR)
RDC7 = arg('mesures-dir', CR + '/docs/bve-pro/planches/grandcanal-v47r-rdc7')   # dossier des mesures d\'accès et de l\'image du plan de niveau 0
MESURES = arg('mesures', 'mesures-RDC2.json')                                   # fichier de mesures dans ce dossier
CHOIX = arg('choix', os.path.join(HERE, 'choix_v3.json'))                       # logements types (codes) ; à adapter si la composition change
OUT3 = os.path.join(ETU, 'report', VER); os.makedirs(OUT3, exist_ok=True)
os.environ['GC_PLANCHE'] = PL3; os.environ['GC_OUT'] = OUT3
sys.path.insert(0, HERE)
import gc_data as D
import plan_couleur_ind1 as PC, plans_gc as PG, ppr_ind1 as PPR, topo_overlay_ind1 as TOPO, sections_gc as SEC
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union

OUT = D.OUT; PL = D.PL
REGLES = CR + '/data/collectif/regles/saint-andre-ub1-sidr.json'
R, Q, V, F, T, LG = D.R, D.Q, D.V, D.F, D.T, D.LG
sep, f1, f2 = D.sep, D.f1, D.f2
AS = os.path.join(OUT, 'assets'); os.makedirs(os.path.join(AS, 'pieces'), exist_ok=True); os.makedirs(os.path.join(AS, 'img'), exist_ok=True)
TODAY = datetime.date.today(); DATE = TODAY.strftime('%d/%m/%Y')
MOIS = ['JANVIER', 'FÉVRIER', 'MARS', 'AVRIL', 'MAI', 'JUIN', 'JUILLET', 'AOÛT', 'SEPTEMBRE', 'OCTOBRE', 'NOVEMBRE', 'DÉCEMBRE'][TODAY.month - 1]
IND = 'indice 0 · version %s — document de travail interne · non transmis à la SIDR' % VER.lstrip('v')
def cp(src, dst):
    try: shutil.copy(src, dst)
    except OSError as e:
        if os.path.exists(dst): print('  copie impossible, copie existante conservée :', dst)
        else: raise
def fill(_t, **kw):
    for k, v in kw.items(): _t = _t.replace('@@%s@@' % k, str(v))
    left = re.findall(r'@@\w+@@', _t)
    if left: raise SystemExit('clé non remplie : %s' % left[:3])
    return _t

# ── ressources ──
import clean_views
for f in ['08-v1-iso', '09-best-ensemble', '10-best-rue']:
    try: clean_views.clean(os.path.join(PL, 'img', f + '.png'), os.path.join(AS, 'img', f + '.png'))
    except Exception: cp(os.path.join(PL, 'img', f + '.png'), os.path.join(AS, 'img', f + '.png'))
for f in ['01-assiette-plan', '03-limites-plan', '04-analyse-hours', '05-analyse-noise', '06-analyse-slope', '07-heliodon']: cp(os.path.join(PL, 'img', f + '.png'), os.path.join(AS, 'img', f + '.png'))
from PIL import Image
for f in ['situation-commune.jpg', 'situation-quartier.jpg']:     # la bande du haut porte un libellé du projet précédent : recadrée ; légende tirée du projet (A.1)
    im = Image.open(os.path.join(PL, 'situation', f)); im.crop((0, 56, im.size[0], im.size[1])).save(os.path.join(AS, 'img', f), quality=92)
for v in ['rue-portails', 'rue-b3', 'aerienne', 'cour']: cp(os.path.join(PL, 'pers', 'base-%s.png' % v), os.path.join(AS, 'img', 'base-%s.png' % v))
IA = {}
for v in ['rue-portails', 'rue-b3', 'aerienne']:
    for k in (1, 2):
        s = os.path.join(PL, 'pers', '%s-nano-%d.png' % (v, k))
        if os.path.exists(s): cp(s, os.path.join(AS, 'img', '%s-nano-%d.png' % (v, k))); IA[(v, k)] = True
import glob
_n0 = sorted(glob.glob(os.path.join(RDC7, '*niveau0*.png')))
if _n0: cp(_n0[0], os.path.join(AS, 'img', 'niveau0.png'))
for f in ('sas-b1.png', 'sas-b2.png'):
    if os.path.exists(os.path.join(RDC7, f)): cp(os.path.join(RDC7, f), os.path.join(AS, 'img', f))
# logements types : tracé du POC (types_poc.mjs) régénéré depuis la planche et le projet donnés (azimut, cibles SIDR et choix lus ou passés en paramètre)
TY = os.path.join(OUT, 'assets-types'); os.makedirs(TY, exist_ok=True)
subprocess.run(['node', os.path.join(HERE, 'types_poc.mjs'), '--planche=' + PL3, '--out=' + TY, '--choix=' + CHOIX, '--projet=' + PROJET], check=True, timeout=280, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
subprocess.run(['node', os.path.join(HERE, 'svg2png.mjs'), '2', os.path.join(TY, 'types-a11.svg'), os.path.join(TY, 'planche-logements-types-A3.svg')], check=True, timeout=280)
for f in ('types-a11.png', 'planche-logements-types-A3.png'): cp(os.path.join(TY, f), os.path.join(AS, 'img', f))
PCS = ['plan-masse-v1', 'dessin-v1-niveau-RDC', 'dessin-v1-niveau-R1', 'dessin-v1-niveau-R2', 'coupe', 'coupe-cd']
for b in ('B1', 'B2', 'B3'): PCS += ['dessin-v1-Bt%s-%s' % (b, k) for k in ('plan-RDC', 'plan-R1', 'coupe', 'coupe-long', 'facade-0', 'facade-2')]
for p in PCS:
    s = os.path.join(D.PIECES, p + '.svg')
    if os.path.exists(s): cp(s, os.path.join(AS, 'pieces', p + '.svg'))
    else: print('  pièce absente :', p)

# ── données ──
rules = json.load(open(REGLES, encoding='utf-8')); plu = rules['plu']
proj = json.load(open(PROJET, encoding='utf-8')); sid = proj['delta']['activeScenario']; OPS = proj['delta']['scenarios'][sid]['ops']
mst = list(proj['delta']['collectif']['masters'].values())[0]; cibles = mst['surfaces_cibles']['sidr']; parts = mst['mixites']['sidr']['parts']
M = json.load(open(os.path.join(RDC7, MESURES), encoding='utf-8'))
lot = R['site']['area']; env = Q['env']['envArea']; N = T['nLogts']; shab, sdp, empr = T['shab'], T['sdp'], T['emprise']
nT = {k: T['logements'].get(k, 0) for k in ('T1', 'T2', 'T3', 'T4')}
need = R['parkingNeed']['total']; NPL = D.places; pmr_have = V['pmr']['total']; pmr_need = V['pmr']['besoin']
felled, planted = V['felled'], V['planted']
B = {b['name'].replace('Bât. ', ''): b for b in D.BLOCKS}
import numpy as np, facade_glb as GL
_T, _C, _R, _det = GL.projet_triangles()
def _toit(k, f):
    m = np.array(['Bât. ' + k in r and ('toiture' in r.lower()) for r in _R]); return f(_T[m][:, :, 1])
glbTop = {'Bât. ' + k: float(_toit(k, np.max)) for k in B}; glbEg = {k: float(_toit(k, np.min)) for k in B}
SEC.acrotere = lambda b: glbTop[b['name']]               # cotes des élévations : haut réel du monopente (GLB), pas le faîtage à deux pans des dessins du moteur
hF = {k: glbTop['Bât. ' + k] - b['rdc'] for k, b in B.items()}          # haut du monopente au-dessus du sol fini, mesuré sur le GLB de la maquette
hE = {k: glbEg[k] - b['rdc'] for k, b in B.items()}                      # bas de pente (égout) au-dessus du sol fini, mesuré sur le GLB
hD = {k: b['egout'] - b['rdc'] for k, b in B.items()}            # dalle haute du dernier niveau
lotpg = Polygon(D.LOT); et = R['terlab']['edgeTypes']; ring = D.LOT
def edges(kind): return [LineString([ring[i], ring[(i + 1) % len(ring)]]) for i in range(len(ring)) if et[i] == kind]
d_voie = min(Polygon(b['fp']).distance(l) for b in D.BLOCKS for l in edges('voie')); d_lat = min(Polygon(b['fp']).distance(l) for b in D.BLOCKS for l in edges('lat'))
pgB = {k: Polygon(b['fp']) for k, b in B.items()}
d12, d23, d13 = pgB['B1'].distance(pgB['B2']), pgB['B2'].distance(pgB['B3']), pgB['B1'].distance(pgB['B3'])
r1 = PPR.zones().get('R1'); r1_lot = r1.intersection(lotpg).area
ex = unary_union([Polygon(e['poly']) for e in R['exclusions']])
in_r1 = max(sum(Polygon(s['ring']).intersection(g).area for p in V['parks'] for s in p['stalls']) + sum(Polygon(b['fp']).intersection(g).area for b in D.BLOCKS) for g in (ex, r1))
d_r1 = min([Polygon(p['poly']).distance(r1) for p in V['parks']] + [Polygon(b['fp']).distance(r1) for b in D.BLOCKS])
mixe = {k: 100.0 * nT[k] / N for k in nT}; shab_moy = {k: LG['types'][k]['shabMoy'] for k in nT}
lens = {k: b['len'] for k, b in B.items()}
mur = [o for o in OPS if o['type'] == 'fence'][0]; mur_pts = mur['pts']
mur_len = sum(math.hypot(mur_pts[i + 1][0] - mur_pts[i][0], mur_pts[i + 1][1] - mur_pts[i][1]) for i in range(len(mur_pts) - 1))
n_portails = sum(1 for o in OPS if o['type'] == 'access' and o['kind'] == 'vehicule')
mur_net = mur_len - 3.5 * n_portails
alertes = {}
for k, t in LG['types'].items():
    for c, n in t.get('alertes', {}).items(): alertes[c] = alertes.get(c, 0) + n
AL = {'ART9_BRASSEUR': 'pas de balayage traversant (brasseur d\'air)', 'PROFONDEUR_LOGEMENT': 'profondeur de logement supérieure au maximum du moteur', 'WC_DANS_SDB_IMPOSE': 'WC placé dans la salle d\'eau faute de place',
      'PIECE_BORGNE': 'pièce sans baie (aération mécanique)', 'VARIANTE_REPLI': 'variante de repli de la cellule', 'SHAB_ECART': 'écart de SHAB aux cibles par défaut du moteur (sans objet ici)'}
alt = '; '.join('%s : %d' % (AL.get(c, c), n) for c, n in sorted(alertes.items(), key=lambda x: -x[1]))
parks = V['parks']; p_par = [len(p['stalls']) for p in parks]; p_poche = sum(len(p['stalls']) for p in parks if p['kind'] == 'voie'); p_res = [len(p['stalls']) for p in parks if p['kind'] != 'voie']
pmr_stalls = sum(1 for p in parks for s in p['stalls'] if s.get('pmr'))
voies = [o for o in OPS if o['type'] == 'voie']; acc = [o for o in OPS if o['type'] == 'access' and o['kind'] == 'vehicule']
print('logts', N, nT, 'places', NPL, '/', need, '| B1-B2 %.2f B2-B3 %.2f B1-B3 %.2f' % (d12, d23, d13), '| haut', {k: round(v, 2) for k, v in hF.items()}, '| R1', in_r1, d_r1, '| parcs', p_par)

lim_dist = plu['distEntreBatiments']; lim_fac = plu['facadeMax']
dist_ko = min(d12, d23, d13) < lim_dist; fac_ko = [k for k in ('B1', 'B2', 'B3') if lens[k] > lim_fac]
ECARTS = []
if dist_ko: ECARTS.append('cour B1–B2 de %s m au lieu de %s m (art. 2.1.4, non conforme)' % (f1(d12), f1(lim_dist)))
if fac_ko: ECARTS.append('façade %s : %s m pour %s m (art. 2.2.1)' % (' et '.join(fac_ko), ' / '.join(f1(lens[k]) for k in fac_ko), f1(lim_fac)))
import scenario_max as SM
_scx = D.Scen(D.PL); MX = SM.calcul(_scx, rules); BX, BX0 = SM.bilan(MX, _scx)
assert BX0['n'] == N and BX0['req'] == need, ('scénario max : base incohérente', BX0, N, need)
open(os.path.join(OUT, 'coupes_max.svg'), 'w', encoding='utf-8').write(SM.svg_coupes(MX))
print('max', {f: (b['n'], b['T'], b['req'], b['deficit']) for f, b in BX.items()})
plain_pied = nlog_rdc = sum(sum(n['logements'].values()) for b in F['batiments'] for n in b['niveaux'] if n['level'] == 'RDC')
# ── pièces générées ──
print('plan masse…'); PG.build(os.path.join(OUT, 'plan_couleur.svg'), data=dict(voies=[{'pts': v['pts']} for v in voies], portails=[o['p'] for o in acc], portillons=M['portillons'], mur=mur_pts))
print('PPR…'); PP = PPR.build(os.path.join(OUT, 'ppr_map.svg'))
print('topo…'); TP = TOPO.build(os.path.join(OUT, 'topo_overlay.svg'))
print('élévations…'); EL = SEC.build(OUT)
subprocess.run(['node', os.path.join(HERE, 'crop_bbox.cjs'), os.path.join(OUT, '_crop.json'), os.path.join(AS, 'pieces', 'dessin-v1-niveau-R1.svg')], check=True, timeout=120)
_c = list(json.load(open(os.path.join(OUT, '_crop.json'))).values())[0]; _m = 45
_vb = 'viewBox="%.1f %.1f %.1f %.1f"' % (_c['x0'] - _m, _c['y0'] - _m, _c['x1'] - _c['x0'] + 2 * _m, _c['y1'] - _c['y0'] + 2 * _m)
_ar = (_c['x1'] - _c['x0'] + 2 * _m) / (_c['y1'] - _c['y0'] + 2 * _m)
for _n in ('R1', 'R2'):
    _t = open(os.path.join(AS, 'pieces', 'dessin-v1-niveau-%s.svg' % _n), encoding='utf-8').read()
    _t = re.sub(r'viewBox="[^"]*" width="[^"]*" height="[^"]*"', _vb, _t, 1); open(os.path.join(AS, 'pieces', 'niveau-%s-crop.svg' % _n), 'w', encoding='utf-8').write(_t)
def nlog(lv, bb=None): return sum(sum(n['logements'].values()) for b in F['batiments'] if bb is None or b['name'] == 'Bât. ' + bb for n in b['niveaux'] if n['level'] == lv)
def comp(bb, lv):
    l = [n['logements'] for b in F['batiments'] if b['name'] == 'Bât. ' + bb for n in b['niveaux'] if n['level'] == lv][0]
    return ', '.join('%d %s' % (v, k) for k, v in sorted(l.items()) if v)
def inline(p): return open(p, encoding='utf-8').read()

# ── gabarit de page ──
def page(num, title, body, cls=''):
    return fill('<section class="page @@c@@"><div class="body">@@b@@</div><footer><div class="mga"><span>Mathias Giraud Architecture</span><b>mgA.</b></div><div class="moa">Maître d\'ouvrage<br><b>SIDR</b></div>'
                '<div class="ef">Étude de capacité<br><b>Opération Grand Canal · AX 255 + 256 · Saint-André</b></div><div class="pt">@@t@@</div><div class="no"><b>@@n@@</b><span>@@d@@</span></div></footer></section>', c=cls, b=body, t=title, n=num, d=DATE)
def fig(src, cap, style='', cls=''): return '<figure class="%s"><img src="%s" style="%s"><figcaption>%s</figcaption></figure>' % (cls, src, style, cap)
OK, KO, CHK = '<b class=ok>✓</b>', '<b class=ko>✗</b>', '<b class=chk>à valider</b>'
tag = lambda st: {'ok': OK, 'ko': KO, 'chk': CHK}[st]
P = []

# ── couverture ──
hero = 'assets/img/rue-portails-nano-1.png' if ('rue-portails', 1) in IA else 'assets/img/09-best-ensemble.png'
cover = fill('<section class="page cover"><div class="hero" style="background-image:url(@@h@@)"></div><div class="herocap">Perspective d\'ambiance générée par IA à partir de la maquette 3D, non contractuelle</div>'
  '<div class="ct"><div class="moalg">SIDR</div><div class="k">Étude de capacité · faisabilité</div><h1>Opération Grand Canal<br><span>Saint-André · AX 255 + AX 256</span></h1><div class="ind">@@ind@@<br>@@mois@@ @@an@@</div>'
  '<dl><dt>Adresse</dt><dd>chemin Grand Canal, Saint-André (974 09)</dd><dt>Cadastre</dt><dd>AX 255 et AX 256 — @@lot@@ m² (surface lue dans le projet, issue du cadastre ; à recaler sur le plan de bornage)</dd>'
  '<dt>Programme</dt><dd>@@N@@ logements collectifs LLI / PLS (60 / 40) · T1 @@t1@@ · T2 @@t2@@ · T3 @@t3@@ · T4 @@t4@@ · R+2 · @@npl@@ places sur @@need@@ requises (scénario idéal R+2) · scénario max R+2 + combles : @@nmax@@ logements (A.16)</dd>'
  '<dt>Zone PLU</dt><dd><b>Ub1</b> (PLU approuvé le 02/07/2025)</dd><dt>PPRN</dt><dd>zone <b>B2</b> (confirmée) · zone rouge R1 le long du chemin et en travers du sud</dd><dt>Dossier</dt><dd>MGA-26-xx (numéro à attribuer)</dd></dl></div>'
  '<div class="mga big"><span>Mathias Giraud Architecture</span><b>mgA.</b></div></section>', h=hero, ind=IND, mois=MOIS, an=TODAY.year, lot=sep(lot), N=N, t1=nT['T1'], t2=nT['T2'], t3=nT['T3'], t4=nT['T4'], npl=NPL, need=need, nmax=BX['lucarnes']['n'])
P.append(cover)

# ── A.1 ──
kv = fill('<table class=kv><tr><td>Parcelles</td><td>AX 255 + AX 256</td></tr><tr><td>Surface du lot (projet)</td><td>@@lot@@ m²</td></tr><tr><td>Enveloppe constructible (reculs 3 m, hors R1)</td><td>@@env@@ m² (@@pe@@ % du lot)</td></tr>'
  '<tr><td>Logements</td><td>@@N@@ (T1 @@t1@@ · T2 @@t2@@ · T3 @@t3@@ · T4 @@t4@@)</td></tr><tr><td>Surface habitable (SHAB)</td><td>@@shab@@ m²</td></tr><tr><td>Surface de plancher (pré-dimensionnement, estimée)</td><td>@@sdp@@ m²</td></tr>'
  '<tr><td>Emprise bâtie (RDC des trois corps)</td><td>@@emp@@ m² (@@pemp@@ % du lot)</td></tr><tr><td>Densité</td><td>@@dens@@ logements / ha</td></tr>'
  '<tr><td>Hauteur</td><td>R+2 (B1, B2), R+1 (B3) · monopente · haut de toiture à @@h1@@ m (B1)</td></tr><tr><td>Stationnement</td><td>@@npl@@ posées pour @@need@@ requises (SIDR)</td></tr><tr><td>Arbres</td><td>@@fel@@ abattus · @@pla@@ à planter</td></tr></table>',
  lot=sep(lot), env=sep(env), pe=round(100 * env / lot), N=N, t1=nT['T1'], t2=nT['T2'], t3=nT['T3'], t4=nT['T4'], shab=sep(shab), sdp=sep(sdp), emp=sep(empr), pemp=f1(100 * empr / lot), dens=f1(N / (lot / 10000)), h1=f2(hF['B1']), npl=NPL, need=need, fel=felled, pla=planted)
a1 = fill('<div class="a1"><div class="a1L"><div class="a1imgs">@@i1@@@@i2@@</div><h3>Contexte et demande</h3>'
  '<p>La SIDR demande une étude de capacité sur les parcelles <b>AX 255 et AX 256</b>, chemin Grand Canal à Saint-André : combien de logements collectifs peut-on loger, avec quel stationnement et quels accès, en zone <b>Ub1</b> du PLU et zone <b>B2</b> du PPRN. '
  'La demande (R. Rouanet, 20/10/2026) vise <b>60 % LLI et 40 % PLS</b>, une mixité cible de <b>5 % de T1, 40 % de T2, 40 % de T3 et 15 % de T4</b> (surfaces de 35, 54, 68 et 81 m²), des T4 en villas, et <b>deux places par logement dès le T3</b> (une pour les T1 et T2). Deux scénarios sont demandés : <b>max</b> (PLU et PPRN, sans la limite communale de R+2) et <b>idéal R+2</b>. Ce dossier développe l\'idéal R+2 ; le scénario max (R+2 + combles) est estimé en A.16.</p>'
  '<p>Document de travail interne (indice 0, version ' + VER.lstrip('v') + ') : le devis 26-07 n\'est pas confirmé accepté et <b>rien n\'est envoyé à la SIDR</b>.</p>'
  '<h3>Décisions de l\'architecte (20/10 – 04/11)</h3><ul><li><b>Hauteur</b> : R+3 impossible ; maximum R+2 (PLU Ub1 : 9 m à l\'égout, 12 m au faîtage).</li>'
  '<li><b>PPRN</b> : zone B2 confirmée ; R1 inconstructible, voirie et accès admis, aucun stationnement collectif en R1.</li>'
  '<li><b>Base</b> : variante houseg V47R remixée au programme SIDR, puis plan de rez-de-chaussée retenu le 31/10 : trois bâtiments autonomes, un seul style (murs blancs, tôle grise, monopente, brise-soleil et ajouré), une varangue à chaque niveau, avancées de cages conservées, garde-corps à montants verticaux, mur de moellons et portails sur le chemin.</li>'
  '<li><b>Programme</b> : l\'excédent de places a servi à ajouter des logements ; ' + str(nT['T1']) + ' T1 (' + f1(mixe['T1']) + ' %) acceptés ; 0 logement accessible sans escalier accepté (point de vigilance, A.15).</li><li><b>Scénario max</b> (04/11) : combles en niveau en plus, deux pans + lucarnes comparé au mansart, coursive des combles à l\'air libre ; déficit de places chiffré seulement (A.16).</li></ul></div>'
  '<div class="a1R"><h3>Chiffres clés du scénario idéal R+2</h3>@@kv@@@@brief@@'
  '<div class="warn" style="margin-top:3mm"><b>Ce que ce document n\'est pas</b> : ni un dossier de permis de construire, ni une vérification réglementaire complète. Les règles non lues sont signalées « à valider » ; les valeurs estimées sont marquées « estimé » ; aucune donnée n\'a été inventée. Les données manquantes sont listées en A.17.</div>'
  '<h3>Sources</h3><p class=note>Cadastre et BD TOPO IGN (via le projet BVE), RGE ALTI 1 m et LiDAR HD IGN, orthophoto IGN Géoplateforme (2026), PPRN Saint-André BRGM (avril 2026, PEIGEO, 1/5000), PLU de Saint-André approuvé le 02/07/2025 (règle lue le 20/10/2026), projet BVE <i>' + os.path.basename(PROJET)[:-5] + '</i> (copie habillée du projet de rez-de-chaussée retenu) et mesures <i>' + MESURES + '</i> du 31/10/2026.</p></div></div>',
  i1=fig('assets/img/situation-commune.jpg', 'Commune de Saint-André : l\'étoile marque le lot AX 255 + AX 256 (%s m², %s logements étudiés ; orthophoto IGN, nord en haut)' % (sep(lot), N), 'sq'), i2=fig('assets/img/situation-quartier.jpg', 'Quartier : le lot AX 255 + AX 256 (contour orange) et le chemin Grand Canal à l\'est (orthophoto IGN, nord en haut)', 'sq'), kv=kv,
  brief=fill('<div class="brief"><div class="card"><b class=t>Capacité</b>@@N@@ logements (@@d@@ / ha), SHAB @@s@@ m² ; mixité @@a@@/@@b@@/@@c@@/@@e@@ (T1 à T4) pour 5/40/40/15 %.</div>'
    '<div class="card"><b class=t>Stationnement et accès</b>@@npl@@ places posées pour @@need@@ requises, déficit 0 ; trois portails, un par bâtiment.</div>'
    '<div class="card"><b class=t>Scénario max (A.16)</b>@@nmax@@ logements estimés (R+2 + combles, +@@amax@@) ; @@reqmax@@ places requises pour @@npl@@ posées : déficit de @@defmax@@ ; ascenseur obligatoire.</div>'
    '<div class="card"><b class=t>Écarts et vigilances</b>@@ec@@ ; 0 logement accessible sans escalier ; mur plein sur rue (PPRN).</div></div>',
    nmax=BX['lucarnes']['n'], amax=BX['lucarnes']['ajout'], reqmax=BX['lucarnes']['req'], defmax=BX['lucarnes']['deficit'], N=N, d=f1(N / (lot / 10000)), s=sep(shab), a=nT['T1'], b=nT['T2'], c=nT['T3'], e=nT['T4'], npl=NPL, need=need, ec=((lambda t: t[0].upper() + t[1:])(' ; '.join(ECARTS)) if ECARTS else 'Distance entre bâtiments (%s m) et façades (%s) conformes' % (f1(d12), ' / '.join(f1(lens[k]) for k in ('B1', 'B2', 'B3'))))))
P.append(page('A.1', 'Contexte, demande SIDR et chiffres clés', a1))

# ── A.2 site ──
sA2 = fill('<div class="a2"><div class="a2m"><div class="fig">@@topo@@<div class="cap">Topographie de l\'assiette (courbes de niveau 1 m du RGE ALTI 1 m sur orthophoto IGN). Sol de @@hmin@@ à @@hmax@@ m NGR, pente moyenne @@pente@@ % vers l\'est.</div></div>'
  '<div class="fig">@@ppr@@<div class="cap">PPRN Saint-André (BRGM, avril 2026, flux PEIGEO) sur l\'orthophoto : zone rouge R1 (le long du chemin et en travers du sud) et B3 sur le reste du lot. La zone B2 confirmée par l\'architecte n\'apparaît pas sur cet extrait.</div></div></div>'
  '<div class="a2t"><h3>Le site</h3><p>Lot de <b>@@lot@@ m²</b> (AX 255 + AX 256), de forme irrégulière, bordé à l\'est par le <b>chemin Grand Canal</b> (trois côtés sur voie). Sol entre <b>@@hmin@@ et @@hmax@@ m NGR</b> (RGE ALTI 1 m ; Δ @@dz@@ m), pente moyenne <b>@@pente@@ %</b> : terrain quasi plat. Lot très arboré (@@ntr@@ arbres relevés, lot et abords, dont @@fel@@ abattus).</p>'
  '<h3>Topographie : état des données</h3><ul><li>MNT RGE ALTI 1 m et MNT LiDAR HD (classe 2) : écart moyen de @@dif@@ m sur le lot. <b>Aucun relevé de géomètre</b> : les cotes sont indicatives.</li>'
  '<li>Sol fini du RDC à @@r1@@ (B1), @@r2@@ (B2) et @@r3@@ m NGR (B3) : <b>RDC à ±0,00 sur le terrain naturel</b>, sans remblai ni déblai chiffré.</li></ul>'
  '<h3>PPRN</h3><p>Sur l\'extrait PEIGEO, la zone <b>R1</b> couvre <b>@@r1lot@@ m²</b> du lot (@@r1p@@ %) et la zone B3 @@b3@@ m² ; le plan de bornage annonce 286 m² en zone rouge sur AX 255 seule : écart à lever. Rien n\'est dessiné en R1 : <b>@@in@@ m²</b> de bâti ou de stationnement dans la zone (extrait PEIGEO et exclusion du projet), l\'élément le plus proche à @@dr1@@ m (poche extérieure) ; seule la voirie (@@vr1@@ m dans le projet) la traverse, ce qui est admis.</p>'
  '<div class="warn"><b>Cote de référence PPRN non disponible</b> : hypothèses du rapport = rez en stationnement ouvert sur poteaux à ±0,00, planchers de logements à +3,00 m (R+1) et +6,00 m (R+2), aucun sous-sol. À confirmer avec le règlement B2.</div>'
  '<img src="assets/img/07-heliodon.png" style="width:62mm;margin-top:3mm;border:1px solid #ddd"><div class="cap2">Course du soleil sur le site (héliodon de l\'éditeur BVE).</div></div></div>',
  topo=inline(os.path.join(OUT, 'topo_overlay.svg')), ppr=inline(os.path.join(OUT, 'ppr_map.svg')), hmin=f1(TP['hmin']), hmax=f1(TP['hmax']), pente=f1(TP['slope']), lot=sep(lot), dz=f1(TP['dz']), ntr=len(Q['trees']), fel=felled,
  dif=f2(abs(TP['diff_lot_mean'])), r1=f2(B['B1']['rdc']), r2=f2(B['B2']['rdc']), r3=f2(B['B3']['rdc']), r1lot=sep(r1_lot), r1p=f1(100 * r1_lot / lot), b3=sep(PP['stats'].get('B3', {}).get('assiette', 0)), **{'in': f1(in_r1)}, dr1=f2(d_r1), vr1=f1(M['enR1_m']))
P.append(page('A.2', 'Site — topographie et PPRN', sA2))

# ── A.3 ──
cells = [('01-assiette-plan', 'Le lot sur la vue de l\'éditeur : arbres, bâtiments voisins, limites cadastrales.'), ('03-limites-plan', 'Limites et enveloppe constructible (reculs de 3 m, hors zone R1).'),
         ('04-analyse-hours', 'Calque « heures » de l\'éditeur BVE (ensoleillement du sol) : lecture qualitative, échelle non reproduite.'), ('05-analyse-noise', 'Calque « bruit » de l\'éditeur BVE : lecture qualitative, échelle non reproduite.'),
         ('06-analyse-slope', 'Calque « pente » de l\'éditeur BVE avec écoulements : pente faible, écoulements vers l\'est.')]
a3 = fill('<div class="a3"><div class="a3g">@@c@@<div class="a3t"><h3>Lecture du site</h3><ul><li><b>Végétation dense</b> : @@n@@ arbres relevés (lot et abords), @@f@@ abattus par l\'implantation ; diagnostic phytosanitaire non fait. Une bande plantée est prévue en limite séparative.</li>'
  '<li><b>Voisinage</b> : bâti résidentiel sur le pourtour (BD TOPO, orthophoto) ; B1 et B2 perpendiculaires au chemin, B3 au sud.</li><li><b>Trois côtés sur voie</b> : trois portails véhicules sur le chemin (A.14).</li>'
  '<li><b>Zone rouge R1</b> : une bande le long du chemin et une bande diagonale entre B2 et B3 ; seule la voirie la traverse.</li><li><b>Absent du dossier</b> : photographies du site, relevé de géomètre, plan de réseaux, diagnostic des arbres.</li></ul></div></div></div>',
  c=''.join(fig('assets/img/%s.png' % n, c_, 'cell') for n, c_ in cells), n=len(Q['trees']), f=felled)
P.append(page('A.3', 'Analyse du site — calques de l\'éditeur BVE', a3))

# ── A.4 règles ──
def plr(cat, rule, pv, st, note=''): return '<tr><td class=cat>%s</td><td>%s</td><td>%s</td><td class=c>%s</td><td class=nt>%s</td></tr>' % (cat, rule, pv, tag(st), note)
fac_ko = [k for k in ('B1', 'B2', 'B3') if lens[k] > plu['facadeMax']]
ROWS = [
  plr('Destination', 'logement collectif autorisé en Ub', '%d logements collectifs LLI / PLS' % N, 'ok', 'à confirmer sur le texte'),
  plr('Hauteur', 'Ub1 : %s m à l\'égout, %s m au faîtage' % (f1(plu['hMax']), f1(plu['hMaxFaitage'])), 'égout (bas du monopente) à <b>%s m</b> (B1), %s m (B2), %s m (B3) ; haut à <b>%s m</b> (B1), %s m (B2), %s m (B3) au-dessus du sol fini' % (f1(hE['B1']), f1(hE['B2']), f1(hE['B3']), f1(hF['B1']), f1(hF['B2']), f1(hF['B3'])), 'ok' if max(hE.values()) <= plu['hMax'] and max(hF.values()) <= plu['hMaxFaitage'] else 'ko',
      'mesuré sur la maquette 3D (GLB) ; règle de mesure de la hauteur (égout, faîtage, terrain naturel) à confirmer'),
  plr('Niveaux', 'R+2 maximum (décision 20/10)', 'R+2 (B1, B2) · R+1 (B3)', 'ok', 'R+3 écarté'),
  plr('Recul sur voie', '≥ %s m' % f1(plu['reculs']['voie']), 'min. %s m' % f1(d_voie), 'ok' if d_voie >= plu['reculs']['voie'] else 'ko', ''),
  plr('Recul sur limites séparatives', '≥ %s m' % f1(plu['reculs']['lateral']), 'min. %s m' % f1(d_lat), 'ok' if d_lat >= plu['reculs']['lateral'] else 'ko', ''),
  plr('Distance entre bâtiments', '≥ %s m entre logements collectifs d\'une même propriété (art. 2.1.4)' % f1(plu['distEntreBatiments']), 'B1–B2 : <b>%s m</b> · B2–B3 : %s m · B1–B3 : %s m' % (f1(d12), f1(d23), f1(d13)), 'ko' if min(d12, d23, d13) < plu['distEntreBatiments'] else 'ok', ('non conforme : cour B1–B2 de %s m au lieu de %s m ; à traiter ou à justifier' % (f1(d12), f1(lim_dist))) if dist_ko else ('conforme : %s m retenus (décision 31/10)' % f1(d12))),
  plr('Longueur de façade', '≤ %s m (art. 2.2.1)' % f1(plu['facadeMax']), 'B1 : <b>%s m</b> · B2 : %s m · B3 : %s m' % (f1(lens['B1']), f1(lens['B2']), f1(lens['B3'])), 'chk' if fac_ko else 'ok', ('dépassement : ' + ', '.join('%s +%s m' % (k, f1(lens[k] - lim_fac)) for k in fac_ko) + ' ; la règle vise-t-elle les façades continues ? à valider') if fac_ko else 'conforme (B1 ramené à 40 m maximum, décision 31/10)'),
  plr('Emprise (CES)', 'non limitée en Ub1', '%s %% du lot' % f1(100 * empr / lot), 'ok', 'aucun CES lu'),
  plr('Pleine terre', '≥ %d %% du lot' % plu['pleineTerreMinPct'], 'non calculée', 'chk', 'sols perméables du RDC, poche et voies à chiffrer'),
  plr('Stationnement (PLU)', '1 place par logement locatif aidé', '%d posées pour %d logements' % (NPL, N), 'ok' if NPL >= N else 'ko', ''),
  plr('Stationnement (SIDR)', '1 place par T1 et T2, 2 dès le T3 : <b>%d</b> requises' % need, '<b>%d posées, %d atteintes</b> : déficit %d' % (NPL, M['placesAtteintes'], max(0, need - M['placesAtteintes'])), 'ok' if NPL >= need else 'ko', 'excédent de %d place' % (NPL - need)),
  plr('Places PMR', '5 %% des places : %d' % pmr_need, '%d places PMR' % pmr_have, 'ok' if pmr_have >= pmr_need else 'ko', 'à confirmer sur l\'arrêté du 24/12/2015'),
  plr('Ascenseur', 'non obligatoire jusqu\'à R+2 inclus (règle circulations-operation)', 'aucun ascenseur (noyaux sans ascenseur à R+2)', 'ok', 'décision 29/10 ; accessibilité : voir A.15'),
  plr('Accessibilité des logements', 'accès de plain-pied aux logements à définir selon la règle applicable', '<b>0 logement accessible sans escalier</b> (R+1, R+2 ; RDC de B3 : 1 T2)', 'chk', 'accepté par l\'architecte (« moins bien ») ; point de vigilance, A.15'),
  plr('Clôture sur rue', 'non trouvée dans la règle Ub1 ; plafond de 2 m sur voie en Ub (règles communes TERLAB)', 'mur plein de moellons de 1,60 m, 3 portails de 3,50 m', 'chk', 'règle de clôture du PLU à lire'),
  plr('PPRN — transparence hydraulique', 'prescriptions B3 / B2 : clôtures transparentes (hypothèse à vérifier)', 'mur plein <b>opaque</b> de %s m sur rue' % f1(mur_len), 'chk', 'parade (bahut + claire-voie, barbacanes) écartée le 30/10 : vigilance'),
  plr('PPRN — zone R1', 'inconstructible ; voirie et accès admis ; aucun stationnement collectif', '%s m² de bâti ou de places en R1 · voirie %s m' % (f1(in_r1), f1(M['enR1_m'])), 'ok' if in_r1 < 0.05 else 'ko', 'plan de bornage : 286 m² sur AX 255, extrait PEIGEO : %s m² sur le lot' % sep(r1_lot)),
  plr('PPRN — zone B2', 'plancher habitable au-dessus de la cote de référence ; sous-sol interdit', 'aucun sous-sol ; rez en stationnement ouvert ; logements à +3,00 m', 'chk', 'cote de référence non disponible'),
  plr('Isolement du parking', 'sas protégeant l\'escalier du feu', 'sas de 6 m² et parois pleines de 0,20 m (règle moteur isolementParking) à l\'escalier arrière de B1 et B2', 'chk', 'résistance au feu à valider avec un bureau de contrôle'),
  plr('Incendie', 'un noyau par tranche de 25 m (valeur d\'usage)', 'escalier à chaque extrémité ; distance max porte–escalier : B1 %s m, B2 %s m' % (f1(M['corps']['B1']['distMaxPorteEscalier']), f1(M['corps']['B2']['distMaxPorteEscalier'])), 'chk', 'famille d\'habitation, accès engins et giration non vérifiés'),
]
a4 = ('<div class="a4"><table class="plut"><tr><th style="width:34mm">Règle</th><th>Texte (PLU Ub1 / PPRN)</th><th>Projet</th><th style="width:16mm">Verdict</th><th style="width:70mm">Remarque</th></tr>' + ''.join(ROWS) + '</table>'
  + fill('<p class=note style="margin-top:3mm">Règle lue dans <i>data/collectif/regles/saint-andre-ub1-sidr.json</i> (PLU de Saint-André approuvé le 02/07/2025, articles Ub 2.1.1 à 2.3.3 ; PPRN BRGM avril 2026). Les statuts « à confirmer » ne sont pas levés par ce rapport. Une règle d\'architecture non listée n\'est pas inventée : elle figure en A.17 comme « à valider ».</p>'
         '<div class="a4w"><div class="warn"><b>@@t1@@</b> @@e1@@</div><div class="warn"><b>Vigilances</b> : 0 logement accessible sans escalier (écrit à la SIDR, sans envoi) ; mur plein de moellons sur rue en zone inondable (validé le 31/10, vigilance conservée) ; sas et parois d\'isolement du parking à faire valider ; règle de mesure de la hauteur à confirmer.</div></div></div>',
         t1='Écarts à trancher :' if ECARTS else 'Écarts réglés le 31/10 :', e1=('; '.join(ECARTS)) if ECARTS else 'B1 et B2 écartés à %s m (12 m, art. 2.1.4) ; B1 ramené à %s m (40 m maximum, art. 2.2.1).' % (f1(d12), f1(lens['B1']))))
P.append(page('A.4', 'Règles du PLU Ub1 et du PPRN — le projet face aux règles', a4))

# ── A.5 plan masse ortho ──
legend = fill('<div class="leg"><h4>Légende</h4><h5>Limites</h5>'
  '<div class="li"><svg width="14mm" height="8mm" viewBox="0 0 14 8"><line x1="1" y1="4" x2="13" y2="4" stroke="#ff8a1f" stroke-width="1.4"/></svg><span>limite du lot AX 255 + 256 (@@lot@@ m²)</span></div>'
  '<div class="li"><svg width="14mm" height="8mm" viewBox="0 0 14 8"><line x1="1" y1="4" x2="13" y2="4" stroke="#ffe29a" stroke-width="0.8" stroke-dasharray="2 1.4"/></svg><span>enveloppe constructible (reculs de 3 m)</span></div>'
  '<div class="li"><svg width="14mm" height="8mm" viewBox="0 0 14 8"><rect x="2" y="1.5" width="10" height="5" fill="url(#r1L)" stroke="#e23b2e" stroke-width="0.5"/></svg><span>PPRN zone R1, inconstructible (extrait PEIGEO)</span></div>'
  '<div class="li"><svg width="14mm" height="8mm" viewBox="0 0 14 8"><line x1="1" y1="4" x2="13" y2="4" stroke="#6b4a2b" stroke-width="2"/></svg><span>mur de moellons de 1,60 m sur le chemin (@@mur@@ m)</span></div><h5>Projet</h5>'
  '<div class="li"><svg width="14mm" height="8mm" viewBox="0 0 14 8"><rect x="2" y="1.5" width="10" height="5" fill="#c7663b" fill-opacity="0.6" stroke="#2b1a0c" stroke-width="0.5"/></svg><span>B1, B2 (R+2) et B3 (R+1)</span></div>'
  '<div class="li"><svg width="14mm" height="8mm" viewBox="0 0 14 8"><rect x="2" y="1.5" width="10" height="5" fill="#fff" stroke="#333" stroke-width="0.4"/></svg><span>places 2,30 × 5,00 m (@@npl@@)</span></div>'
  '<div class="li"><svg width="14mm" height="8mm" viewBox="0 0 14 8"><rect x="2" y="1.5" width="10" height="5" fill="#2f78c8"/></svg><span>places PMR (@@pmr@@)</span></div>'
  '<div class="li"><svg width="14mm" height="8mm" viewBox="0 0 14 8"><line x1="1" y1="4" x2="13" y2="4" stroke="#bbb" stroke-width="4"/><line x1="1" y1="4" x2="13" y2="4" stroke="#333" stroke-width="0.4" stroke-dasharray="2 1.5"/></svg><span>voies internes, 5,00 m (@@voie@@ m)</span></div>'
  '<div class="li"><svg width="14mm" height="8mm" viewBox="0 0 14 8"><polygon points="7,1 12,7 2,7" fill="#c0392b"/></svg><span>portails véhicules (@@np@@)</span></div>'
  '<div class="li"><svg width="14mm" height="8mm" viewBox="0 0 14 8"><polygon points="7,1 12,7 2,7" fill="#1f5fa8"/></svg><span>portillons piétons (3)</span></div>'
  '<div class="li"><svg width="14mm" height="8mm" viewBox="0 0 14 8"><g stroke="#e23b2e" stroke-width="0.9"><line x1="4" y1="1.5" x2="10" y2="6.5"/><line x1="4" y1="6.5" x2="10" y2="1.5"/></g></svg><span>arbre abattu (@@fel@@)</span></div>'
  '<svg width="0" height="0"><defs><pattern id="r1L" width="3" height="3" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="3" stroke="#e23b2e" stroke-width="0.7"/></pattern></defs></svg>'
  '<h5>Principe</h5><p style="font-size:8.4pt;margin-top:1mm">Trois bâtiments autonomes, un portail et un portillon chacun : <b>B1</b> (@@l1@@ × 11,4 m, R+2, 12 logements) et <b>B2</b> (@@l2@@ × 11,4 m, R+2, 8 logements) perpendiculaires au chemin, rez ouvert en stationnement sur poteaux ; '
  '<b>B3</b> (@@l3@@ × 11,8 m, R+1 sur un rez à logement et hall, 4 logements) au sud ; une rangée de places sous jardinière entre B1 et B2 ; poche extérieure de @@poche@@ places. Plantation en limite, sauf sur rue (mur de moellons).</p></div>',
  lot=sep(lot), mur=f1(mur_len), npl=NPL, pmr=pmr_stalls, voie=f1(M['voie_m']), np=n_portails, fel=felled, l1=f1(lens['B1']), l2=f1(lens['B2']), l3=f1(lens['B3']), poche=p_poche)
P.append(page('A.5', 'Plan masse sur orthophoto — trois portails, mur de moellons', '<div class="planrow"><div class="plancol">' + inline(os.path.join(OUT, 'plan_couleur.svg')) + '</div>' + legend + '</div>', 'planpage'))

# ── A.6 / A.7 / A.8 plans ──
def _svg(p): return open(os.path.join(AS, 'pieces', p + '.svg'), encoding='utf-8').read()
_pm = _svg('plan-masse-v1')
_pm = re.sub(r'(<text x="1080" y=")1176(" text-anchor="end" font-size="10" fill="#555">Plan de masse)', r'\g<1>1201\g<2>', _pm)     # le titre ne chevauche plus la légende
open(os.path.join(AS, 'pieces', 'plan-masse-v1.svg'), 'w', encoding='utf-8').write(_pm)
_n_res = sum(len(p['stalls']) for p in V['parks'] if p['kind'] != 'voie')
_rd = _svg('dessin-v1-niveau-RDC')
_rd = _rd.replace('Parking sous les lames · places de la poche du haut', 'Stationnement couvert · %d places sous les corps et la rangée' % _n_res)    # libellé tiré des places du projet
open(os.path.join(AS, 'pieces', 'dessin-v1-niveau-RDC.svg'), 'w', encoding='utf-8').write(_rd)
P.append(page('A.6', 'Plan masse coté et plan du rez-de-chaussée', '<div class="g2 plans"><figure class="pl"><img src="assets/pieces/plan-masse-v1.svg" style="height:232mm"><figcaption>Plan masse coté du projet BVE (fond cadastre et BD TOPO) : implantation, cotes aux limites, places, voies, arbres.</figcaption></figure>'
  '<figure class="pl"><img src="assets/pieces/dessin-v1-niveau-RDC.svg" style="height:232mm"><figcaption>Plan du rez-de-chaussée : stationnement couvert sur poteaux sous B1 et B2, rangée de places sous jardinière entre B1 et B2, sas de 6 m² isolés du parking au pied des escaliers arrière, poche extérieure, voies et allées piétonnes, RDC de B3 (hall et T2). Zone R1 hachurée : seule la voirie la traverse.</figcaption></figure></div>'))
P.append(page('A.7', 'Plans des niveaux R+1 et R+2', fill('<div class="g2 plans"><figure class="pl"><img src="assets/pieces/niveau-R1-crop.svg" style="height:@@h@@mm"><figcaption>Plan du R+1 (+3,00 m) : @@a@@ logements (B1 @@a1@@, B2 @@a2@@, B3 @@a3@@).</figcaption></figure>'
  '<figure class="pl"><img src="assets/pieces/niveau-R2-crop.svg" style="height:@@h@@mm"><figcaption>Plan du R+2 (+6,00 m) : @@b@@ logements (B1 @@b1@@, B2 @@b2@@) ; B3 s\'arrête au R+1.</figcaption></figure></div>'
  '<p class=note>Plans de la planche BVE recadrés sur les corps (sans cartouche ni barre d\'échelle ; plans cotés à 1/200 en A.8) ; fond cadastre et BD TOPO. Les logements du RDC (un T2 dans B3) sont au plan du rez, A.6.</p>'
  '<h3>Logements par niveau</h3><table class="grid" style="width:150mm"><tr><th>Niveau</th><th class=n>B1</th><th class=n>B2</th><th class=n>B3</th><th class=n>Total</th></tr>@@rows@@</table>',
  h=int(min(215, 190 / _ar)), a=nlog('R+1'), a1=nlog('R+1', 'B1'), a2=nlog('R+1', 'B2'), a3=nlog('R+1', 'B3'), b=nlog('R+2'), b1=nlog('R+2', 'B1'), b2=nlog('R+2', 'B2'),
  rows=''.join('<tr><td>%s</td>%s<td class=n><b>%d</b></td></tr>' % (lv, ''.join('<td class=n>%s</td>' % (nlog(lv, k) or '—') for k in ('B1', 'B2', 'B3')), nlog(lv)) for lv in ('RDC', 'R+1', 'R+2')))))
def cell(src, cap, h=118): return '<figure class="pl"><img src="assets/pieces/%s.svg" style="height:%dmm"><figcaption>%s</figcaption></figure>' % (src, h, cap)
P.append(page('A.8', 'Plans par corps — 1/200', fill('<div class="g3 a8">@@c@@<div class="a8t"><h3>Lecture des plans</h3><p>Trame de 0,30 m, profondeur 11,40 m, coursive de distribution au nord, varangue au sud à chaque niveau habité ; chaque bâtiment a son escalier à chaque extrémité (avancées hors dalle conservées), sans ascenseur à R+2.</p>'
  '<p>Au rez de B1 et B2 : stationnement sur poteaux, sas de 6 m² au pied de l\'escalier arrière, plus de hall arrière. Les alertes du moteur de plans sont en A.17.</p></div></div>',
  c=cell('dessin-v1-BtB1-plan-RDC', 'B1 — rez : stationnement sous la lame, escalier avant, sas et escalier arrière.') + cell('dessin-v1-BtB1-plan-R1', 'B1 — étage courant (R+1 et R+2) : %d logements par niveau (%s).' % (nlog('R+1', 'B1'), comp('B1', 'R+1'))) +
    cell('dessin-v1-BtB2-plan-R1', 'B2 — étage courant : %d logements par niveau (%s).' % (nlog('R+1', 'B2'), comp('B2', 'R+1'))) + cell('dessin-v1-BtB3-plan-RDC', 'B3 — rez : hall et T2 (inversés le 30/10).', 100) + cell('dessin-v1-BtB3-plan-R1', 'B3 — R+1 : %d logements (%s).' % (nlog('R+1', 'B3'), comp('B3', 'R+1')), 100))))

# ── A.9 coupes et façades (toutes extraites du GLB détaillé : toit réel) ──
def svgfig(f, cap): return '<div class="fig sx1">%s<div class="cap">%s</div></div>' % (inline(os.path.join(OUT, f)), cap)
cps = ''.join(svgfig('coupe_%s.svg' % k, 'Coupe transversale de %s au milieu de la lame, extraite de la maquette 3D (dalles, poteaux, murs, toiture monopente ; ouvertures non remplies) ; terrain RGE ALTI + LiDAR ; cotes en m NGR.' % k) for k in ('B1', 'B2', 'B3'))
els = (svgfig('facade_long.svg', 'Élévation sur les faces à varangues (regard au cap %.0f°, perpendiculaire aux corps), tirée du GLB détaillé dans son contexte (terrain, voisins BD TOPO, arbres) ; cotes en m NGR, haut = haut du monopente.' % EL['brg_long']) +
       svgfig('facade_nord.svg', 'Élévation sur les faces à coursives et cages d' + chr(39) + 'escalier (regard au cap %.0f°), tirée du GLB.' % EL['brg_nord']) +
       svgfig('facade_ouest.svg', 'Élévation depuis le fond du lot, regard cap %.0f° : pignons ouest de B1, B2 et B3.' % EL['brg_ouest']) +
       svgfig('facade_rue.svg', 'Élévation depuis le chemin Grand Canal, regard le long des corps (cap %.0f°) : pignons de B1, B2 et B3.' % EL['brg_rue']))
P.append(page('A.9', 'Coupes et façades', '<div class="a9n"><div class="a9nl">' + cps + '</div><div class="a9nr">' + els + '</div></div>'))

# ── A.10 vues 3D ──
P.append(page('A.10', 'Vues de la maquette 3D', '<div class="vues"><div class="persp"><figure class="big"><div class="vimg"><img src="assets/img/base-aerienne.png"></div><figcaption>Vue de base aérienne de la maquette détaillée (trois quarts depuis le sud-est).</figcaption></figure>'
  '<figure><div class="vimg"><img src="assets/img/base-rue-portails.png"></div><figcaption>Vue de base depuis le chemin : mur de moellons, portails, bâtiments.</figcaption></figure>'
  '<figure><div class="vimg"><img src="assets/img/base-rue-b3.png"></div><figcaption>Vue de base depuis le chemin, côté B3.</figcaption></figure></div>'
  '<p class=note>Vues de l\'éditeur BVE et rendus de la maquette (RGE ALTI, LiDAR HD, BD TOPO, orthophoto IGN, GLB détaillé : murs blancs, toit monopente gris, brise-soleil, mur de moellons). Volumétries indicatives ; ces vues de base guident les perspectives d\'ambiance de la page suivante. '
  'B3 est couvert d\'un seul pan de monopente (une bande), choix retenu par l\'architecte le 31/10.</p></div>'))

# ── A.11 perspectives IA ──
def ia(v, k, cap): return '<figure><div class="vimg"><img src="assets/img/%s-nano-%d.png"></div><figcaption>%s</figcaption></figure>' % (v, k, cap) if (v, k) in IA else ''
P.append(page('A.11', 'Perspectives d\'ambiance générées par IA — non contractuelles', '<div class="iag">' +
  ia('rue-portails', 1, '<b>Rue, portails et mur — variante 1.</b> La plus fidèle : mur de moellons, voie, rez ouvert sur poteaux, monopente gris, lames verticales de la cage. Écarts : la lumière est de fin de journée ; claustra et brise-soleil sont interprétés ; portails peu lisibles.') +
  ia('rue-portails', 2, '<b>Rue, portails et mur — variante 2.</b> <u>Trahison de couleur</u> : panneaux et escalier rouges absents du projet (murs blancs uniquement) ; la voie est rendue en béton clair ; B3 apparaît à droite en dents de scie.') +
  ia('rue-b3', 1, '<b>Rue côté B3 — variante 1.</b> <u>Trahison de géométrie</u> : B3 est rendu avec un grand toit à deux pans et un pignon, et un rez rouge ; le mur de moellons est à peine visible ; les bâtiments voisins sont mal placés.') +
  ia('rue-b3', 2, '<b>Rue côté B3 — variante 2.</b> Monopente gris et mur de moellons bien repris. <u>Trahison</u> : le rez de B3 est rendu ouvert sur poteaux alors qu' + chr(39) + 'il est fermé (hall et T2).') +
  ia('aerienne', 1, '<b>Aérienne — variante 1.</b> Deux barres B1 et B2 parallèles à toit gris et claustra, fidèles ; B3 au premier plan est hors cadre. <u>Écart</u> : le mur et les portails ne se lisent pas.') +
  ia('aerienne', 2, '<b>Aérienne — variante 2.</b> La meilleure : B1, B2 et B3 en place, rez ouvert, mur sur le chemin, quartier créole. <u>Écart</u> : B3 est coupé par le bord de l' + chr(39) + 'image ; la rangée de places de la cour est rendue en simple stationnement.') +
  '</div><p class=note>Perspectives d\'ambiance générées par IA (Nano Banana via Leonardo) à partir des vues de base de la maquette, non contractuelles. Elles gardent le style (murs blancs, tôle grise, mur de moellons) mais trahissent parfois la géométrie (niveaux, rez de B3, composition aérienne) : seules la vue 1 de la rue des portails, la vue 2 côté B3 (réserve sur le rez) et la vue aérienne 2 sont retenues comme représentatives ; les autres sont montrées à titre de contrôle et de signalement.</p>', 'vues'))

# ── A.12 programme et types ──
rows = ''
for b in F['batiments']:
    for n in b['niveaux']:
        l = n['logements']; nl = sum(l.values())
        rows += '<tr><td>%s</td><td>%s</td><td>%s</td>%s<td class=n>%d</td><td class=n>%s</td><td class=n>%s</td></tr>' % (b['name'], n['level'], 'Logements' if nl else ('Stationnement sous poteaux' if n.get('parking') else 'Communs'), ''.join('<td class=n>%s</td>' % (l.get(k) or '—') for k in ('T1', 'T2', 'T3', 'T4')), nl, f1(n['shab']) if n['shab'] else '—', f1(n['sdp']) if n['sdp'] else '—')
    t = b['totaux']; l = t['logements']
    rows += '<tr class=sub><td colspan=3>Total %s</td>%s<td class=n>%d</td><td class=n>%s</td><td class=n>%s</td></tr>' % (b['name'], ''.join('<td class=n>%s</td>' % (l.get(k) or '—') for k in ('T1', 'T2', 'T3', 'T4')), t['nLogts'], f1(t['shab']), f1(t['sdp']))
rows += '<tr class=tot><td colspan=3>TOTAL — %d logements</td>%s<td class=n>%d</td><td class=n>%s</td><td class=n>%s</td></tr>' % (N, ''.join('<td class=n>%d</td>' % nT[k] for k in nT), N, f1(shab), f1(sdp))
mx = ''.join('<tr><td>%s</td><td class=n>%d</td><td class=n>%s %%</td><td class=n>%s %%</td><td class=n>%s</td><td class=n>%d m²</td><td class=n>%s m²</td><td class=n>%s</td></tr>' % (k, nT[k], f1(mixe[k]), f1(100 * parts[k]), f1(N * parts[k]), cibles[k], f1(shab_moy[k]), ('+' + f1(shab_moy[k] - cibles[k]))) for k in nT)
a12 = fill('<div class="a11"><div class="a11a"><h3>Programme par corps et par niveau</h3><table class="grid"><tr><th>Corps</th><th>Niveau</th><th>Destination</th><th class=n>T1</th><th class=n>T2</th><th class=n>T3</th><th class=n>T4</th><th class=n>Logts</th><th class=n>SHAB m²</th><th class=n>SDP m² (estimée)</th></tr>@@rows@@</table>'
  '<p class=note>SHAB lue dans le moteur de plans (BVE.Logements) ; SDP = pré-dimensionnement du moteur (coursives extérieures hors SDP), estimée à ±10 %.</p>'
  '<h3>Mixité obtenue et mixité visée</h3><table class="grid"><tr><th>Type</th><th class=n>Nombre</th><th class=n>Part obtenue</th><th class=n>Part visée</th><th class=n>Nombre visé</th><th class=n>Cible SIDR</th><th class=n>SHAB moyenne</th><th class=n>Écart</th></tr>@@mx@@</table>'
  '<p>Sur @@N@@ logements, 5/40/40/15 % donnent @@vis@@ : la composition obtenue (<b>@@obt@@</b>) est la plus proche en nombres entiers ; les @@nt1@@ T1 (@@pt1@@ %) ont été acceptés par l\'architecte le 30/10, l\'écart de proportion maximal est de @@ec@@ points. '
  'Les surfaces dépassent la cible de 0 à 3 m² (travées sur trame de 0,30 m, profondeur 11,40 m). <b>Statut LLI / PLS</b> : la répartition 60 / 40 n\'est pas affectée logement par logement (@@N@@ logements : @@lli@@ LLI et @@pls@@ PLS si l\'on arrondit) ; à fixer avec la SIDR.</p></div>'
  '<div class="a11b"><h3>Logements types</h3><div class="types4poc"><img src="assets/img/types-a11.png"></div><p class=note>Plans des logements @@types@@ du projet, tracés d\'après les exports bimshow-house de BVE.Logements au tracé du POC « création collectif » (mobilier, baies, cotes, chemins d\'air de l\'alizé). '
  'Surfaces à l\'axe, comparées aux <b>cibles SIDR</b> 35, 54, 68 et 81 m². Planche complète à la page suivante.</p></div></div>',
  types=', '.join('%s (%s, B%d)' % (c_['type'], c_['role'], c_['bat']) for c_ in json.load(open(CHOIX, encoding='utf-8')) if c_['id'] in ('T1-ext', 'T2-cou', 'T3-cou', 'T4-cou')), vis=', '.join('%s %s' % (f1(N * parts[k]), k) for k in nT), obt=' / '.join(str(nT[k]) for k in nT), nt1=nT['T1'], pt1=f1(mixe['T1']), rows=rows, mx=mx, N=N, ec=f1(max(abs(mixe[k] - 100 * parts[k]) for k in nT)), lli=round(0.6 * N), pls=N - round(0.6 * N))
P.append(page('A.12', 'Programme et typologies', a12))
P.append(page('A.13', 'Logements types — planche complète', '<div class="typesfull"><img src="assets/img/planche-logements-types-A3.png"></div>'))

# ── A.14 stationnement et accès ──
ch = {c['corps']: c['longueur'] for c in M['chemins']}; pomp = {p['corps']: p for p in M['pompiers']}
def zone_nom(p):
    c = Polygon(p['poly']).centroid
    if p['kind'] == 'voie': return 'Poche extérieure'
    for k, pg in pgB.items():
        if pg.buffer(0.6).contains(c): return 'Sous %s (rez sur poteaux)' % k
    return 'Rangée de la cour entre B1 et B2 (sous jardinière R+1, décision 30/10)'
zones = [(zone_nom(p), len(p['stalls']), sum(1 for x in p['stalls'] if x.get('pmr'))) for p in V['parks']]
zt = '<table class="cmp"><tr><th>Zone de places</th><th>Places</th><th>dont PMR</th></tr>' + ''.join('<tr><td>%s</td><td class=n>%d</td><td class=n>%d</td></tr>' % z for z in zones) + '<tr class="em"><td><b>Total</b></td><td class=n><b>%d</b></td><td class=n><b>%d</b></td></tr></table>' % (sum(z[1] for z in zones), sum(z[2] for z in zones))
tbl = lambda rows_: '<table class="cmp">' + ''.join('<tr class="%s"><td>%s</td><td class=n>%s</td></tr>' % rr for rr in rows_) + '</table>'
def cm(k, key, unit=' m'): v = M['corps'].get(k, {}).get(key); return (f1(v) + unit) if isinstance(v, (int, float)) else 'n.d.'
vl = lambda pts: sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))
mesures = tbl([('', 'Portails véhicules (double 3,50 m dans le mur ; voie 5,00 m)', '%d' % n_portails), ('', 'Voies internes (axe)', '%s m (%s m en zone R1, voirie admise)' % (f1(M['voie_m']), f1(M['enR1_m']))), ('', 'Voie hors des limites du lot', '%s m' % f1(M['horsLot_m'])),
  ('', 'Places posées / requises (SIDR)', '%d / %d' % (NPL, need)), ('em', '<b>Déficit</b>', '<b>%d</b> (excédent de %d)' % (max(0, need - NPL), max(0, NPL - need))), ('', 'Places atteintes par une voie', '%d / %d' % (M['placesAtteintes'], NPL)), ('', 'Places PMR (%d requises)' % pmr_need, '%d' % pmr_have),
  ('', 'Impasse la plus longue : ' + ' / '.join(k for k in sorted(M['corps'])), ' / '.join(cm(k, 'impasse') for k in sorted(M['corps']))), ('', 'Allée libre : ' + ' / '.join(k for k in sorted(M['corps']) if 'allee' in M['corps'][k]), ' / '.join(f2(M['corps'][k]['allee']['largeurMin']) + ' m' for k in sorted(M['corps']) if 'allee' in M['corps'][k])),
  ('', 'Marche maximale place → sas ou volée', ' / '.join(cm(k, 'marcheMaxPlaceSasOuVolee') for k in sorted(M['corps']))),
  ('', 'Approche piétonne portillon → porte : ' + ' / '.join(sorted(ch)), ' / '.join(f1(ch[k]) for k in sorted(ch)) + ' m'), ('', 'Approche pompiers voie → noyau : ' + ' / '.join(sorted(pomp)), ' / '.join(f1(pomp[k]['voie']) for k in sorted(pomp)) + ' m'),
  ('', 'Conflits piétons / véhicules', '%d' % M['conflitsPietonVehicule']), ('', 'Arbres abattus', '%d' % M['arbresAbattus'])])
G = M.get('girations') or {}
vir = [(k, v) for k, lst in G.items() if isinstance(lst, list) for v in lst]
sans = [k for k, lst in G.items() if isinstance(lst, list) and not lst]
girations = ('; '.join('voie %s : virage de %.0f° (rayon d' % (k, v['angle']) + chr(39) + 'axe maximal réalisable %s m, branches de %s et %s m : à contrôler)' % (f1(v['rayonAxeMax']), f1(v['l1']), f1(v['l2'])) for k, v in vir) or 'aucun virage mesuré') + ('; voies %s : droites, sans virage' % ', '.join(sans) if sans else '') + ('; entrée de la voie M : %s m de recul' % f1(G['aM_m']) if G.get('aM_m') else '')
imps = ', '.join('sous %s %s' % (k, cm(k, 'impasse')) for k in sorted(M['corps']) if isinstance(M['corps'][k].get('impasse'), (int, float)))
if G.get('poche_allee_m'): imps += ', extérieure de la poche de B3 %s m (voie S %s m + allée de %s m, sans retournement)' % (f1((G.get('Slongueur_m') or 0) + G['poche_allee_m']), f1(G.get('Slongueur_m') or 0), f1(G['poche_allee_m']))
a14 = fill('<div class="a14"><div class="a14i"><figure><img src="assets/img/niveau0.png"><figcaption>Plan du niveau 0 (rez-de-chaussée) du projet : voies grises claires, allées piétonnes fines, places sous B1 et B2, rangée sous jardinière, poche extérieure, sas isolés.</figcaption></figure></div>'
  '<div class="a14t"><h3>Stationnement : @@npl@@ places pour @@need@@ requises</h3>@@zt@@@@mes@@'
  '<p>Chaque rez de B1 et B2 ne tient qu' + chr(39) + 'un nombre limité de places (poteaux, sas, parois d' + chr(39) + 'isolement, volées et escalier de secours retirent une part du rang théorique). Le plan regroupe les zones contiguës sous un même label « P · n ». <b>À recaler</b> : les poteaux de la rangée de la cour sur la structure ; la poche de B3, rapprochée de la rue, n\'est pas agrandie ; gaines techniques non placées ; la rangée côté B2 est abandonnée (aucune place sur la ligne verte : R1 d\'un côté, retrait PLU de l\'autre) ; la voie de cour est supprimée ; la porte du sas ne donne jamais contre une place.</p>'
  '<h3>Accès : @@np@@ portails</h3><p>Un portail par bâtiment (voies N, M, S), chacun avec son portillon piéton ; longueurs de voie : @@lv@@. Les entrées de voie sur le chemin passent dans le mur de moellons (portails de 3,50 m). <b>Impasses</b> (@@imps@@) et <b>girations</b> (@@gir@@) : acceptées le 31/10 telles quelles ; giration des véhicules non contrôlée par l' + chr(39) + 'outil.</p>'
  '<p class=note>Historique : trois scénarios d' + chr(39) + 'accès (un, deux, trois portails) ont été comparés le 28/10 sur la base V47R ; l' + chr(39) + 'architecte a ensuite retenu trois portails avec bâtiments autonomes (29/10).</p></div></div>',
  npl=NPL, need=need, zt=zt, mes=mesures, np=n_portails, lv=', '.join('%s m' % f1(vl(v['pts'])) for v in voies), imps=imps, gir=girations)
P.append(page('A.14', 'Stationnement et accès', a14))

# ── A.15 circulations, accessibilité, isolement, mur ──
a15 = fill('<div class="a15"><div class="a15a"><h3>Noyaux sans ascenseur et accessibilité</h3><p>Décision du 29/10 : pas d\'ascenseur à R+2 (règle <i>facultatifJusquaNiveau : 2</i>, règle d\'opération : non obligatoire jusqu\'à R+2 inclus). Chaque bâtiment garde son escalier à chaque extrémité (l\'escalier partagé entre B1 et B2 a été abandonné le 30/10 : évacuation).</p>'
  '<div class="warn"><b>Vigilance : 0 logement accessible sans escalier.</b> Aucun logement des niveaux R+1 et R+2 n\'est desservi par un ascenseur ; seuls les @@pp@@ logement(s) du rez sont de plain-pied. L\'architecte l\'a accepté (« moins bien ») et a autorisé le 31/10 à l\'écrire à la SIDR (<b>sans envoi</b> : la lettre reste à rédiger et à envoyer par l\'architecte). À vérifier aussi sur la règle applicable (accessibilité PMR des logements neufs, quotas, financement LLI / PLS).</div>'
  '<h3>Circulations</h3><p>Le moteur de circulations conclut « conformes, @@N@@ logements atteints depuis un portillon » ; <b>14 passages de coursive ou de palier sont sous la largeur libre de 1,20 m</b> (1,00 à 1,05 m), alerte conservée (CIRC_OP_LARGEUR). Distance maximale porte–escalier : B1 @@d1@@ m, B2 @@d2@@ m.</p>'
  '<h3>Isolement du parking et sas</h3><p>Règle du moteur (<i>block.isolementParking</i>, 31/10) : des parois pleines de 0,20 m isolent l\'escalier arrière et le sas de 6 m² du parking ; la porte du sas est sur la face sud (côté allée), jamais contre une place, avec un dégagement libre de 1,50 m jusqu\'à l\'allée ; plus de hall à l\'arrière. '
  'Résistance au feu des parois (CF 2 h au moteur) et porte du sas (étiquette « PF ½ h » à aligner) : à valider avec un bureau de contrôle. Défaut de la règle (actif ou non) : à décider.</p>'
  '<h3>Mur de moellons sur le chemin</h3><p>Mur plein de moellons, 1,60 m, @@mur@@ m de long (estimé @@net@@ m hors portails), 3 portails de 3,50 m. La règle de clôture du PLU Ub1 n\'est pas dans <i>saint-andre-ub1-sidr.json</i> (plafond de 2 m sur voie en Ub dans les règles communes). '
  '<b>Vigilance PPRN</b> : un mur plein est opaque aux écoulements ; mur plein validé par l\'architecte (30 et 31/10), parade (bahut et claire-voie, barbacanes) écartée ; vigilance conservée : à confirmer avec la zone B3/B2 et le règlement.</p></div>'
  '<div class="a15b"><figure><img src="assets/img/sas-b1.png"><figcaption>Sas et escalier arrière de B1 : parois pleines, porte sud, dégagement vers l\'allée.</figcaption></figure><figure><img src="assets/img/sas-b2.png"><figcaption>Sas et escalier arrière de B2.</figcaption></figure></div></div>',
  N=N, pp=plain_pied, d1=f1(M['corps']['B1']['distMaxPorteEscalier']), d2=f1(M['corps']['B2']['distMaxPorteEscalier']), mur=f1(mur_len), net=f1(mur_net))
P.append(page('A.15', 'Accessibilité, circulations, isolement du parking et mur sur rue', a15))

# ── A.16 scénario max : R+2 + combles (décisions du 04/11) — fragment inséré dans build_report_gc_v6.py par _patch_v6.py ──
def _mix(T, n): return ' · '.join('%s %d (%s %%)' % (k, T.get(k, 0), f1(100.0 * T.get(k, 0) / n)) for k in ('T1', 'T2', 'T3', 'T4'))
def _comb(forme, nom):
    b = next(x for x in MX['formes'][forme]['bats'] if x['name'] == nom); out = []
    for t in ('T1', 'T2', 'T3', 'T4'):
        ss = [s for tt, s in b['comb'] if tt == t]
        if ss: out.append('%d %s (%s m²)' % (len(ss), t, f1(sum(ss) / len(ss))))
    return ', '.join(out)
_L, _M, _P = BX['lucarnes'], BX['mansart'], BX['deux-pans']
_fl = lambda forme: next(x for x in MX['formes'][forme]['bats'] if x['name'] == 'Bât. B1')
_b3r2 = next(x for x in MX['formes']['lucarnes']['bats'] if x['name'] == 'Bât. B3')['r2']
_r2txt = ', '.join('%d %s' % (sum(1 for t, _ in _b3r2 if t == k), k) for k in ('T1', 'T2', 'T3', 'T4') if any(t == k for t, _ in _b3r2))
def _row(lab, a, b, c, cls=''): return '<tr class="%s"><td class=cat>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (cls, lab, a, b, c)
_req_plu = lambda n: int(math.ceil(n * plu['places']['parLogement']))
tab_max = ('<table class="cmp mx"><tr><th></th><th>Idéal R+2 (développé)</th><th>Max · deux pans + lucarnes</th><th>Max · mansart</th></tr>'
  + _row('Gabarit', 'R+2 (B1, B2) · R+1 (B3)', 'R+2 + combles (B1, B2, B3)', 'R+2 + combles (B1, B2, B3)')
  + _row('Toit', 'monopente · égout %s m, haut %s m (B1)' % (f1(hE['B1']), f1(hF['B1'])), 'deux pans %s° · égout %s m sur le mur · faîtage %s m · lucarnes' % (f1(_fl('lucarnes')['par']['pente']), f1(MX['E']), f1(MX['H'])),
         'brisis %d° jusqu’à %s m · terrasson %d° · faîtage %s m' % (_fl('mansart')['par']['brisis'], f2(_fl('mansart')['par']['cote_brisis']), _fl('mansart')['par']['terrasson'], f1(MX['H'])))
  + _row('Logements', '<b>%d</b>' % N, '<b>%d</b> (+%d)' % (_L['n'], _L['ajout']), '<b>%d</b> (+%d)' % (_M['n'], _M['ajout']), 'hl')
  + _row('Mixité', _mix(nT, N), _mix(_L['T'], _L['n']), _mix(_M['T'], _M['n']))
  + _row('Combles : profondeur à 1,80 m', '—', '%d %% (%s m sur %s)' % (round(100 * _fl('lucarnes')['fr']), f2(_fl('lucarnes')['w18']), f2(MX['bats'][0]['d'])), '%d %% (%s m sur %s)' % (round(100 * _fl('mansart')['fr']), f2(_fl('mansart')['w18']), f2(MX['bats'][0]['d'])))
  + _row('SHAB (estimée)', '%s m²' % sep(shab), '%s m² (+%s)' % (sep(shab + _L['shab_ajout']), sep(_L['shab_ajout'])), '%s m² (+%s)' % (sep(shab + _M['shab_ajout']), sep(_M['shab_ajout'])))
  + _row('Places requises (SIDR)', '%d' % need, '%d' % _L['req'], '%d' % _M['req'])
  + _row('Places posées (même rez)', '%d' % NPL, '%d' % NPL, '%d' % NPL)
  + _row('<b>Déficit (SIDR)</b>', '0', '<b class=ko>%d places</b>' % _L['deficit'], '<b class=ko>%d places</b>' % _M['deficit'], 'hl')
  + _row('Déficit (PLU, 1 place par logement aidé)', '0', '%d' % max(0, _req_plu(_L['n']) - NPL), '%d' % max(0, _req_plu(_M['n']) - NPL))
  + _row('Ascenseur', 'non (R+2)', 'obligatoire : 3 étages desservis (un par bâtiment au moins)', 'obligatoire : 3 étages desservis')
  + _row('Escalier', 'à l’air libre', 'encloisonné : plancher bas à %s m > 8 m (famille à confirmer)' % f2(MX['bats'][0]['z0']), 'encloisonné (idem)')
  + _row('Accessibilité', '0 logement sans escalier', 'tous les logements par l’ascenseur', 'tous les logements par l’ascenseur')
  + _row('Coursive des combles', '—', 'à l’air libre, %s m, une lucarne-porte par logement' % f2(MX['bats'][0]['c']), 'à l’air libre, %s m' % f2(MX['bats'][0]['c']))
  + _row('Varangue des combles', 'une à chaque niveau', '<b class=ko>aucune</b> (sous l’égout)', '%s m sous le brisis (insuffisant)' % f2(_fl('mansart')['wv']))
  + '</table>')
tab_bat = ('<table class="cmp mx2"><tr><th>Bâtiment</th><th>Ajouté</th><th>Combles · deux pans + lucarnes</th><th>Combles · mansart</th></tr>'
  + ''.join('<tr><td class=cat>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (b['name'].replace('Bât. ', ''), ('R+2 (%s) + combles' % _r2txt) if b['ajout_r2'] else 'combles',
            _comb('lucarnes', b['name']), _comb('mansart', b['name'])) for b in MX['bats']) + '</table>')
a16m = ('<style>.amx{display:grid;grid-template-columns:1fr 128mm;gap:7mm;align-items:start}.amx .cmp{font-size:8.6pt;width:100%}.amx .cmp td,.amx .cmp th{padding:.8mm 1.4mm;line-height:1.22;vertical-align:top}'
  '.amx tr.hl td{background:#fbf3df}.amx h3{margin:2mm 0 1.5mm}.amx p,.amx li{font-size:9pt;line-height:1.3}.amx .coupe svg{width:100%;height:auto;border:1px solid #ddd}.amx .warn{font-size:9pt}.amx .mx2{margin-top:2mm}</style>'
  '<div class="amx"><div><div class="coupe">' + inline(os.path.join(OUT, 'coupes_max.svg')) + '</div>'
  '<p class=note>Coupes types de B1 à l’échelle. Gabarit Ub1 : 9 m à l’égout, 12 m au faîtage ; plancher des combles à %s m (3 × %s m), mur de surcroît de %s m. '
  'Côté accès, le toit s’arrête au nu du mur (décision du 04/11) : la coursive des combles reste à l’air libre et chaque logement a sa lucarne-porte. En jaune, la surface à plus de 1,80 m (SHAB) entre les lucarnes ; hachuré, la surface gagnée sous les lucarnes.</p>'
  % (f2(MX['bats'][0]['z0']), f2(MX['bats'][0]['hEtage']), f2(MX['E'] - MX['bats'][0]['z0'])) + tab_bat +
  '<p class=note>Le rez, l’implantation, les places et les R+1 / R+2 sont ceux du scénario idéal (A.5 à A.14). B3 reçoit un R+2 recopié sur son R+1, puis les combles. Les combles reprennent la trame du niveau courant ; chaque logement prend le type SIDR dont la cible est atteinte à 3 m² près (surface du niveau courant × part de la profondeur à plus de 1,80 m). '
  'Sans lucarne, un toit à deux pans ne laisse que %d %% de la profondeur à plus de 1,80 m (%d logements, dont %d T1).</p>@@VIG@@</div>'
  % (round(100 * _fl('deux-pans')['fr']), _P['n'], _P['T'].get('T1', 0)) +
  '')
_vig = (  '<h3>Points de vigilance propres au scénario max</h3><ul>'
  '<li><b>Lucarnes</b> : le PLU (Ub 2.1.1) ne définit ni l’égout ni les lucarnes. Des lucarnes ponctuelles (au plus la moitié de la façade) laissent l’égout au bas du pan ; une lucarne filante peut être lue comme une façade (égout à environ %s m, hors gabarit). Le niveau des combles peut aussi être lu comme un R+3 au regard de la limite communale de R+2, que le scénario max écarte par définition.</li>'
  '<li><b>Mesure de la hauteur</b> : depuis le point le plus bas du terrain naturel d’emprise (Ub 2.1.1), ou du plancher bas en zone d’aléa inondation. Sur une pente de %s %%, le bas de B1 (%s m de long) peut être 0,5 à 0,9 m sous le sol fini : le gabarit est à recaler bâtiment par bâtiment.</li>'
  '<li><b>Mansart</b> : brisis à %d° jusqu’à %s m ; un brisis aussi raide peut être lu comme un mur, avec l’égout en haut du brisis.</li>'
  '<li><b>Stationnement</b> : %d à %d places manquent au regard du programme SIDR (%d au regard du PLU seul) ; le déficit est chiffré sans être résolu (décision du 04/11).</li>'
  '<li><b>Varangue</b> : aucune sous les combles, alors que la règle du 30/10 en demande une à chaque niveau.</li>'
  '<li><b>Coût</b> : ascenseurs, escaliers encloisonnés et lucarnes ; coursive des combles non couverte.</li></ul>'
  % (f1(_fl('lucarnes')['z_luc']), f1(TP['slope']), f1(lens['B1']), _fl('mansart')['par']['brisis'], f2(_fl('mansart')['par']['cote_brisis']),
     _L['deficit'], _M['deficit'], max(0, _req_plu(_L['n']) - NPL)))

a16m = a16m.replace('@@VIG@@', _vig) + '<div><h3>Le scénario max face au scénario développé</h3>' + tab_max + '<div class="warn" style="margin-top:2.5mm"><b>Estimation, pas un projet dessiné</b> : le moteur de plans ne pose pas encore les combles. Les surfaces viennent d’un calcul de gabarit sur la géométrie réelle des bâtiments ; ni les plans des combles, ni les escaliers encloisonnés, ni les ascenseurs ne sont dessinés.</div>' + '</div></div>'
P.append(page('A.16', 'Scénario max — R+2 + combles (estimé)', a16m))

# ── A.17 points restants, décisions, hypothèses, limites ──
ouverts = []
if ECARTS: ouverts.append('<li><b>Écarts réglementaires</b> : ' + '; '.join(ECARTS) + '.</li>')
ouverts += ['<li><b>Hauteur</b> : égout à @@he@@ m et haut du monopente à @@h1@@ m (B1, mesurés sur le GLB) pour 9 m à l' + chr(39) + 'égout et 12 m au faîtage : respectés ; règle de mesure à confirmer sur le PLU.</li>',
  '<li><b>Isolement du parking</b> : défaut de la règle moteur (actif ou non), résistance au feu des parois, porte du sas (étiquette « PF ½ h » à aligner), place PMR contre le mur du sas.</li>',
  '<li><b>Zone B2</b> : cote de référence du PPRN non disponible ; règle de clôture du PLU Ub1 et transparence hydraulique à lire.</li>',
  '<li><b>Courrier SIDR sur l' + chr(39) + 'accessibilité</b> : à rédiger (0 logement accessible sans escalier ; @@pp@@ logement(s) de plain-pied au rez) ; rien n' + chr(39) + 'est envoyé.</li>',
  '<li><b>Devis 26-07</b> non confirmé accepté.</li>',
  '<li><b>Scénario max</b> : lucarnes non définies au PLU (ponctuelles, au plus la moitié de la façade) ; hauteur mesurée depuis le point le plus bas du terrain naturel d' + chr(39) + 'emprise (Ub 2.1.1) à vérifier par bâtiment ; déficit de places ; plans des combles non dessinés (A.16).</li>']
a16 = fill('<div class="a13"><div class="a13a"><h3>Points restants à valider</h3><ol>@@ouv@@</ol>'
  '<h3>Décisions du 31/10 (Mathias)</h3><ul><li><b>Distance B1–B2</b> : écarter les bâtiments pour tenir les 12 m (art. 2.1.4) : <b>@@d12@@ m</b> dans le projet.</li><li><b>Façade de B1</b> : au plus 40 m (art. 2.2.1) : <b>@@l1@@ m</b> (B2 @@l2@@ m, B3 @@l3@@ m).</li>'
  '<li><b>Mur plein de moellons</b> sur le chemin : validé (vigilance règle de clôture et transparence hydraulique conservée).</li><li><b>Toit de B3</b> : monopente en une bande, retenu.</li><li><b>Accessibilité</b> : écrire à la SIDR que 0 logement est accessible sans escalier (sans envoi).</li>'
  '<li><b>Impasse, LLI / PLS, voirie</b> : impasses et girations, statut LLI / PLS par logement et valeurs « à valider » de la voirie acceptés tels quels.</li></ul>'
  '<h3>Journal des décisions (28/10 – 04/11)</h3><ul><li>28/10 : zone B2 confirmée ; base V47R remixée au mix SIDR ; déficit de places « pas grave » (résolu depuis : @@npl@@ places pour @@need@@).</li>'
  '<li>29/10 : ascenseur supprimé à R+2 ; bâtiments autonomes ; allées piétonnes légères ; 0 logement accessible accepté.</li>'
  '<li>30/10 : un seul style ; avancées de cages conservées ; mur de moellons et portails ; plantation en limite ; garde-corps à montants verticaux ; monopente ; plans d' + chr(39) + 'appartement les plus avancés ; excédent de places utilisé pour ajouter des logements ; sas seul à l' + chr(39) + 'arrière ; escalier partagé abandonné ; 2 T1 acceptés.</li>'
  '<li>31/10 : le sas ne s' + chr(39) + 'ouvre jamais contre une place ; l' + chr(39) + 'isolement du parking devient une règle du moteur.</li>'
  '<li>04/11 : scénario max = R+2 + combles en niveau en plus, B3 monté, deux pans + lucarnes (toit arrêté au mur côté accès, coursive à l' + chr(39) + 'air libre, lucarnes-portes) comparé au mansart ; déficit de places chiffré seulement.</li></ul></div>'
  '<div class="a13b"><h3>Hypothèses retenues</h3><ul><li>Zone PPRN B2 confirmée ; R1 : voirie et accès seulement ; cote de référence et sous-sol : voir A.2.</li><li>Rez à ±0,00 sur le terrain naturel (pente de @@pente@@ %) : pas de rampe ; hauteur libre sous dalle non vérifiée.</li>'
  '<li>Places 2,30 × 5,00 m, allée 5,00 m ; PMR 5 % ; sas de 6 m² ; murs d' + chr(39) + 'isolement de 0,20 m.</li><li>Surfaces de plancher estimées à ±10 % ; hauteurs mesurées sur la maquette 3D (GLB).</li></ul>'
  '<h3>Restes à faire</h3><ul><li>Poche de B3 rapprochée de la rue, non agrandie ; poteaux de la rangée de la cour à recaler sur la structure ; gaines techniques non placées ; rangée côté B2 abandonnée (pas de place sur la ligne verte) ; voie de cour supprimée ; girations (voie S : virage à contrôler) et impasse extérieure de la poche de B3 à contrôler ; escalier partagé abandonné (passerelle retirée).</li></ul>'
  '<h3>Limites et incertitudes</h3><ul><li><b>Alertes du moteur de plans</b> (cellules concernées) : @@alt@@. Les alertes d' + chr(39) + 'écart de SHAB comparent aux cibles par défaut du moteur, sans objet ici : les écarts réels aux cibles SIDR sont en A.12.</li>'
  '<li><b>Perspectives IA</b> : non contractuelles, trahisons de géométrie signalées en A.11.</li><li>Les verdicts de la carte de chaleur des accès de l' + chr(39) + 'éditeur ne sont pas fiables ici (« ACCES_LOGEMENTS ») : les mesures sont celles du script de plan.</li>'
  '<li>Coupes et élévations extraites de la maquette 3D au droit d' + chr(39) + 'un logement : ouvertures non remplies.</li>'
  '<li>Estimation générique TERLAB du lot (99 logements en multi-blocs avec parking en sous-sol) : <b>non retenue</b>, le sous-sol étant interdit.</li><li>Non traités : plan de réseaux, eaux pluviales, diagnostic des arbres, acoustique du chemin, ensoleillement chiffré, plan de bornage.</li></ul>'
  '<h3>Données manquantes</h3><ul><li>Relevé du géomètre ; cote de référence du PPRN B2 ; plan de bornage et surface exacte ; photographies du site ; texte exact des articles 2.1.4 et 2.2.1, de la règle de hauteur et de la clôture ; règle d' + chr(39) + 'accessibilité retenue.</li></ul></div></div>',
  ouv=fill(''.join(ouverts), he=f1(hE['B1']), h1=f1(hF['B1']), pp=plain_pied), d12=f1(d12), l1=f1(lens['B1']), l2=f1(lens['B2']), l3=f1(lens['B3']), pente=f1(TP['slope']), alt=alt, npl=NPL, need=need)
P.append(page('A.17', 'Points restants, décisions, hypothèses, limites et données manquantes', a16))

CSS = open(os.path.join(HERE, 'css_gc.css'), encoding='utf-8').read() + '''
.a9n{display:grid;grid-template-columns:1fr 1fr;gap:6mm;align-items:start}.a9n .fig{margin-bottom:3mm;height:auto}.a9n .fig .cap{position:static;background:none;font-size:7.8pt}.a9n svg{width:100%;height:auto}
.cmp th{text-align:left}.a9nl svg{height:72mm;width:100%}.a9nl .fig{margin-bottom:2mm}
.types4poc img{display:block;margin:0 auto;max-height:238mm;max-width:100%;width:auto;border:none}
.typesfull{text-align:center}.typesfull img{height:262mm;width:auto;max-width:100%}
.iag{display:grid;grid-template-columns:1fr 1fr 1fr;grid-template-rows:1fr 1fr;gap:4mm;height:225mm}.iag figure{display:flex;flex-direction:column;overflow:hidden}.iag .vimg{flex:1;overflow:hidden;border:1px solid #ddd}.iag img{width:100%;height:100%;object-fit:cover;border:none}.iag figcaption{font-size:8.2pt;line-height:1.25}
.a14{display:grid;grid-template-columns:205mm 1fr;gap:8mm;align-items:start}.a14i img{width:100%;height:auto;max-height:250mm;object-fit:contain;border:1px solid #ddd}.a14t p{font-size:9.2pt;line-height:1.3}.a14t .cmp{font-size:8.4pt;margin-bottom:2mm}.a14t h3{margin-top:2mm}
.a15{display:grid;grid-template-columns:1fr 150mm;gap:8mm;align-items:start}.a15 p{font-size:9.8pt}.a15b img{width:100%;border:1px solid #ddd}.a15b figure{margin-bottom:5mm}.a15 .warn{margin-bottom:2mm;font-size:9.8pt}
.cover .hero{inset:0 150mm 0 0}
.plut{font-size:9pt}.plut th{font-size:9pt;padding:1.2mm 1.6mm}.plut td{padding:.9mm 1.6mm;line-height:1.22}.plut td.nt{font-size:8pt}.chk{font-size:8pt}.a4w .warn{font-size:9.5pt}
'''
html = '<!doctype html><html lang=fr><head><meta charset=utf-8><title>Étude de capacité Opération Grand Canal AX 255 + 256 — version @@V@@</title><style>%s</style></head><body>%s</body></html>' % (CSS.replace('%', '%'), ''.join(P))
html = html.replace('@@V@@', VER.lstrip('v'))
hp = os.path.join(OUT, 'rapport-%s.html' % VER); open(hp, 'w', encoding='utf-8').write(html)
pdf = os.path.join(ETU, 'report', 'rapport-grandcanal-%s.pdf' % VER)
subprocess.run(['node', os.path.join(HERE, 'shot.cjs'), hp, pdf], check=True, timeout=280)
open(os.path.join(ETU, 'report', 'rapport-%s.html' % VER), 'w', encoding='utf-8').write(html.replace('assets/', '%s/assets/' % VER))   # copie : les images sont dans report/v3/assets (chemins relatifs : ouvrir report/v3/rapport-v3.html)
print('pages', len(P), '| PDF', pdf, os.path.getsize(pdf))
