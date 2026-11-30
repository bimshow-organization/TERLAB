# Rapport Grand Canal AX 255 + 256 (SIDR) — VERSION 3 (31/10/2026) : projet rdc7 (24 logements) habillé « style unique monopente ».
# Une commande : python -I -X utf8 src/build_report_gc_v3.py   → report/v3/rapport-v3.html (+ copie report/rapport-v3.html) puis report/rapport-grandcanal-v3.pdf
# Tout est relu de la planche C:/GITHUB/code-runner/docs/bve-pro/planches/grandcanal-v47r-rapport3 (projet p_grandcanalv47rap), des mesures grandcanal-v47r-rdc7/mesures-RDC2.json,
# du projet et de la règle saint-andre-ub1-sidr.json ; ce qui est estimé est marqué « estimé », ce qui manque est dit. Gabarit de texte : remplacement @@CLÉ@@ (jamais de % sur du HTML).
import os, sys, json, re, shutil, subprocess, datetime, math
HERE = os.path.dirname(os.path.abspath(__file__)); ETU = os.path.dirname(HERE)
CR = 'C:/GITHUB/code-runner'
PL3 = CR + '/docs/bve-pro/planches/grandcanal-v47r-rapport3'
OUT3 = os.path.join(ETU, 'report', 'v3'); os.makedirs(OUT3, exist_ok=True)
os.environ['GC_PLANCHE'] = PL3; os.environ['GC_OUT'] = OUT3
sys.path.insert(0, HERE)
import gc_data as D
import plan_couleur_ind1 as PC, plans_gc as PG, ppr_ind1 as PPR, topo_overlay_ind1 as TOPO, sections_gc as SEC
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union

OUT = D.OUT; PL = D.PL
RDC7 = CR + '/docs/bve-pro/planches/grandcanal-v47r-rdc7'
REGLES = CR + '/data/collectif/regles/saint-andre-ub1-sidr.json'
PROJET = CR + '/data/projets/p_grandcanalv47rap.json'
R, Q, V, F, T, LG = D.R, D.Q, D.V, D.F, D.T, D.LG
sep, f1, f2 = D.sep, D.f1, D.f2
AS = os.path.join(OUT, 'assets'); os.makedirs(os.path.join(AS, 'pieces'), exist_ok=True); os.makedirs(os.path.join(AS, 'img'), exist_ok=True)
TODAY = datetime.date.today(); DATE = TODAY.strftime('%d/%m/%Y')
MOIS = ['JANVIER', 'FÉVRIER', 'MARS', 'AVRIL', 'MAI', 'JUIN', 'JUILLET', 'AOÛT', 'SEPTEMBRE', 'OCTOBRE', 'NOVEMBRE', 'DÉCEMBRE'][TODAY.month - 1]
IND = 'indice 0 · version 3 — document de travail interne · non transmis à la SIDR'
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
for f in ['situation-commune.jpg', 'situation-quartier.jpg']: cp(os.path.join(PL, 'situation', f), os.path.join(AS, 'img', f))
for v in ['rue-portails', 'rue-b3', 'aerienne', 'cour']: cp(os.path.join(PL, 'pers', 'base-%s.png' % v), os.path.join(AS, 'img', 'base-%s.png' % v))
IA = {}
for v in ['rue-portails', 'rue-b3', 'aerienne']:
    for k in (1, 2):
        s = os.path.join(PL, 'pers', '%s-nano-%d.png' % (v, k))
        if os.path.exists(s): cp(s, os.path.join(AS, 'img', '%s-nano-%d.png' % (v, k))); IA[(v, k)] = True
cp(os.path.join(RDC7, 'RDC2-plan-niveau0-niveau0.png'), os.path.join(AS, 'img', 'rdc7-niveau0.png'))
for f in ('sas-b1.png', 'sas-b2.png'): cp(os.path.join(RDC7, f), os.path.join(AS, 'img', f))
for f in ('types-a11.png', 'planche-logements-types-A3.png'): cp(os.path.join(ETU, 'report', 'assets-types-v3', f), os.path.join(AS, 'img', f))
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
M = json.load(open(RDC7 + '/mesures-RDC2.json', encoding='utf-8'))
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
hero = 'assets/img/rue-portails-nano-2.png' if ('rue-portails', 2) in IA else 'assets/img/09-best-ensemble.png'
cover = fill('<section class="page cover"><div class="hero" style="background-image:url(@@h@@)"></div><div class="herocap">Perspective d\'ambiance générée par IA à partir de la maquette 3D, non contractuelle</div>'
  '<div class="ct"><div class="moalg">SIDR</div><div class="k">Étude de capacité · faisabilité</div><h1>Opération Grand Canal<br><span>Saint-André · AX 255 + AX 256</span></h1><div class="ind">@@ind@@<br>@@mois@@ @@an@@</div>'
  '<dl><dt>Adresse</dt><dd>chemin Grand Canal, Saint-André (974 09)</dd><dt>Cadastre</dt><dd>AX 255 et AX 256 — @@lot@@ m² (surface lue dans le projet, issue du cadastre ; à recaler sur le plan de bornage)</dd>'
  '<dt>Programme</dt><dd>@@N@@ logements collectifs LLI / PLS (60 / 40) · T1 @@t1@@ · T2 @@t2@@ · T3 @@t3@@ · T4 @@t4@@ · R+2 · @@npl@@ places sur @@need@@ requises</dd>'
  '<dt>Zone PLU</dt><dd><b>Ub1</b> (PLU approuvé le 02/07/2025)</dd><dt>PPRN</dt><dd>zone <b>B2</b> (confirmée) · zone rouge R1 le long du chemin et en travers du sud</dd><dt>Dossier</dt><dd>MGA-26-xx (numéro à attribuer)</dd></dl></div>'
  '<div class="mga big"><span>Mathias Giraud Architecture</span><b>mgA.</b></div></section>', h=hero, ind=IND, mois=MOIS, an=TODAY.year, lot=sep(lot), N=N, t1=nT['T1'], t2=nT['T2'], t3=nT['T3'], t4=nT['T4'], npl=NPL, need=need)
P.append(cover)

# ── A.1 ──
kv = fill('<table class=kv><tr><td>Parcelles</td><td>AX 255 + AX 256</td></tr><tr><td>Surface du lot (projet)</td><td>@@lot@@ m²</td></tr><tr><td>Enveloppe constructible (reculs 3 m, hors R1)</td><td>@@env@@ m² (@@pe@@ % du lot)</td></tr>'
  '<tr><td>Logements</td><td>@@N@@ (T1 @@t1@@ · T2 @@t2@@ · T3 @@t3@@ · T4 @@t4@@)</td></tr><tr><td>Surface habitable (SHAB)</td><td>@@shab@@ m²</td></tr><tr><td>Surface de plancher (pré-dimensionnement, estimée)</td><td>@@sdp@@ m²</td></tr>'
  '<tr><td>Emprise bâtie (RDC des trois corps)</td><td>@@emp@@ m² (@@pemp@@ % du lot)</td></tr><tr><td>Densité</td><td>@@dens@@ logements / ha</td></tr>'
  '<tr><td>Hauteur</td><td>R+2 (B1, B2), R+1 (B3) · monopente · haut de toiture à @@h1@@ m (B1)</td></tr><tr><td>Stationnement</td><td>@@npl@@ posées pour @@need@@ requises (SIDR)</td></tr><tr><td>Arbres</td><td>@@fel@@ abattus · @@pla@@ à planter</td></tr></table>',
  lot=sep(lot), env=sep(env), pe=round(100 * env / lot), N=N, t1=nT['T1'], t2=nT['T2'], t3=nT['T3'], t4=nT['T4'], shab=sep(shab), sdp=sep(sdp), emp=sep(empr), pemp=f1(100 * empr / lot), dens=f1(N / (lot / 10000)), h1=f2(hF['B1']), npl=NPL, need=need, fel=felled, pla=planted)
a1 = fill('<div class="a1"><div class="a1L"><div class="a1imgs">@@i1@@@@i2@@</div><h3>Contexte et demande</h3>'
  '<p>La SIDR demande une étude de capacité sur les parcelles <b>AX 255 et AX 256</b>, chemin Grand Canal à Saint-André : combien de logements collectifs peut-on loger, avec quel stationnement et quels accès, en zone <b>Ub1</b> du PLU et zone <b>B2</b> du PPRN. '
  'La demande (R. Rouanet, 20/10/2026) vise <b>60 % LLI et 40 % PLS</b>, une mixité cible de <b>5 % de T1, 40 % de T2, 40 % de T3 et 15 % de T4</b> (surfaces de 35, 54, 68 et 81 m²), des T4 en villas, et <b>deux places par logement dès le T3</b> (une pour les T1 et T2).</p>'
  '<p>Document de travail interne (indice 0, version 3) : le devis 26-07 n\'est pas confirmé accepté et <b>rien n\'est envoyé à la SIDR</b>.</p>'
  '<h3>Décisions de l\'architecte (20 – 31/10)</h3><ul><li><b>Hauteur</b> : R+3 impossible ; maximum R+2 (PLU Ub1 : 9 m à l\'égout, 12 m au faîtage).</li>'
  '<li><b>PPRN</b> : zone B2 confirmée ; R1 inconstructible, voirie et accès admis, aucun stationnement collectif en R1.</li>'
  '<li><b>Base</b> : variante houseg V47R remixée au programme SIDR, puis plan de rez-de-chaussée « rdc7 » : trois bâtiments autonomes, un seul style (murs blancs, tôle grise, monopente, brise-soleil et ajouré), une varangue à chaque niveau, avancées de cages conservées, garde-corps à montants verticaux, mur de moellons et portails sur le chemin.</li>'
  '<li><b>Programme</b> : l\'excédent de places a servi à ajouter des logements ; 2 T1 (8 %) acceptés ; 0 logement accessible sans escalier accepté (point de vigilance, A.15).</li></ul></div>'
  '<div class="a1R"><h3>Chiffres clés du scénario retenu</h3>@@kv@@@@brief@@'
  '<div class="warn" style="margin-top:3mm"><b>Ce que ce document n\'est pas</b> : ni un dossier de permis de construire, ni une vérification réglementaire complète. Les règles non lues sont signalées « à valider » ; les valeurs estimées sont marquées « estimé » ; aucune donnée n\'a été inventée. Les données manquantes sont listées en A.16.</div>'
  '<h3>Sources</h3><p class=note>Cadastre et BD TOPO IGN (via le projet BVE), RGE ALTI 1 m et LiDAR HD IGN, orthophoto IGN Géoplateforme (2026), PPRN Saint-André BRGM (avril 2026, PEIGEO, 1/5000), PLU de Saint-André approuvé le 02/07/2025 (règle lue le 20/10/2026), projet BVE <i>p_grandcanalv47rap</i> (copie habillée de <i>p_grandcanalv47rdc7</i>) et mesures <i>mesures-RDC2.json</i> du 31/10/2026.</p></div></div>',
  i1=fig('assets/img/situation-commune.jpg', 'Situation dans la commune de Saint-André', 'sq'), i2=fig('assets/img/situation-quartier.jpg', 'Situation dans le quartier (orthophoto IGN)', 'sq'), kv=kv,
  brief=fill('<div class="brief"><div class="card"><b class=t>Capacité</b>@@N@@ logements (@@d@@ / ha), SHAB @@s@@ m² ; mixité @@a@@/@@b@@/@@c@@/@@e@@ (T1 à T4) pour 5/40/40/15 %.</div>'
    '<div class="card"><b class=t>Stationnement et accès</b>@@npl@@ places posées pour @@need@@ requises, déficit 0 ; trois portails, un par bâtiment.</div>'
    '<div class="card"><b class=t>Écarts et vigilances</b>Cour B1–B2 de @@d12@@ m pour 12 m (art. 2.1.4) ; façade de B1 : @@l1@@ m pour 40 m ; 0 logement accessible sans escalier ; mur plein sur rue (PPRN).</div></div>',
    N=N, d=f1(N / (lot / 10000)), s=sep(shab), a=nT['T1'], b=nT['T2'], c=nT['T3'], e=nT['T4'], npl=NPL, need=need, d12=f1(d12), l1=f1(lens['B1'])))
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
  plr('Distance entre bâtiments', '≥ %s m entre logements collectifs d\'une même propriété (art. 2.1.4)' % f1(plu['distEntreBatiments']), 'B1–B2 : <b>%s m</b> · B2–B3 : %s m · B1–B3 : %s m' % (f1(d12), f1(d23), f1(d13)), 'ko' if min(d12, d23, d13) < plu['distEntreBatiments'] else 'ok', 'non conforme : cour B1–B2 de %s m au lieu de 12 m ; à traiter ou à justifier' % f1(d12)),
  plr('Longueur de façade', '≤ %s m (art. 2.2.1)' % f1(plu['facadeMax']), 'B1 : <b>%s m</b> · B2 : %s m · B3 : %s m' % (f1(lens['B1']), f1(lens['B2']), f1(lens['B3'])), 'chk' if fac_ko else 'ok', 'B1 dépasse de %s m (B2 et B3 respectent) ; la règle vise-t-elle les façades continues ? à valider' % f1(lens['B1'] - plu['facadeMax'])),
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
  + fill('<p class=note style="margin-top:3mm">Règle lue dans <i>data/collectif/regles/saint-andre-ub1-sidr.json</i> (PLU de Saint-André approuvé le 02/07/2025, articles Ub 2.1.1 à 2.3.3 ; PPRN BRGM avril 2026). Les statuts « à confirmer » ne sont pas levés par ce rapport. Une règle d\'architecture non listée n\'est pas inventée : elle figure en A.16 comme « à valider ».</p>'
         '<div class="a4w"><div class="warn"><b>Écarts à trancher</b> : (1) <b>cour B1–B2 de @@d12@@ m</b> au lieu de 12 m (art. 2.1.4, non conforme) ; (2) <b>façade de B1 de @@l1@@ m</b> pour 40 m ; (3) hauteur mesurée sur la maquette : à confirmer.</div>'
         '<div class="warn"><b>Vigilances</b> : 0 logement accessible sans escalier ; mur plein sur rue en zone inondable ; sas et parois d\'isolement du parking à faire valider.</div></div></div>', d12=f1(d12), l1=f1(lens['B1'])))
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
  '<p>Au rez de B1 et B2 : stationnement sur poteaux, sas de 6 m² au pied de l\'escalier arrière, plus de hall arrière. Les alertes du moteur de plans sont en A.16.</p></div></div>',
  c=cell('dessin-v1-BtB1-plan-RDC', 'B1 — rez : stationnement sous la lame, escalier avant, sas et escalier arrière.') + cell('dessin-v1-BtB1-plan-R1', 'B1 — étage courant (R+1 et R+2) : %d logements par niveau (%s).' % (nlog('R+1', 'B1'), '3 T2, 1 T1, 2 T3')) +
    cell('dessin-v1-BtB2-plan-R1', 'B2 — étage courant : %d logements par niveau (2 T3, 2 T4).' % nlog('R+1', 'B2')) + cell('dessin-v1-BtB3-plan-RDC', 'B3 — rez : hall et T2 (inversés le 30/10).', 100) + cell('dessin-v1-BtB3-plan-R1', 'B3 — R+1 : %d logements (T2, T2, T3).' % nlog('R+1', 'B3'), 100))))

# ── A.9 coupes et façades ──
def sx(src, cap, h): return '<figure class="pl"><img src="assets/pieces/%s.svg" style="height:%dmm"><figcaption>%s</figcaption></figure>' % (src, h, cap)
P.append(page('A.9', 'Coupes et façades', fill('<div class="a9"><div class="a9a">@@a@@</div><div class="a9b"><div class="fig sx1">@@e1@@<div class="cap">Élévation sur les faces longues (regard au cap @@c1@@°, perpendiculaire aux corps), tirée du GLB détaillé de la maquette dans son contexte (terrain RGE ALTI + LiDAR, voisins BD TOPO, arbres). Cotes en m NGR ; « faîtage » = haut du monopente.</div></div>'
  '<div class="fig sx1">@@e2@@<div class="cap">Élévation depuis le chemin Grand Canal, regard le long des corps (cap @@c2@@°) : pignons de B1, B2 et B3.</div></div></div></div>',
  a=sx('dessin-v1-BtB1-coupe', 'Coupe transversale de B1 : rez ouvert, deux étages de logements, toit dessiné à deux pans par le moteur : voir la note ci-dessous (haut du monopente mesuré sur le GLB : %s m NGR).' % f2(glbTop['Bât. B1']), 64) + sx('dessin-v1-BtB1-coupe-long', 'Coupe longitudinale de B1 (toit à deux pans : dessin du moteur, le projet est en monopente).', 50) + sx('dessin-v1-BtB1-facade-0', 'Façade de B1 (dessin du moteur, toit à deux pans ; le projet est en monopente).', 48) + sx('dessin-v1-BtB3-coupe', 'Coupe transversale de B3 (R+1).', 46),
  e1=inline(os.path.join(OUT, 'facade_long.svg')), e2=inline(os.path.join(OUT, 'facade_rue.svg')), c1='%.0f' % EL['brg_long'], c2='%.0f' % EL['brg_rue'])))

# ── A.10 vues 3D ──
P.append(page('A.10', 'Vues de la maquette 3D', '<div class="vues"><div class="persp"><figure class="big"><div class="vimg"><img src="assets/img/base-aerienne.png"></div><figcaption>Vue de base aérienne de la maquette détaillée (trois quarts depuis le sud-est).</figcaption></figure>'
  '<figure><div class="vimg"><img src="assets/img/base-rue-portails.png"></div><figcaption>Vue de base depuis le chemin : mur de moellons, portails, bâtiments.</figcaption></figure>'
  '<figure><div class="vimg"><img src="assets/img/base-rue-b3.png"></div><figcaption>Vue de base depuis le chemin, côté B3.</figcaption></figure></div>'
  '<p class=note>Vues de l\'éditeur BVE et rendus de la maquette (RGE ALTI, LiDAR HD, BD TOPO, orthophoto IGN, GLB détaillé : murs blancs, toit monopente gris, brise-soleil, mur de moellons). Volumétries indicatives ; ces vues de base guident les perspectives d\'ambiance de la page suivante. '
  'B3 est couvert d\'un seul grand pan de monopente (une bande) : il paraît <b>lourd</b> en vue aérienne ; l\'alternative est de deux pans bas, non produite ici.</p></div>'))

# ── A.11 perspectives IA ──
def ia(v, k, cap): return '<figure><div class="vimg"><img src="assets/img/%s-nano-%d.png"></div><figcaption>%s</figcaption></figure>' % (v, k, cap) if (v, k) in IA else ''
P.append(page('A.11', 'Perspectives d\'ambiance générées par IA — non contractuelles', '<div class="iag">' +
  ia('rue-portails', 1, '<b>Rue, portails et mur — variante 1.</b> Reprend le mur de moellons, les portails à barreaux, le rez ouvert sur poteaux et le monopente gris. Écart : les lames verticales des cages et le brise-soleil sont peu lisibles ; le nombre exact de niveaux est à contrôler sur la maquette.') +
  ia('rue-portails', 2, '<b>Rue, portails et mur — variante 2.</b> La plus fidèle : mur, portails, claustra ajouré des cages, varangues à chaque niveau. Écart : le rez paraît plus haut que sur la maquette et la géométrie des cages est approximative.') +
  ia('rue-b3', 1, '<b>Rue côté B3 — variante 1.</b> <u>Trahison de géométrie</u> : B3 est posé sur pilotis, ouvert au rez, alors que son rez est fermé (hall et T2) ; le pan de monopente est trop haut.') +
  ia('rue-b3', 2, '<b>Rue côté B3 — variante 2.</b> <u>Trahison de géométrie</u> : le rez de B3 est rendu ouvert sur poteaux ; le mur de moellons et le pan gris sont bien repris.') +
  ia('aerienne', 1, '<b>Aérienne — variante 1.</b> <u>Écart de composition</u> : B1 et B2 sont fondus en un seul bloc à deux pans, B3 au premier plan en dents de scie ; le mur et les portails ne se lisent pas ; le nombre de bâtiments paraît réduit.') +
  ia('aerienne', 2, '<b>Aérienne — variante 2.</b> <u>Écart de composition</u> : même défaut ; le quartier de maisons créoles est bien rendu mais l\'opération ne suit pas exactement le plan masse.') +
  '</div><p class=note>Perspectives d\'ambiance générées par IA (Nano Banana via Leonardo) à partir des vues de base de la maquette, non contractuelles. Elles gardent le style (murs blancs, tôle grise, mur de moellons) mais trahissent parfois la géométrie (niveaux, rez de B3, composition aérienne) : seules les deux vues de la rue des portails sont retenues comme représentatives ; les autres sont montrées à titre de contrôle et de signalement.</p>', 'vues'))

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
  '<p>Sur @@N@@ logements, 5/40/40/15 % donnent 1,2 T1, 9,6 T2, 9,6 T3 et 3,6 T4 : la composition obtenue (<b>2 / 9 / 9 / 4</b>) est la plus proche en nombres entiers ; les 2 T1 (8 %) ont été acceptés par l\'architecte le 30/10, l\'écart de proportion maximal est de @@ec@@ points (T1 8 % contre 5 %, T4 17 % contre 15 %). '
  'Les surfaces dépassent la cible de 0 à 3 m² (travées sur trame de 0,30 m, profondeur 11,40 m). <b>Statut LLI / PLS</b> : la répartition 60 / 40 n\'est pas affectée logement par logement (@@N@@ logements : @@lli@@ LLI et @@pls@@ PLS si l\'on arrondit) ; à fixer avec la SIDR.</p></div>'
  '<div class="a11b"><h3>Logements types</h3><div class="types4poc"><img src="assets/img/types-a11.png"></div><p class=note>Plans des logements T1 (extrémité de B1), T2 (courant, B1), T3 (courant, B1) et T4 (courant, B2) du projet, tracés d\'après les exports bimshow-house de BVE.Logements au tracé du POC « création collectif » (mobilier, baies, cotes, chemins d\'air de l\'alizé). '
  'Surfaces à l\'axe, comparées aux <b>cibles SIDR</b> 35, 54, 68 et 81 m². Planche complète à la page suivante.</p></div></div>',
  rows=rows, mx=mx, N=N, ec=f1(max(abs(mixe[k] - 100 * parts[k]) for k in nT)), lli=round(0.6 * N), pls=N - round(0.6 * N))
P.append(page('A.12', 'Programme et typologies', a12))
P.append(page('A.13', 'Logements types — planche complète', '<div class="typesfull"><img src="assets/img/planche-logements-types-A3.png"></div>'))

# ── A.14 stationnement et accès ──
ch = {c['corps']: c['longueur'] for c in M['chemins']}; pomp = {p['corps']: p for p in M['pompiers']}
tbl = lambda rows_: '<table class="cmp">' + ''.join('<tr class="%s"><td>%s</td><td class=n>%s</td></tr>' % rr for rr in rows_) + '</table>'
mesures = tbl([('', 'Portails véhicules (double 3,50 m dans le mur ; voie 5,00 m)', '%d' % n_portails), ('', 'Voies internes (axe)', '%s m (%s m en zone R1, voirie admise)' % (f1(M['voie_m']), f1(M['enR1_m']))), ('', 'Voie hors des limites du lot', '%s m' % f1(M['horsLot_m'])),
  ('', 'Places posées / requises (SIDR)', '%d / %d' % (NPL, need)), ('em', '<b>Déficit</b>', '<b>0</b> (excédent de %d)' % (NPL - need)), ('', 'Places atteintes par une voie', '%d / %d' % (M['placesAtteintes'], NPL)), ('', 'Places PMR (2 requises)', '%d' % pmr_have),
  ('', 'Impasse la plus longue : B1 / B2', '36,4 m / 15,1 m (COMPARATIF rdc7)'), ('', 'Allée libre B1 / B2', '%s m / %s m' % (f2(M['corps']['B1']['allee']['largeurMin']), f2(M['corps']['B2']['allee']['largeurMin']))),
  ('', 'Marche maximale place → sas ou volée : B1 / B2', '%s m / %s m' % (f1(M['corps']['B1']['marcheMaxPlaceSasOuVolee']), f1(M['corps']['B2']['marcheMaxPlaceSasOuVolee']))),
  ('', 'Approche piétonne portillon → porte : B1 / B2 / B3', '%s / %s / %s m' % (f1(ch['B1']), f1(ch['B2']), f1(ch['B3']))), ('', 'Approche pompiers voie → noyau : B1 / B2 / B3', '%s / %s / %s m' % (f1(pomp['B1']['voie']), f1(pomp['B2']['voie']), f1(pomp['B3']['voie']))),
  ('', 'Conflits piétons / véhicules', '%d' % M['conflitsPietonVehicule']), ('', 'Arbres abattus', '%d' % M['arbresAbattus'])])
a14 = fill('<div class="a14"><div class="a14i"><figure><img src="assets/img/rdc7-niveau0.png"><figcaption>Plan du niveau 0 (rez-de-chaussée) du projet : voies grises claires, allées piétonnes fines, places sous B1 et B2, rangée sous jardinière entre les deux, poche extérieure, sas isolés.</figcaption></figure></div>'
  '<div class="a14t"><h3>Stationnement : @@npl@@ places pour @@need@@ requises</h3>@@mes@@'
  '<p><b>Détail</b> : zones de places de @@pr@@ places (sous B1, sous B2, rangée sud sous jardinière R+1 entre les bâtiments) et poche extérieure de @@poche@@ places ; @@pmr@@ places PMR. Chaque rez de B1 et B2 ne tient que 10 places (poteaux, sas, parois d\'isolement, volées et escalier de secours retirent une part du rang théorique). '
  'Le plan regroupe en « P · 20 » les 10 places sous B1 et les 10 de la rangée sous jardinière. L\'excédent de @@ex@@ place est conservé. <b>À recaler</b> : les poteaux de la rangée sud sur la structure ; poche de B3 non agrandie ; la porte du sas ne donne jamais contre une place ; la place PMR est contre le mur est du sas (mur, pas porte : à valider).</p>'
  '<h3>Accès : trois portails</h3><p>Un portail par bâtiment (N pour B1, M pour B2, S pour B3), chacun avec son portillon piéton ; la voie de B1 fait @@l1@@ m, celle de B2 @@l2@@ m, celle de B3 @@l3@@ m. Les entrées de voie sur le chemin passent dans le mur de moellons (portails de 3,50 m). '
  '<b>Impasses</b> : 36,4 m pour B1 (marche arrière en bout d\'allée : à valider), 15,1 m pour B2. <b>Girations</b> : un virage de 46° (rayon d\'axe 3,5 m) sur la voie de B2, longueurs d\'entrée de 8 m (B1) et 12,7 m (B2) : giration des véhicules à contrôler (aucun contrôle de giration n\'est fait par l\'outil).</p>'
  '<p class=note>Historique : trois scénarios d\'accès (un, deux, trois portails) ont été comparés le 28/10 sur la base V47R ; l\'architecte a ensuite retenu trois portails avec bâtiments autonomes (29/10). Ce comparatif est remplacé par ces mesures.</p></div></div>',
  npl=NPL, need=need, mes=mesures, pr=' + '.join(str(x) for x in p_res), poche=p_poche, pmr=pmr_have, ex=NPL - need, l1=f1(sum(math.hypot(voies[0]['pts'][i + 1][0] - voies[0]['pts'][i][0], voies[0]['pts'][i + 1][1] - voies[0]['pts'][i][1]) for i in range(len(voies[0]['pts']) - 1))),
  l2=f1(sum(math.hypot(voies[1]['pts'][i + 1][0] - voies[1]['pts'][i][0], voies[1]['pts'][i + 1][1] - voies[1]['pts'][i][1]) for i in range(len(voies[1]['pts']) - 1))),
  l3=f1(sum(math.hypot(voies[2]['pts'][i + 1][0] - voies[2]['pts'][i][0], voies[2]['pts'][i + 1][1] - voies[2]['pts'][i][1]) for i in range(len(voies[2]['pts']) - 1))))
P.append(page('A.14', 'Stationnement et accès — projet à trois portails', a14))

# ── A.15 circulations, accessibilité, isolement, mur ──
a15 = fill('<div class="a15"><div class="a15a"><h3>Noyaux sans ascenseur et accessibilité</h3><p>Décision du 29/10 : pas d\'ascenseur à R+2 (règle <i>facultatifJusquaNiveau : 2</i>, règle d\'opération : non obligatoire jusqu\'à R+2 inclus). Chaque bâtiment garde son escalier à chaque extrémité (l\'escalier partagé entre B1 et B2 a été abandonné le 30/10 : évacuation).</p>'
  '<div class="warn"><b>Vigilance : 0 logement accessible sans escalier.</b> Aucun logement des niveaux R+1 et R+2 n\'est desservi par un ascenseur ; seul le T2 du rez de B3 est de plain-pied. L\'architecte l\'a accepté (« moins bien »). À écrire à la SIDR et à vérifier sur la règle applicable (accessibilité PMR des logements neufs, quotas de logements accessibles, financement LLI / PLS).</div>'
  '<h3>Circulations</h3><p>Le moteur de circulations conclut « conformes, @@N@@ logements atteints depuis un portillon » ; <b>14 passages de coursive ou de palier sont sous la largeur libre de 1,20 m</b> (1,00 à 1,05 m), alerte conservée (CIRC_OP_LARGEUR). Distance maximale porte–escalier : B1 @@d1@@ m, B2 @@d2@@ m.</p>'
  '<h3>Isolement du parking et sas</h3><p>Règle du moteur (<i>block.isolementParking</i>, 31/10) : des parois pleines de 0,20 m isolent l\'escalier arrière et le sas de 6 m² du parking ; la porte du sas est sur la face sud (côté allée), jamais contre une place, avec un dégagement libre de 1,50 m jusqu\'à l\'allée ; plus de hall à l\'arrière. '
  'Résistance au feu des parois (CF 2 h au moteur) et porte du sas (étiquette « PF ½ h » à aligner) : à valider avec un bureau de contrôle. Défaut de la règle (actif ou non) : à décider.</p>'
  '<h3>Mur de moellons sur le chemin</h3><p>Mur plein de moellons, 1,60 m, @@mur@@ m de long (estimé @@net@@ m hors portails), 3 portails de 3,50 m. La règle de clôture du PLU Ub1 n\'est pas dans <i>saint-andre-ub1-sidr.json</i> (plafond de 2 m sur voie en Ub dans les règles communes). '
  '<b>Vigilance PPRN</b> : un mur plein est opaque aux écoulements ; la parade (bahut et claire-voie, barbacanes) a été écartée le 30/10 ; à valider avec la zone B3/B2 et le règlement.</p></div>'
  '<div class="a15b"><figure><img src="assets/img/sas-b1.png"><figcaption>Sas et escalier arrière de B1 : parois pleines, porte sud, dégagement vers l\'allée.</figcaption></figure><figure><img src="assets/img/sas-b2.png"><figcaption>Sas et escalier arrière de B2.</figcaption></figure></div></div>',
  N=N, d1=f1(M['corps']['B1']['distMaxPorteEscalier']), d2=f1(M['corps']['B2']['distMaxPorteEscalier']), mur=f1(mur_len), net=f1(mur_net))
P.append(page('A.15', 'Accessibilité, circulations, isolement du parking et mur sur rue', a15))

# ── A.16 points à trancher ──
a16 = fill('<div class="a13"><div class="a13a"><h3>Points à faire trancher</h3><ol>'
  '<li><b>Distance entre bâtiments</b> : B1–B2 à @@d12@@ m pour 12 m (art. 2.1.4), non conforme : écarter les corps, s\'appuyer sur une règle de vis-à-vis, ou demander une adaptation ?</li>'
  '<li><b>Façade de B1</b> : @@l1@@ m contre 40 m (art. 2.2.1) ; B2 (@@l2@@ m) et B3 (@@l3@@ m) respectent. La règle vise-t-elle les façades continues ?</li>'
  '<li><b>Hauteur</b> : égout à @@he@@ m et haut du monopente à @@h1@@ m (B1, mesurés sur le GLB) pour 9 m à l\'égout et 12 m au faîtage : respectés ; règle de mesure à confirmer. Les coupes et façades dessinées par le moteur montrent un toit à deux pans (A.9) : seules les élévations du GLB figurent le monopente.</li>'
  '<li><b>Accessibilité</b> : 0 logement accessible sans escalier (accepté 29/10) ; à écrire à la SIDR.</li>'
  '<li><b>Mur plein de moellons</b> sur le chemin (1,60 m) : règle de clôture du PLU, transparence hydraulique du PPRN.</li>'
  '<li><b>B3 en monopente</b> d\'une seule bande : jugé lourd en vue aérienne ; alternative de deux pans bas à décider.</li>'
  '<li><b>Isolement du parking</b> : défaut de la règle moteur, résistance au feu, porte du sas, place PMR contre le mur du sas.</li>'
  '<li><b>Impasse de B1</b> de 36,4 m, girations d\'entrée (46° sur la voie de B2) : à contrôler sur relevé ; largeur du chemin non relevée (5 m au modèle).</li>'
  '<li><b>Mixité</b> 2 / 9 / 9 / 4 (T1 8 %) acceptée ; statut LLI / PLS par logement ; surfaces cibles ; devis 26-07 non confirmé.</li>'
  '<li><b>Valeurs « à valider » du squelette de voirie</b> : marge de voie 1,5 m, approche de 6 m, portillon à 3,5 m d\'un portail, portail double, voie de 5,00 m.</li></ol>'
  '<h3>Décisions de l\'architecte (journal du 28 au 31/10)</h3><ul><li>28/10 : zone B2 confirmée ; base V47R remixée au mix SIDR ; déficit de places « pas grave » (résolu depuis : 38 places pour 37).</li>'
  '<li>29/10 : ascenseur supprimé à R+2 ; bâtiments autonomes (entrée commune abandonnée) ; allées piétonnes légères ; 0 logement accessible accepté.</li>'
  '<li>30/10 : un seul style architectural ; avancées de cages conservées ; mur de moellons et portails ; plantation en limite ; garde-corps à montants verticaux ; variante monopente ; plans d\'appartement les plus avancés ; excédent de places utilisé pour ajouter des logements ; sas seul à l\'arrière (plus de hall) ; escalier partagé abandonné ; 2 T1 acceptés.</li>'
  '<li>31/10 : le sas ne s\'ouvre jamais contre une place ; l\'isolement du parking devient une règle du moteur.</li></ul></div>'
  '<div class="a13b"><h3>Hypothèses retenues</h3><ul><li>Zone PPRN B2 confirmée ; R1 : voirie et accès seulement ; cote de référence et sous-sol : voir A.2.</li><li>Rez à ±0,00 sur le terrain naturel (pente de @@pente@@ %) : pas de rampe ; hauteur libre sous dalle non vérifiée.</li>'
  '<li>Places 2,30 × 5,00 m, allée 5,00 m ; PMR 5 % ; sas de 6 m² ; murs d\'isolement de 0,20 m.</li><li>Surfaces de plancher estimées à ±10 % ; hauteurs mesurées sur la maquette 3D (GLB).</li></ul>'
  '<h3>Restes à faire</h3><ul><li>Poche de B3 non agrandie ; poteaux de la rangée sud à recaler sur la structure ; gaines techniques non placées ; escalier partagé abandonné (passerelle retirée).</li><li>Défauts connus du plan : libellés « Sas » et « PF ½ h » du moteur, plan masse coté dont la légende se chevauche (pièce BVE).</li></ul>'
  '<h3>Limites et incertitudes</h3><ul><li><b>Alertes du moteur de plans</b> (cellules concernées) : @@alt@@. Les alertes d\'écart de SHAB comparent aux cibles par défaut du moteur, sans objet ici : les écarts réels aux cibles SIDR sont en A.12.</li>'
  '<li><b>Perspectives IA</b> : non contractuelles, trahisons de géométrie signalées en A.11.</li><li>Les verdicts de la carte de chaleur des accès de l\'éditeur ne sont pas fiables ici (« ACCES_LOGEMENTS ») : les mesures sont celles du script rdc7.</li>'
  '<li>Estimation générique TERLAB du lot (99 logements en multi-blocs avec parking en sous-sol) : <b>non retenue</b>, le sous-sol étant interdit.</li><li>Non traités : plan de réseaux, eaux pluviales, diagnostic des arbres, acoustique du chemin, ensoleillement chiffré, plan de bornage.</li></ul>'
  '<h3>Données manquantes</h3><ul><li>Relevé du géomètre ; cote de référence du PPRN B2 ; plan de bornage et surface exacte ; photographies du site ; texte exact des articles 2.1.4 et 2.2.1, de la règle de hauteur et de la clôture ; règle d\'accessibilité retenue.</li></ul></div></div>',
  d12=f1(d12), l1=f1(lens['B1']), l2=f1(lens['B2']), l3=f1(lens['B3']), h1=f1(hF['B1']), he=f1(hE['B1']), pente=f1(TP['slope']), alt=alt)
P.append(page('A.16', 'Points à trancher, hypothèses, limites et données manquantes', a16))

CSS = open(os.path.join(HERE, 'css_gc.css'), encoding='utf-8').read() + '''
.types4poc img{display:block;margin:0 auto;max-height:238mm;max-width:100%;width:auto;border:none}
.typesfull{text-align:center}.typesfull img{height:262mm;width:auto;max-width:100%}
.iag{display:grid;grid-template-columns:1fr 1fr 1fr;grid-template-rows:1fr 1fr;gap:4mm;height:225mm}.iag figure{display:flex;flex-direction:column;overflow:hidden}.iag .vimg{flex:1;overflow:hidden;border:1px solid #ddd}.iag img{width:100%;height:100%;object-fit:cover;border:none}.iag figcaption{font-size:8.2pt;line-height:1.25}
.a14{display:grid;grid-template-columns:205mm 1fr;gap:8mm;align-items:start}.a14i img{width:100%;height:auto;max-height:250mm;object-fit:contain;border:1px solid #ddd}.a14t p{font-size:9.2pt;line-height:1.3}.a14t .cmp{font-size:8.4pt;margin-bottom:2mm}.a14t h3{margin-top:2mm}
.a15{display:grid;grid-template-columns:1fr 150mm;gap:8mm;align-items:start}.a15 p{font-size:9.8pt}.a15b img{width:100%;border:1px solid #ddd}.a15b figure{margin-bottom:5mm}.a15 .warn{margin-bottom:2mm;font-size:9.8pt}
.cover .hero{inset:0 150mm 0 0}
.plut{font-size:9pt}.plut th{font-size:9pt;padding:1.2mm 1.6mm}.plut td{padding:.9mm 1.6mm;line-height:1.22}.plut td.nt{font-size:8pt}.chk{font-size:8pt}.a4w .warn{font-size:9.5pt}
'''
html = '<!doctype html><html lang=fr><head><meta charset=utf-8><title>Étude de capacité Opération Grand Canal AX 255 + 256 — version 3</title><style>%s</style></head><body>%s</body></html>' % (CSS.replace('%', '%'), ''.join(P))
hp = os.path.join(OUT, 'rapport-v3.html'); open(hp, 'w', encoding='utf-8').write(html)
pdf = os.path.join(ETU, 'report', 'rapport-grandcanal-v3.pdf')
subprocess.run(['node', os.path.join(HERE, 'shot.cjs'), hp, pdf], check=True, timeout=280)
open(os.path.join(ETU, 'report', 'rapport-v3.html'), 'w', encoding='utf-8').write(html.replace('assets/', 'v3/assets/'))   # copie : les images sont dans report/v3/assets (chemins relatifs : ouvrir report/v3/rapport-v3.html)
print('pages', len(P), '| PDF', pdf, os.path.getsize(pdf))
