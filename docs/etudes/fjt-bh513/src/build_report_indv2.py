# Rapport de faisabilité FJT Mille Roches — INDICE V2 : programme v2 SEMAC du 30/11/2026 (A3 paysage, cartouche mgA / SEMAC)
# GÉNÉRÉ par ind-v2/src/patch_report_v2.py à partir de build_report_ind1.py : ne pas éditer à la main, corriger le patch.
# Une commande : FJT_PLANCHE=<planche v2e> FJT_OUT=<ETU>/report-indv2 python -I -X utf8 src/build_report_indv2.py
# Tout est relu depuis la planche BVE (result.json, pcmi.json, pièces SVG, GLB) : aucun chiffre du projet n'est écrit en dur dans ce script.
import numpy as np, json, os, re, shutil, subprocess, sys, datetime, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ind1_data as D
import plan_couleur_ind1 as PC
import photos_site_ind1 as PH
import sections_ind1 as SC
from shapely.geometry import Polygon, LineString

HERE, OUT, OLD, PL = D.HERE, D.OUT, D.OLD, D.PL
# noms des variantes (rapport diffusé au client) : Variante 1 = scénario retenu, 2 = R+2, 3 = R+2 avec bloc C
VN1 = 'Indice V2 — %d logements R+%d' % (D.T['nLogts'], D.BLOCKS[0]['nlev'] - 1)
R, V, T, F, LG, Q = D.R, D.V, D.T, D.F, D.LG, D.Q
sep, f1, f2 = D.sep, D.f1, D.f2
os.makedirs(os.path.join(OUT, 'pieces'), exist_ok=True)
TODAY = datetime.date.today(); DATE = TODAY.strftime('%d/%m/%Y')
MOIS = ['JANVIER', 'FÉVRIER', 'MARS', 'AVRIL', 'MAI', 'JUIN', 'JUILLET', 'AOÛT', 'SEPTEMBRE', 'OCTOBRE', 'NOVEMBRE', 'DÉCEMBRE'][TODAY.month - 1]
IND = 'indice V2 — programme v2 SEMAC du 30/11/2026 · document de travail'
def _cp(src, dst):
    """Copie tolérante : si la destination est verrouillée (image ouverte dans Photos, OSError 22/13), on garde la copie existante et on le signale."""
    try: shutil.copy(src, dst)
    except OSError as e:
        if os.path.exists(dst): print('  ATTENTION copie impossible (%s), copie existante conservée : %s' % (e.errno, dst))
        else: raise
ETU_V2 = os.path.join(D.ETU, 'ind-v2')
NODE = 'node'; SHOT = os.path.join(HERE, 'shot.cjs')

# ── données dérivées de la planche ──
lot = R['site']['area']; env = Q['env']['envArea']
nT1, nT1b, nT2 = (T['logements'].get(k, 0) for k in ('T1', 'T1bis', 'T2')); N = T['nLogts']
shab, su, sdp, empr = T['shab'], T['suAnnexes'], T['sdp'], T['emprise']
RC = json.load(open(os.path.join(D.ETU, 'ind-v2', 'out', 'recoupement.json'), encoding='utf-8'))
shab_moteur, sdp_ratio = shab, sdp
shab = RC['cellules']['etroite']['dessinee']; sdp = next(x['sdp'] for x in RC['sdp'] if x['id'] == 'nus')
n16, n25, n30 = (sum(n[k] for n in RC['niveaux']) for k in ('T1s', 'T1', 'T1bis'))
# affichage : surfaces du programme MLE quand le SU déclaré à la sonde n'est que la valeur de calage (planche/su-affiche.json = {"nom ou début de nom d'annexe": su}) ; 30/10
_aff_f = os.path.join(os.environ.get('FJT_PLANCHE', 'C:/GITHUB/code-runner/docs/bve-pro/planches/standre-bh513-fjt-final'), 'su-affiche.json')
if os.path.exists(_aff_f):
    _aff = json.load(open(_aff_f, encoding='utf-8'))
    for _b in F['batiments']:
        for _n in _b['niveaux']:
            for _a in _n['annexes']:
                for _k, _v in _aff.items():
                    if _a['name'].startswith(_k) and abs(_a['su'] - _v) > 1e-6:
                        _d = _v - _a['su']; su += _d; _a['su'] = _v; _n['su'] = round(_n['su'] + _d, 2); _b['totaux']['suAnnexes'] = round(_b['totaux']['suAnnexes'] + _d, 2); T['suAnnexes'] = round(T['suAnnexes'] + _d, 2)
cib = LG.get('cibles', {}); c1, c1b, c2 = cib.get('T1s', 20), cib.get('T1bis', 30), cib.get('T2', 46)
sdp_cible = None   # indice V2 : pas de SDP cible au programme v2
hmin, hmax = R['site']['hmin'], R['site']['hmax']; felled, planted = V['felled'], V['planted']
need = R['parkingNeed']; par_use = ', '.join('%s %d' % (u['usage'], u['places']) for u in need['parUsage'])
BA = next(b for b in D.BLOCKS if b['name'] == 'Bât. A'); BB = next(b for b in D.BLOCKS if b['name'] == 'Bât. B')
fa_min = min(b['faitage'] for b in D.BLOCKS); fa_max = max(b['faitage'] for b in D.BLOCKS)
rdc_min = min(b['rdc'] for b in D.BLOCKS); h_tot = max(b['faitage'] - b['rdc'] for b in D.BLOCKS)
sidr_part = next((p for p in R['division']['parts'] if p['id'] != R['site']['id']), None)
sidr_area = sidr_part['area'] if sidr_part else None
def annexe_su(group): return sum(a['su'] for b in F['batiments'] for n in b['niveaux'] for a in n['annexes'] if a['group'] == group)
def annexe_ext(group): return sum((a.get('ext') or 0) for b in F['batiments'] for n in b['niveaux'] for a in n['annexes'] if a['group'] == group)
mle_su, creche_su, creche_ext = annexe_su('Pôle admin MLE'), annexe_su('Micro-crèche'), annexe_ext('Micro-crèche')
salle = next((a['su'] for b in F['batiments'] for n in b['niveaux'] for a in n['annexes'] if a['short'] == 'Salle collective'), None)
PK = D.places_kind; p_haut = PK.get('reserve', 0); p_allee = PK.get('allee', 0); p_poche = PK.get('rue', 0); p_autre = D.places - p_haut - p_allee - p_poche; NPL = D.places
pmr_have, pmr_need = (V.get('pmr') or {}).get('total', 0), (V.get('pmr') or {}).get('besoin', 0)
FEN, FESP, FSRC = D.scenario_fences(); fences = FEN; studio_ecarts = D.studios_status()

# ── copies de ressources ──
for f in ['semac.jpg', 'plu_zonage_bh513.png']: _cp(os.path.join(OLD, f), os.path.join(OUT, f))
for f in ['situation-quartier.jpg', 'situation-commune.jpg', 'situation.jpg']: _cp(os.path.join(PL, 'situation', f), os.path.join(OUT, f))
_cp(os.path.join(PL, 'img', '07-heliodon.png'), os.path.join(OUT, 'heliodon.png'))
import clean_views
# indice V2 : aucune image d'ambiance (règle : pas d'image IA avant validation des vues de base du nouveau projet)
for f in os.listdir(os.path.join(ETU_V2, 'out', 'cellules')):
    if f.endswith('.svg'): _cp(os.path.join(ETU_V2, 'out', 'cellules', f), os.path.join(OUT, 'pieces', f))
for f in ['08-v1-iso', '09-best-ensemble', '10-best-rue']: clean_views.clean(os.path.join(PL, 'img', f + '.png'), os.path.join(OUT, f + '.png'))   # retire les pastilles « arbre abattu » de l'éditeur
for p in ['plan-masse', 'plan-masse-v1', 'appartement-T1s', 'appartement-T2', 'appartement-T1bis']:
    if os.path.exists(os.path.join(D.PIECES, p + '.svg')): _cp(os.path.join(D.PIECES, p + '.svg'), os.path.join(OUT, 'pieces', p + '.svg'))
old = open(os.path.join(OLD, 'rapport.html'), encoding='utf-8').read()
TERR = re.findall(r'<svg.*?</svg>', [s for s in old.split('<section') if 'Coupe paysagère' in s][0], re.S)[0]   # coupe territoriale (repris de la version précédente du rapport)

# ── pièces générées ──
print('plan masse coloré…'); pc_info = PC.build(os.path.join(OUT, 'plan_couleur.svg'))
print('coupes et façades…'); SC.build(OUT)
import profils_lidar_ind1 as PRO, ppr_ind1 as PPR, topo_overlay_ind1 as TOPO
print('profils LiDAR (sol / végétation / bâti)…'); PF = PRO.build(OUT)
print('carte PPRN…'); PP = PPR.build(os.path.join(OUT, 'ppr_map_ind1.svg'))
print('topographie sur orthophoto…'); TP = TOPO.build(os.path.join(OUT, 'topo_overlay_ind1.svg'))
print('plans RDC / R+1 recadrés…')
crop_json = os.path.join(OUT, '_crop.json'); srcs = [os.path.join(D.PIECES, 'dessin-v1-niveau-%s.svg' % n) for n in ('RDC', 'R1')]
subprocess.run([NODE, os.path.join(HERE, 'crop_bbox.cjs'), crop_json] + srcs, check=True, timeout=120)
CR = json.load(open(crop_json))
def cropped(src, name, margin=55):
    c = CR[src]; x0, y0, x1, y1 = c['x0'] - margin, c['y0'] - margin, c['x1'] + margin, c['y1'] + margin; s = open(src, encoding='utf-8').read()
    s = re.sub(r'viewBox="[^"]*" width="[^"]*" height="[^"]*"', 'viewBox="%.1f %.1f %.1f %.1f"' % (x0, y0, x1 - x0, y1 - y0), s, 1)
    open(os.path.join(OUT, 'pieces', name), 'w', encoding='utf-8').write(s); return (x1 - x0) / (y1 - y0)
ar_rdc = cropped(srcs[0], 'plan-RDC.svg', 125); ar_r1 = cropped(srcs[1], 'plan-R1.svg')

# ── HTML ──
def page(num, title, body, cls=''):
    return ('<section class="page %s"><div class="body">%s</div>'
            '<footer><div class="mga"><span>Mathias Giraud Architecture</span><b>mgA.</b></div><img class="sm" src="semac.jpg">'
            '<div class="ef">Étude de faisabilité<br><b>Opération Mille Roches · BH 513 · Saint-André</b></div><div class="pt">%s</div>'
            '<div class="no"><b>%s</b><span>%s</span></div></footer></section>') % (cls, body, title, num, DATE)
def img(p, cap, cls=''): return '<figure class="%s"><img src="%s"><figcaption>%s</figcaption></figure>' % (cls, p, cap)
def inline(path): return open(path, encoding='utf-8').read()

prog_txt = '%d T1 de 16 m², %d T1 de 25 m², %d T1 bis de 30 m²' % (n16, n25, n30)
KV = ('<table class=kv>'
  '<tr><td>Assiette FJT (après division SIDR)</td><td>%s m²</td></tr><tr><td>Enveloppe constructible (reculs 3 / 4 / 4 m, hors B2u)</td><td>%s m²</td></tr>'
  '<tr><td>Logements</td><td>%d (%d T1 16 m² · %d T1 25 m² · %d T1 bis 30 m²)</td></tr><tr><td>Surface habitable nette (cellules dessinées)</td><td>%s m²</td></tr>'
  '<tr><td>Locaux annexes (SU) : communs FJT</td><td>%s m²</td></tr><tr><td>Surface de plancher (au nu intérieur des façades)</td><td>%s m²%s</td></tr>'
  '<tr><td>Emprise bâtie</td><td>%s m² (%d %%)</td></tr><tr><td>Hauteur</td><td>R+%d · faîtage %s à %s m NGR (≈ %s m)</td></tr>'
  '<tr><td>Stationnement</td><td>%d pl. pour %d (%s)</td></tr><tr><td>Arbres</td><td>%d abattus · %d replantés</td></tr></table>') % (
  sep(lot), sep(env), N, n16, n25, n30, sep(shab), sep(su), sep(sdp), (' (cible %s)' % sep(sdp_cible)) if sdp_cible else '', sep(empr), round(100 * empr / lot),
  BA['nlev'] - 1, f2(fa_min), f2(fa_max), f1(h_tot), NPL, need['total'], par_use, felled, planted)

P = []
# ── couverture : emplacement de perspective ; en attendant, meilleure vue 3D de la planche, légendée « vue provisoire »
P.append('''<section class="page cover"><div class="hero" style="background-image:url(09-best-ensemble.png)"></div><div class="herocap">Vue de la maquette 3D BVE — vue provisoire, images d'ambiance après validation des vues de base</div>
<div class="ct"><img src="semac.jpg" class="lg"><div class="k">Étude de faisabilité · capacité</div>
<h1>Opération Mille Roches<br><span>Saint-André · BH 513</span></h1><div class="ind">%s<br>%s %d</div>
<dl><dt>Adresse</dt><dd>573 chemin Mille Roches, 97440 Saint-André</dd><dt>Cadastre</dt><dd>BH 513 pour partie — partie est, ≈ %s m²</dd>
<dt>Programme</dt><dd>FJT %d logements LLTS (programme v2 SEMAC du 30/11/2026) · communs FJT — exploitant MLE</dd>
<dt>Zone PLU</dt><dd><b>Ue</b> — équipements (PLU approuvé le 02/07/2025) · hébergement interdit : évolution du PLU requise</dd><dt>PPRN</dt><dd>B3 inondation · B2u en limite est</dd>
<dt>Dossier</dt><dd>%s</dd></dl></div>
<div class="mga big"><span>Mathias Giraud Architecture</span><b>mgA.</b></div></section>''' % (IND, MOIS, TODAY.year, sep(lot), N, D.PJ['cartouche'].get('dossier', 'MGA-26-04')))

# ── A.1 situation, cadre règlementaire, topographie LiDAR, PPRN ──
# Règles PLU Ue : data/collectif/regles/saint-andre-ue-fjt.json (code-runner) + TERLAB data/plu-rules-saint-andre.json (zone UE et règles communes) ; valeurs du projet : result.json / pcmi.json de la planche.
from shapely.ops import unary_union as _uu
_lot = Polygon(D.LOT); _fe = set(R['site']['frontEdges']); _ring = D.LOT
_front = [LineString([_ring[i], _ring[(i + 1) % len(_ring)]]) for i in range(len(_ring)) if i in _fe]
_side = [LineString([_ring[i], _ring[(i + 1) % len(_ring)]]) for i in range(len(_ring)) if i not in _fe]
_bl = _uu([Polygon(b['fp']) for b in D.BLOCKS])
d_voie = min(_bl.distance(l) for l in _front); d_lim = min(_bl.distance(l) for l in _side); d_AB = Polygon(BA['fp']).distance(Polygon(BB['fp']))
_j = (R.get('jardin') or {}).get('aires') or {}
pt_m2 = (_j.get('pelouse', 0) + _j.get('massif', 0)); pt_pct = 100 * pt_m2 / lot if pt_m2 else None
_ues = json.load(open('C:/GITHUB/TERLAB/data/plu-rules-saint-andre.json', encoding='utf-8'))
_ue = _ues['zones']['UE']; _com = _ues['regles_communes']; _rg = json.load(open('C:/GITHUB/code-runner/data/collectif/regles/saint-andre-ue-fjt.json', encoding='utf-8'))
_plu = _rg['plu']; ces_proj = 100 * empr / lot; h_max_plu = _plu.get('hMax') or _ue['hauteurs']['h_max_m']
n_pl_aeriennes = NPL; arbres_req = -(-n_pl_aeriennes // 4)
_a, _gx, _gz = TOPO.grid(); _ch = [TOPO.sample(_a, _gx, _gz, *l.interpolate(t, normalized=True).coords[0]) for l in _front for t in np.linspace(0, 1, 15)]; ch_min, ch_max = min(_ch), max(_ch)
OK, KO, CHK = '<b class=ok>✓</b>', '<b class=ko>✗</b>', '<b class=chk>à vérifier</b>'
def _tag(st): return {'ok': OK, 'ko': KO, 'chk': CHK}[st]
def _conf(c): return ' <i class=conf>(à confirmer)</i>' if c else ''
ROWS = [
  ('Destination « hébergement »', 'interdite en Ue (art. 1.1)', 'FJT : %d logements LLTS + communs' % N, 'ko', 'Point bloquant : évolution du PLU'),
  ('Hauteur maximale', '%s m' % f1(h_max_plu) + _conf(True), 'R+%d : faîtage − RDC = %s m' % (BA['nlev'] - 1, f1(h_tot)), 'ok' if h_tot <= h_max_plu else 'ko', ''),
  ('Emprise au sol (CES)', '≤ %d %%' % round(100 * _plu['cesMax']) + _conf(True), '%s %% (%s m²)' % (f1(ces_proj), sep(empr)), 'ok' if ces_proj <= 100 * _plu['cesMax'] else 'ko', 'TERLAB : « sans objet » en Ue'),
  ('Pleine terre / espaces libres', '≥ %d %%' % _plu['pleineTerreMinPct'] + _conf(True), ('%s %% plantés (%s m²)' % (f1(pt_pct), sep(pt_m2))) if pt_pct else 'non calculé', ('ok' if pt_pct and pt_pct >= _plu['pleineTerreMinPct'] else 'chk') if pt_pct else 'chk', 'aucun % chiffré en Ue dans TERLAB'),
  ('Recul sur voie', '≥ %s m' % f1(_plu['reculs']['voie']), 'min. %s m' % f1(d_voie), 'ok' if d_voie >= _plu['reculs']['voie'] else 'ko', ''),
  ('Recul sur limites séparatives et de fond', '≥ %s m' % f1(_plu['reculs']['lateral']), 'min. %s m' % f1(d_lim), 'ok' if d_lim >= _plu['reculs']['lateral'] else 'ko', ''),
  ('Distance entre bâtiments collectifs', '≥ %s m (règle commune)' % f1(_com['distance_min_batiments_collectifs_m']) + _conf(True), 'lames A / B : %s m' % f1(d_AB), 'ok' if d_AB >= _com['distance_min_batiments_collectifs_m'] else 'chk', 'règle non retrouvée pour Ue'),
  ('Stationnement', 'pas de ratio en Ue : besoin du programme v2 (1 pl. / 3 logts)', '%d pl. pour %d requises' % (NPL, need['total']), 'ok' if NPL >= need['total'] else 'ko', ('manque %d place(s)' % (need['total'] - NPL)) if NPL < need['total'] else ''),
  ('Places PMR', '5 % des places' + _conf(True), '%d pour %d requises' % (pmr_have, pmr_need), 'ok' if pmr_have >= pmr_need else 'ko', ''),
  ('Arbres de haute tige', '1 pour 4 places aériennes (art. 2.2.4)', '%d replantés (%d requis)' % (planted, arbres_req), 'ok' if planted >= arbres_req else 'ko', ''),
  ('Clôture sur voie', '≤ %s m (règle commune)' % f1(_com['cloture_voie_hauteur_max_m']) + _conf(True), 'hauteur à contrôler', 'chk', 'transparence hydraulique : B3'),
  ('Couleurs, toitures', 'tôle non peinte et blanc interdits en toiture ; couleurs vives et blanc prohibés en façade', 'teintes à fixer au PC', 'chk', 'art. 2.2.3'),
  ('Recul des ravines', '%s m (règle commune)' % f1(_com['ravine_recul_m']) + _conf(True), 'bande B2u laissée libre (+ 1 m)', 'chk', 'distance exacte à la ravine à mesurer'),
  ('PPRN B3', 'plancher au-dessus de la cote de référence, pas de sous-sol', 'RDC calé +0,60 m / TN, pas de sous-sol', 'chk', 'cote de référence à obtenir'),
]
def _row(r): return '<tr><td>%s</td><td>%s</td><td>%s</td><td class=c>%s</td></tr>' % (r[0], r[1], r[2] + ('<br><span class=nt>%s</span>' % r[4] if r[4] else ''), _tag(r[3]))
PLU_TAB = '<table class=plut><tr><th>Règle</th><th>PLU Ue (02/07/2025)</th><th>Projet</th><th></th></tr>%s</table>' % ''.join(_row(r) for r in ROWS)
sB3, sB2u = PP['stats'].get('B3', {}), PP['stats'].get('B2u', {})
pA, pB = PF['A'], PF['B']; pAl, pBl = pA['lot'] or {}, pB['lot'] or {}
svg_in = lambda f: open(os.path.join(OUT, f), encoding='utf-8').read()
P.append(page('A.1', 'Situation et cadre règlementaire', f'''
<div class="a1">
<div class="a1L"><div class="a1imgs">
<div><div class="fig" style="height:96mm"><img class=cover-img src="situation-commune.jpg" style="width:100%;height:100%;object-fit:cover"><div class="cap">Situation — Saint-André, orthophoto IGN · parcelle BH 513 (étoile)</div></div></div>
 <div><div class="fig">{svg_in('ppr_map_ind1.svg')}</div><div class=note style="margin-top:1mm"><b>PPRN Saint-André (BRGM 2026)</b>, calé sur l'assiette de l'ind 1 ({sep(lot)} m²) : <b>B3</b> {sep(sB3.get('assiette', 0))} m² de l'assiette ({round(100 * sB3.get('assiette', 0) / lot)} %) et {sep(sB3.get('parcelle', 0))} m² de la parcelle ; <b>B2u</b> {sep(sB2u.get('assiette', 0))} m² (assiette) en limite est ; pas de R1, R2 ni B2 sur la parcelle.</div></div>
</div>
<div class="txt a1t"><h3>Règles PLU Ue retenues</h3>{PLU_TAB}
 <p class=note>PLU approuvé le 02/07/2025. Sources : jeu de règles saint-andre-ue-fjt (BVE) et règlement écrit 2025 (TERLAB). Valeurs « à confirmer » : à relire sur le texte avant dépôt. Programme v2 SEMAC du 30/11/2026 : {prog_txt}.</p>
 </div>
</div>
<div class="a1R">
 <div class="txt a1t">
 <h3>Le site</h3><p>Friche arborée au cœur du quartier Mille Roches (NPNRU), bordée au sud et à l'est par le chemin Mille Roches, au nord par un tissu de cases et de petits collectifs, à l'ouest par le lot A cédé à la SIDR. D'après le RGE ALTI 1 m, le sol de l'assiette va de <b>{f1(TP['hmin'])} à {f1(TP['hmax'])} m NGR</b> (Δ {f1(TP['dz'])} m, pente moyenne {f1(TP['slope'])} % vers le {TP['dir']}) ; la limite est surplombe une ravine (talus, bande B2u). Alizés d'est, pluviométrie ≈ <b>2 365 mm/an</b>.</p>
 <h3>Risques — PPRN</h3><ul><li><b>B3</b> (inondation, prescriptions) sur {sep(sB3.get('assiette', 0))} m² : planchers calés au-dessus de la cote de référence, <b>pas de sous-sol</b>, clôtures transparentes.</li><li><b>B2u</b> (inondation + mouvement de terrain) sur {sep(sB2u.get('assiette', 0))} m² : couloir de la ravine en limite est, laissé libre de construction (+ 1 m).</li></ul>
 <p class=warn><b>Point bloquant</b> — en Ue, la sous-destination <b>« hébergement » est interdite</b>. Un FJT relève de l'hébergement (« foyers de travailleurs », art. R151-28) : le projet, comme l'opération SIDR voisine, suppose une <b>évolution du PLU</b> (modification ou déclaration de projet, reclassement en Ub) ou une qualification en équipement d'intérêt collectif à faire valider par le service instructeur.</p>
 </div>
<div>
 <div><div class="prof">{svg_in('profil_A.svg')}</div></div>
 <div><div class="prof">{svg_in('profil_B.svg')}</div></div>
</div>
<p class=note style="margin-top:1mm"><b>Profils (terrain naturel avant travaux)</b> : le <b>sol</b> (trait noir) est le RGE ALTI 1 m ; la végétation (classes 3 à 5) vient du nuage de points LiDAR HD IGN (couloir de ± 2,5 m), posée sur ce sol ; le bâti existant est dessiné en gabarits BD TOPO (emprises et hauteurs mesurées) ; le projet n'apparaît qu'en gabarit pointillé (coupe du projet : A.8). Limites : assiette FJT, lot SIDR, parcelles du cadastre. Pentes du sol — A : Δ {f1(pA['dz'])} m, {f1(abs(pA['slope']))} % bout à bout ({f1(abs(pAl.get('slope', 0)))} % dans l'assiette) · B : Δ {f1(pB['dz'])} m, {f1(abs(pB['slope']))} % bout à bout, talus de ravine compris ({f1(abs(pBl.get('slope', 0)))} % dans l'assiette). <b>Le sol LiDAR HD (classe 2, pointillé gris) est peu fiable sous la friche arborée dense</b> (fausse butte de 3 à 6 m au droit des lames) : sol de référence RGE ALTI 1 m, <b>relevé géomètre à prévoir</b>. Les RDC du projet ({f2(rdc_min)} à {f2(max(b['rdc'] for b in D.BLOCKS))} m NGR) sont calés sur ce sol.</p>
</div>
<div class="a1mid"><div class="sec wide">{TERR}<div class=cap2>Coupe territoriale des Hauts à l'océan (≈ 10 km, axe OSO → ENE), hauteurs ×3</div></div>
 <div class="txt a1t"><p><b>Lecture</b> — Mille Roches est posé à mi-pente (≈ 116 m NGR) entre les Hauts de Saint-André et le littoral ; à l'est, un talus d'une dizaine de mètres (ravine, B2u) descend vers la plaine de la Rivière du Mât. Les deux lames R+{BA['nlev'] - 1} (faîtage {f2(fa_min)} à {f2(fa_max)} m NGR) restent dans l'épannelage des collectifs voisins (SIDR R+3).</p>
 <p><b>Conséquences</b> — lisière arborée du talus conservée (B2u non bâtie) ; {felled} arbres abattus, {planted} replantés ; eaux pluviales gérées à la parcelle avant le talus.</p></div></div>
</div>'''))

# ── A.2 assiette ──
P.append(page('A.2', 'Assiette foncière — division SIDR / FJT', f'''
<div class="g2 w60"><div><div class="fig">{svg_in('topo_overlay_ind1.svg')}</div><div class=note style="margin-top:1mm">Topographie de l'assiette FJT (orange) sur l'orthophoto IGN : courbes de niveau 1 m du MNT sol IGN RGE ALTI 1 m (maîtresses tous les 5 m, en m NGR), points cotés aux sommets de l'assiette et aux accès, pente dominante. Lot SIDR A à l'ouest (cession).</div></div>
<div class="txt"><h3>Lot SIDR à l'ouest</h3><p>Le permis de construire de la SIDR (« Opération Sirandane », NKN architecture, déposé le 30/09/2026 — 25 LLS R+3, 935 m² d'emprise) fixe le <b>lot A à l'ouest</b> : limite nord 33,86 m, ouest 46,70 m, est 62,50 m (limite avec l'assiette FJT), sud 24,87 + 16,05 m sur le chemin.</p>
<h3>Assiette retenue</h3><ul><li>Lot A SIDR ≈ {sep(sidr_area) if sidr_area else '2 005'} m² (reconstitué depuis les cotes du PC).</li><li><b>Assiette FJT ≈ {sep(lot)} m²</b> : façade sud sur le chemin Mille Roches, est sur le chemin et la ravine (B2u), nord sur les cases.</li>
<li>Bâtiments SIDR C et D (R+3, ≈ 12,5 m) à 3 m de la limite commune : vis-à-vis pris en compte dans l'implantation.</li><li>Les eaux usées de la SIDR sortent à l'angle nord-est du lot A : <b>servitude de réseaux</b> le long de la limite nord de l'assiette FJT.</li></ul>
<h3>Topographie</h3><ul><li>Sol de <b>{f1(TP['hmin'])} à {f1(TP['hmax'])} m NGR</b> sur l'assiette (Δ {f1(TP['dz'])} m), pente moyenne {f1(TP['slope'])} % vers le {TP['dir']} ; le chemin Mille Roches borde l'assiette à {f1(ch_min)}–{f1(ch_max)} m NGR (RGE ALTI).</li><li>Sol de référence : <b>RGE ALTI 1 m</b>. Le sol LiDAR HD (classe 2) est peu fiable sous la friche arborée dense ; relevé géomètre à prévoir.</li></ul>
<p class=warn><b>À confirmer</b> avec la SEMAC, NKN et le géomètre : plan de division (non transmis), tracé de la servitude, cote de référence PPRN, relevé topographique.</p>
<h3>Enveloppe constructible FJT</h3><table class=kv><tr><td>Assiette FJT</td><td>{sep(lot)} m²</td></tr><tr><td>Reculs Ue : voie 3 m · limites 4 m</td><td>—</td></tr><tr><td>Hors B2u (+1 m)</td><td>—</td></tr><tr><td><b>Enveloppe constructible</b></td><td><b>{sep(env)} m²</b></td></tr></table>
<div class="g2 mt"><figure><img src="plu_zonage_bh513.png"><figcaption>PLU 2025 — zonage Ue de BH 513 · planche n°2</figcaption></figure><figure><img src="heliodon.png"><figcaption>Héliodon TERLAB — ensoleillement de l'assiette</figcaption></figure></div>
</div></div>'''))

# ── A.3 / A.4 analyse du site : reportage photographique de Pierre (photos_site_ind1.py : plan de repérage calé sur l'orthophoto, vignettes, lecture du site) ──
PHS = PH.build()
P.append(page('A.3', 'Analyse du site — reportage photographique (1/2)', PHS['body1'], 'phpage'))
P.append(page('A.4', 'Analyse du site — reportage photographique (2/2) et lecture du site', PHS['body2'], 'phpage'))

# ── A.5 programme v2 : ce qui change depuis l'indice 1 (mail O. Nessus du 30/11/2026)
I1 = RC['ind1']; CE, CK = RC['cellules']['etroite'], RC['cellules']['kairos']
libre_rdc = sum(b['len'] * b['depth'] for b in RC['cellules']['etroite']['geo']['blocs'] if 'parking' not in b['nom']) - su * 1.10
CHG = ('<table class=cmp><tr><th>Poste</th><th>Indice 1 (26/10)</th><th>Indice V2</th></tr>'
  '<tr class=sec><td colspan=3>Programme</td></tr>'
  '<tr><td>Logements</td><td class=n>60 : 50 T1 20 m², 7 T1 bis 30 m², 3 T2 46 m²</td><td class=n>%d : %d T1 16 m², %d T1 25 m², %d T1 bis 30 m²</td></tr>'
  '<tr><td>SHAB cible du programme</td><td class=n>1 348 m²</td><td class=n>%s m²</td></tr>'
  '<tr><td>Pôle administratif MLE</td><td class=n>151 m² au RDC de B</td><td class=n><b>supprimé</b></td></tr>'
  '<tr><td>Micro-crèche</td><td class=n>100 m² + cour, RDC de A</td><td class=n><b>supprimée</b></td></tr>'
  '<tr><td>Communs FJT</td><td class=n>202 m²</td><td class=n>202 m² (inchangés)</td></tr>'
  '<tr><td>Espace extérieur des logements</td><td class=n>varangue 3,00 m</td><td class=n>terrasse couverte, 1,50 m de profondeur</td></tr>'
  '<tr class=sec><td colspan=3>Bâtiments (même implantation, lames recalées)</td></tr>'
  '<tr><td>Longueur cumulée des lames</td><td class=n>%s m</td><td class=n>%s m</td></tr>'
  '<tr><td>Profondeur des lames</td><td class=n>10,50 m</td><td class=n>9,00 m (A, B) · 8,70 m (A’, B’)</td></tr>'
  '<tr><td>Emprise bâtie</td><td class=n>%s m²</td><td class=n>%s m²</td></tr>'
  '<tr><td>Surface de plancher</td><td class=n>≈ 2 305 m² (avec MLE et crèche)</td><td class=n>%s m² (au nu des façades)</td></tr>'
  '<tr><td>Stationnement</td><td class=n>besoin FJT + MLE + crèche</td><td class=n>%d places pour %d requises</td></tr></table>') % (
  N, n16, n25, n30, sep(RC['programme']['shab']), f1(I1['longueur']), f1(CE['geo']['longueur']), sep(I1['emprise']), sep(CE['geo']['emprise']), sep(sdp), NPL, need['total'])
P.append(page('A.5', 'Programme v2 SEMAC — ce qui change depuis l\'indice 1', """
<div class="g2 w60"><div><h3>Demande de la SEMAC (30/11/2026)</h3><p>Suite à l'avis du comité d'engagement de la SEMAC, le programme est recentré sur le logement pour répondre au futur appel à projets de la DEETS : le <b>pôle administratif de la MLE</b> et la <b>micro-crèche</b> sortent de l'opération, les typologies sont réduites (50 T1 de 16 m², 7 T1 de 25 m², 3 T1 bis de 30 m²) et chaque logement reçoit une <b>terrasse couverte d'environ 4 m²</b>. Les espaces communs du FJT sont conservés à l'identique.</p>%s</div>
<div class="txt"><h3>Méthode de l'indice V2</h3><ul>
<li><b>Implantation de l'indice 1 conservée</b> (deux lames et leurs prolongements A’ et B’ sur le parking) ; chaque logement reprend la largeur qui donne sa <b>surface habitable nette</b>, autour des noyaux ; la face des coursives reste en place, la façade côté terrasse recule.</li>
<li><b>Surfaces garanties par plusieurs méthodes</b> confrontées (page A.12) : cellule type calculée, cellule type dessinée et mesurée pièce par pièce, géométrie aux axes, moteur de cellules ; la note du 16/11 (largeurs de 2,70 m aux axes) sous-estimait la largeur d'un T1 de 16 m² nets.</li>
<li><b>Deux cellules de studio comparées</b> (page A.11) : cellule étroite sans entrée et cellule « Kairos » (référence MGA, résidence Kairos 2, Le Tampon).</li>
<li>Rez-de-chaussée : les communs FJT restent sous A et B ; environ <b>%s m²</b> de rez sous les lames A et B sont libérés par le départ du pôle MLE et de la crèche (à affecter : logements, extension des communs ou lames plus courtes).</li></ul>
<p class=warn><b>À arbitrer</b> : affectation du rez libéré ; T1 de 16 m² : pièce à vivre de ≈ 13 m² (repère de 14 m² non tenu) ; local d'entretien à 5 m² au programme v2 contre 9 m² au cahier SEMAC 2023 (9,5 m² conservés).</p></div></div>""" % (CHG, sep(max(0, libre_rdc)))))

# ── A.6 scénario de l'indice V2 (plan, principe, chiffres clés, vues 3D)
P.append(page('A.6', VN1 + ' — deux lames recalées sur le programme v2', '''
<div class="g2 w60"><div class="fig white"><img src="pieces/plan-masse.svg"><div class="cap">Indice V2 — plan masse coté (BVE)</div></div>
<div class="txt"><h3>Principe</h3><p>Même parti qu'à l'indice 1 : deux lames R+%d à coursives autour d'une <b>cour plantée</b> réservée aux résidents, stationnement en haut de parcelle et rangée sur le chemin, prolongements A’ et B’ sur poteaux au-dessus du parking. Les lames sont plus courtes et moins profondes : studios de 3,30 m aux axes, terrasse couverte de 1,50 m.</p>
<ul><li><b>Bât. A</b> (est) : salle collective, sanitaires, locaux, hall des boîtes aux lettres au RDC ; logements aux étages.</li>
<li><b>Bât. B</b> (ouest) : bureaux FJT, accueil et rangement au RDC ; logements aux étages.</li>
<li>Entrées : résidence à l'est près de l'accès véhicules, FJT et public au sud ; partie clôturée des services FJT au RDC, cour des résidents au nord.</li>
<li>RDC calé au-dessus du terrain naturel (B3), sans sous-sol ; toitures 4 pans à 22°, débords 0,80 m.</li></ul>
<h3>Chiffres clés</h3>%s
<div class="g2 mt"><figure><img src="08-v1-iso.png"><figcaption>Maquette 3D — vue isométrique (vue de base)</figcaption></figure><figure><img src="10-best-rue.png"><figcaption>Maquette 3D — depuis le chemin (vue de base)</figcaption></figure></div></div></div>''' % (BA['nlev'] - 1, KV)))

# ── A.6 plan masse coloré (même gabarit pour la variante R+2, A.11)
def plan_page(num, title, svg_path, pc, fsrc, note_scen):
    src_txt = {'sonde-clotures': "clôtures d'après la sonde des clôtures du FJT final (cloture-fjt-resultat.json), en attendant leur export dans result.json", 'planche': "clôtures d'après le projet BVE"}.get(fsrc, 'clôtures indicatives')
    return page(num, title, '''
<div class="planrow"><div class="plancol">%s</div>%s</div>
<p class=note>Orthophoto IGN (Géoplateforme, 2026) · repère maquette, RGR92 UTM 40S · échelle 1/500 sur A3 (barre graphique : 20 m) · %s d'après la sonde BVE · voisins SIDR d'après le PC (NKN, sept. 2026) · %s · fonctions et teintes des espaces : catalogue USAGES de BVE.</p>''' % (inline(svg_path), pc['legend'], note_scen, src_txt), 'planpage')
P.append(plan_page('A.7', VN1 + ' — plan masse coloré 1/500', os.path.join(OUT, 'plan_couleur.svg'), pc_info, FSRC, 'lames et prolongements sur poteaux'))

# ── A.7 plans RDC et étage courant (+ logements types)
todo5 = ''
if studio_ecarts:
    todo5 = '<p class=warn><b>TODO — plans de cellules à régénérer</b> : %s. Les plans ci-dessus ne sont pas encore conformes au programme du tableau de surfaces.</p>' % ' ; '.join(studio_ecarts)
P.append(page('A.8', VN1 + ' — rez-de-chaussée et étage courant', """
<div class="g2 eq"><figure class="pl"><img src="pieces/plan-RDC.svg"><figcaption>Rez-de-chaussée (± 0,00 : %s à %s m NGR) — communs FJT, salle collective, bureaux ; parking sous A' et B'</figcaption></figure>
<figure class="pl"><img src="pieces/plan-R1.svg"><figcaption>Étage courant, R+1 (+ 3,00) — logements en travées, coursives sur la cour, terrasses côté extérieur</figcaption></figure></div>
<p class=note>Plans de la planche BVE, recadrés sur les bâtiments (échelle ≈ 1/250) ; trame 0,30 m ; profondeur des logements 5,70 m aux axes ; terrasse couverte 1,50 m. <b>L'aménagement intérieur dessiné par le moteur de cellules est un repli</b> (« entrée, séjour, varangue ») : il n'a pas de recette pour les studios de moins de 20 m². Les plans types de référence sont ceux de la page A.9.</p>""" % (f2(rdc_min), f2(max(b['rdc'] for b in D.BLOCKS))), 'plans'))

# ── A.9 cellules types de l'indice V2 (cellule étroite retenue pour le dessin)
P.append(page('A.9', VN1 + ' — logements types (cellule étroite)', """
<div class="types3">%s%s%s</div>
<p class=note>Plans cotés des cellules types, surfaces mesurées pièce par pièce (salle d'eau + pièce à vivre, gaine déduite). Murs : séparatif 0,18 m, façades 0,20 m, cloisons 0,07 m (hypothèses à confirmer). Porte palière de 1,00 m. Aucune entrée : la porte palière ouvre dans la pièce à vivre, cuisine ouverte le long du mur.</p>""" % (
    img('pieces/cellule-etroite-T1s.svg', 'T1 16 m² — 3,30 m aux axes'), img('pieces/cellule-etroite-T1.svg', 'T1 25 m² — 5,10 m aux axes'), img('pieces/cellule-etroite-T1bis.svg', 'T1 bis 30 m² — 6,00 m aux axes')), 'plans'))

# ── A.8 coupes et façades urbaines
P.append(page('A.10', VN1 + ' — coupes et façades urbaines', '''
<div class="sec"><div class="cap">Coupe AA — transversale au droit des deux lames (regard vers le nord-nord-est) · lot SIDR à gauche (ouest), chemin Mille Roches à droite (est)</div>%s</div>
<div class="sec"><div class="cap">Façade urbaine est — depuis le chemin Mille Roches (regard vers l'ouest-nord-ouest) · lames A et B en premier plan, A' et B' sur poteaux au fond</div>%s</div>
<div class="sec"><div class="cap">Façade urbaine sud — depuis le chemin Mille Roches (regard vers le nord)</div>%s</div>
<p class=note>Terrain naturel : maillage de la maquette (IGN RGE ALTI / LiDAR HD), trait fort · bâti existant : IGN BD TOPO (hauteurs mesurées), voisins SIDR d'après le PC, trait gris selon la profondeur · arbres : LiDAR HD, %d abattus ôtés · projet : RDC %s à %s m NGR, niveaux de %s m, toitures 4 pans 22°, débord 0,80 m · terrasses couvertes 1,50 m · cotes en m NGR · %s.</p>''' % (
    inline(os.path.join(OUT, 'coupe_AA.svg')), inline(os.path.join(OUT, 'facade_est.svg')), inline(os.path.join(OUT, 'facade_sud.svg')), felled, f2(rdc_min), f2(max(b['rdc'] for b in D.BLOCKS)), f2(BA['hEtage']), ('façades en élévation au trait noir et blanc, projetées depuis le GLB détaillé de la maquette (arêtes vives seulement ; vitrages en gris, toitures hachurées dans le sens de la pente)' if SC.GL.has_detail() else 'baies indicatives (travée 3,60 m)')), 'sections'))

def vue(src, cap, cls='', pos='center'):
    return '<figure class="%s"><div class="vimg"><img src="%s" style="object-position:%s"></div><figcaption>%s</figcaption></figure>' % (cls, src, pos, cap)
# ── A.11 deux cellules de studio comparées (étroite / Kairos)
def ctab():
    lab = {'T1s': 'T1 16 m²', 'T1': 'T1 25 m²', 'T1bis': 'T1 bis 30 m²'}
    r = '<table class=cmp><tr><th>Cellule</th><th>Étroite</th><th>Kairos</th></tr>'
    for t in ('T1s', 'T1', 'T1bis'):
        e, k = CE['types'][t], CK['types'][t]
        r += '<tr class=sec><td colspan=3>%s</td></tr>' % lab[t]
        r += '<tr><td>Largeur × profondeur aux axes</td><td class=n>%s × 5,70 m</td><td class=n>%s × 4,50 m</td></tr>' % (f2(e['largeurAxes']), f2(k['largeurAxes']))
        r += '<tr><td>SHAB dessinée (pièce à vivre)</td><td class=n>%s m² (%s)</td><td class=n>%s m² (%s)</td></tr>' % (f2(e['dessinee']), f2(e['piece']), f2(k['dessinee']), f2(k['piece']))
        r += '<tr><td>Terrasse sur toute la largeur</td><td class=n>%s m²</td><td class=n>%s m²</td></tr>' % (f2(e['terrasse']), f2(k['terrasse']))
    r += '<tr class=sec><td colspan=3>Opération (60 logements)</td></tr>'
    for lab_, k_, u in (('Longueur cumulée des lames', 'longueur', 'm'), ('Emprise bâtie', 'emprise', 'm²'), ('Terrasses', 'terrasses', 'm²'), ('Coursives (tous niveaux)', 'coursives', 'm²')):
        r += '<tr><td>%s</td><td class=n>%s %s</td><td class=n>%s %s</td></tr>' % (lab_, sep(CE['geo'][k_]), u, sep(CK['geo'][k_]), u)
    r += '<tr><td>SHAB nette dessinée</td><td class=n>%s m²</td><td class=n>%s m²</td></tr></table>' % (sep(CE['dessinee']), sep(CK['dessinee']))
    return r
P.append(page('A.11', 'Deux cellules de studio comparées — étroite et « Kairos »', """
<div class="g2 w60"><div class="cel2">%s%s%s%s</div>
<div class="txt"><h3>Comparaison</h3>%s
<p class=note><b>Kairos 2</b> (MGA, 51 studios, Le Tampon) : studio de 20,70 m², pièce à vivre de 16,65 m², salle d'eau en façade à côté de la varangue, sans entrée. À 16 m², la pièce à vivre tombe à ≈ 13 m² dans les deux cellules.</p>
<p><b>Lecture</b> — à surface habitable égale, la cellule étroite donne des lames plus courtes (%s m contre %s m), moins de façade et moins de coursive ; c'est elle qui est dessinée dans les plans de cet indice. La cellule Kairos, moins profonde, éclaire la salle d'eau en façade et donne des terrasses plus larges, au prix de %s m de lames en plus. <b>Choix de la cellule à arrêter.</b></p></div></div>""" % (
    img('pieces/cellule-etroite-T1s.svg', 'Étroite — T1 16 m²'), img('pieces/cellule-kairos-T1s.svg', 'Kairos — T1 16 m²'),
    img('pieces/cellule-etroite-T1bis.svg', 'Étroite — T1 bis 30 m²'), img('pieces/cellule-kairos-T1bis.svg', 'Kairos — T1 bis 30 m²'),
    ctab(), f1(CE['geo']['longueur']), f1(CK['geo']['longueur']), f1(CK['geo']['longueur'] - CE['geo']['longueur'])), 'plans'))

# ── A.12 recoupement des surfaces
def rtab():
    r = '<table class=cmp><tr><th>Méthode — surface habitable des 60 logements</th><th>SHAB</th><th>Écart / programme</th><th>Fiabilité</th></tr>'
    p0 = RC['programme']['shab']
    for m in RC['methodes']:
        r += '<tr><td>%s</td><td class=n><b>%s m²</b></td><td class=n>%+d %%</td><td>%s</td></tr>' % (m['titre'], sep(m['shab']), round(100 * (m['shab'] / p0 - 1)), m['fiable'])
    r += '</table><table class="cmp mt"><tr><th>Méthode — surface de plancher</th><th>SDP</th></tr>'
    for x in RC['sdp']: r += '<tr><td>%s</td><td class=n><b>%s m²</b></td></tr>' % (x['titre'], sep(x['sdp']))
    return r + '</table>'
P.append(page('A.12', 'Surfaces — recoupement par plusieurs méthodes', """
<div class="g2 w60"><div>%s</div>
<div class="txt"><h3>Ce que l'on retient</h3><ul>
<li><b>SHAB nette : %s m²</b> (cellules dessinées, cellule étroite), au-dessus des %s m² du programme : chaque logement atteint sa surface cible au minimum, arrondi à la trame de 0,30 m.</li>
<li><b>SDP : %s m²</b>, calculée au nu intérieur des façades (logements) + annexes avec leurs murs ; deux méthodes indépendantes concordent à ± 3 m². Le ratio forfaitaire du moteur (%s m²) la surestime : il part d'une SHAB aux axes.</li>
<li>Les surfaces « aux axes » (géométrie, moteur) comptent les murs : elles ne sont pas des surfaces habitables.</li>
<li>La note du 16/11 (scénario 3, %s m²) reposait sur des largeurs de 2,70 m aux axes : un T1 de 2,70 m fait ≈ 13 m² nets, pas 16.</li></ul>
<p class=warn><b>Hypothèses à confirmer</b> : épaisseurs de murs (séparatif 0,18 m, façades 0,20 m, cloisons 0,07 m), gaine de 0,25 m² par logement. Une épaisseur de séparatif de 0,20 m retire ≈ 0,1 m² par T1.</p></div></div>""" % (
    rtab(), sep(shab), sep(RC['programme']['shab']), sep(sdp), sep(sdp_ratio), sep(next(m['shab'] for m in RC['methodes'] if m['id'] == 'note1611'))), 'surf'))

# ── A.10 surfaces et vigilance
def niveau_dest(n):
    parts = (['Logements'] if n['logements'] else []) + sorted({a['group'] for a in n['annexes']}, key=lambda g: g)
    if n.get('parking'): parts = ['Rez-de-chaussée sur poteaux — stationnement']
    return ' · '.join(parts) if parts else '—'
def surf_rows(Fb, N, nT1, nT1b, nT2, shab, su, sdp):
    rows = ''
    for b in Fb['batiments']:
        for n in sorted(b['niveaux'], key=lambda n: ['RDC', 'R+1', 'R+2', 'R+3', 'R+4'].index(n['level']) if n['level'] in ['RDC', 'R+1', 'R+2', 'R+3', 'R+4'] else 9):
            lg = n['logements']; a1, a1b, a2 = lg.get('T1', 0), lg.get('T1bis', 0), lg.get('T2', 0)
            cell = lambda v: v if v else '—'
            rows += '<tr><td>%s</td><td>%s</td><td>%s</td><td class=n>%s</td><td class=n>%s</td><td class=n>%s</td><td class=n><b>%s</b></td><td class=n>%s</td><td class=n>%s</td><td class=n>%s</td></tr>' % (
                b['name'], n['level'], niveau_dest(n), cell(a1), cell(a1b), cell(a2), cell(a1 + a1b + a2), f1(n['shab']) if n['shab'] else '—', f1(n['su'] - n['shab']) if n['su'] - n['shab'] > 0.05 else '—', f1(n['sdp']) if n['sdp'] else '—')
        bt = b['totaux']; lg = bt['logements']
        rows += '<tr class=sub><td colspan=3>Total %s</td><td class=n>%d</td><td class=n>%d</td><td class=n>%d</td><td class=n>%d</td><td class=n>%s</td><td class=n>%s</td><td class=n>%s</td></tr>' % (b['name'], lg.get('T1', 0), lg.get('T1bis', 0), lg.get('T2', 0), lg.get('T1', 0) + lg.get('T1bis', 0) + lg.get('T2', 0), f1(bt['shab']), (f1(bt['suAnnexes']) if bt['suAnnexes'] else '—'), f1(bt['sdp']))
    rows += '<tr class=tot><td colspan=3>TOTAL — %d logements</td><td class=n>%d</td><td class=n>%d</td><td class=n>%d</td><td class=n>%d</td><td class=n>%s</td><td class=n>%s</td><td class=n>%s</td></tr>' % (N, nT1, nT1b, nT2, nT1 + nT1b + nT2, f1(shab), f1(su), f1(sdp))
    return rows
def surf_rows_v2():
    rows = ''; LV = ['RDC', 'R+1', 'R+2', 'R+3', 'R+4']
    for b in F['batiments']:
        tt = dict(a=0, b=0, c=0, sh=0.0, su=0.0, sdp=0.0)
        for n in sorted(b['niveaux'], key=lambda n: LV.index(n['level']) if n['level'] in LV else 9):
            rc = next((x for x in RC['niveaux'] if x['bloc'] == b['name'] and x['level'] == n['level']), None) or {'T1s': 0, 'T1': 0, 'T1bis': 0, 'shabNette': 0, 'sdpLogements': 0}
            an = sum(a['su'] for a in n['annexes']); sdp_n = rc['sdpLogements'] + an * 1.10
            cell = lambda v: v if v else '—'
            rows += '<tr><td>%s</td><td>%s</td><td>%s</td><td class=n>%s</td><td class=n>%s</td><td class=n>%s</td><td class=n><b>%s</b></td><td class=n>%s</td><td class=n>%s</td><td class=n>%s</td></tr>' % (
                b['name'], n['level'], niveau_dest(n), cell(rc['T1s']), cell(rc['T1']), cell(rc['T1bis']), cell(rc['T1s'] + rc['T1'] + rc['T1bis']), f1(rc['shabNette']) if rc['shabNette'] else '—', f1(an) if an else '—', f1(sdp_n) if sdp_n else '—')
            tt['a'] += rc['T1s']; tt['b'] += rc['T1']; tt['c'] += rc['T1bis']; tt['sh'] += rc['shabNette']; tt['su'] += an; tt['sdp'] += sdp_n
        rows += '<tr class=sub><td colspan=3>Total %s</td><td class=n>%d</td><td class=n>%d</td><td class=n>%d</td><td class=n>%d</td><td class=n>%s</td><td class=n>%s</td><td class=n>%s</td></tr>' % (b['name'], tt['a'], tt['b'], tt['c'], tt['a'] + tt['b'] + tt['c'], f1(tt['sh']), f1(tt['su']) if tt['su'] else '—', f1(tt['sdp']))
    rows += '<tr class=tot><td colspan=3>TOTAL — %d logements</td><td class=n>%d</td><td class=n>%d</td><td class=n>%d</td><td class=n>%d</td><td class=n>%s</td><td class=n>%s</td><td class=n>%s</td></tr>' % (N, n16, n25, n30, n16 + n25 + n30, f1(shab), f1(su), f1(sdp))
    return rows
rows = surf_rows_v2()
synth = ('<table class=grid><tr><th>Type</th><th>Nombre</th><th>Surface cible</th><th>SHAB cible cumulée</th><th>SHAB dessinée</th></tr>' + ''.join('<tr><td>%s</td><td class=n>%d</td><td class=n>%d m²</td><td class=n>%s m²</td><td class=n>%s m²</td></tr>' % (CE['types'][t]['libelle'], n_, CE['types'][t]['dessinee'] and int(RC['cellules']['etroite']['types'][t]['libelle'].split()[-2]), sep(n_ * int(RC['cellules']['etroite']['types'][t]['libelle'].split()[-2])), f2(CE['types'][t]['dessinee'])) for t, n_ in (('T1s', n16), ('T1', n25), ('T1bis', n30))) + '</table>')
synth = ''   # indice V2 : types et surfaces par type en A.9 et A.11 (page A.13 pleine)
def fence_metre():
    if not fences: return '<tr><td>Clôtures</td><td class=n>—</td><td><b>TODO</b> : métré non fourni (pas de données « fence »)</td></tr>'
    L = {}; nb = {}; og = {}
    for f in fences:
        L[f['modele']] = L.get(f['modele'], 0) + D.poly_len(f['pts']); nb[f['modele']] = nb.get(f['modele'], 0) + 1
        for g in f['gates']: og[g['kind']] = og.get(g['kind'], 0) + 1
    nm = {'grillage-haie': 'grillage doublé d\'une haie', 'grille-bahut-haie': 'grille sur bahut doublée d\'une haie'}
    r = ''.join('<tr><td>Clôture — %s</td><td class=n>%s ml</td><td>%d tronçon(s)</td></tr>' % (nm.get(k, k), sep(v), nb[k]) for k, v in L.items())
    r += '<tr><td>Ouvertures</td><td class=n>%d</td><td>%s</td></tr>' % (sum(og.values()), ' · '.join('%d %s' % (v, k) for k, v in og.items()))
    if FSRC == 'sonde-clotures': r += '<tr><td colspan=3><b>TODO</b> : métré issu de la sonde des clôtures ; à relire dans result.json après régénération.</td></tr>'
    return r
synt2 = ('<table class=grid>'
  '<tr><td>Logements</td><td class=n>%d</td><td>%d T1 16 m² + %d T1 25 m² + %d T1 bis 30 m²</td></tr>'
  '<tr><td>Surface habitable nette</td><td class=n>%s m²</td><td>moyenne %s m² / logement (cellules dessinées)</td></tr>'
  '<tr><td>Locaux annexes (SU)</td><td class=n>%s m²</td><td>communs FJT%s%s</td></tr>'
  '<tr><td>Surface de plancher</td><td class=n>%s m²</td><td>%s</td></tr>'
  '<tr><td>Ratio SHAB / SDP</td><td class=n>%s</td><td>coursives et terrasses extérieures hors SDP</td></tr>'
  '<tr><td>Emprise bâtie</td><td class=n>%s m²</td><td>%d %% de l\'assiette (CES maximal %s)</td></tr>'
  '<tr><td>Stationnement</td><td class=n>%d pl.</td><td>besoin %d (%s) · haut de parcelle %d · allée %d · rangée sud %d</td></tr>'
  '<tr><td>Arbres</td><td class=n>%d / %d</td><td>abattus / replantés</td></tr>%s</table>') % (
  N, n16, n25, n30, f1(shab), f1(shab / N), f1(su), '', '', f1(sdp), ('cible %s m² (%+d %%)' % (sep(sdp_cible), round(100 * (sdp / sdp_cible - 1)))) if sdp_cible else '', f2(shab / sdp),
  sep(empr), round(100 * empr / lot), R['site']['zonage'].get('ces', '—'), NPL, need['total'], par_use, p_haut, p_allee, p_poche + p_autre, felled, planted, fence_metre())
# points de vigilance : fixes + alertes lues dans la planche
AC = R.get('accesChaleur') or {}; ACR = AC.get('resume') or {}; ACV = {v['code']: v for v in AC.get('verdicts', [])}
alertes = [a['msg'] for a in (Q.get('alertes') or [])] + [a['msg'] for a in (R.get('reserve', {}).get('alertes') or [])] + [v['msg'] for v in F['verdicts'] if v['level'] not in ('ok', 'info')]
alertes = [a for a in dict.fromkeys(alertes) if not (NPL < need['total'] and re.search(r'[Dd]éficit', a))]   # le déficit de stationnement a son propre point de vigilance (places dessinées)
vig = ['<li><b>PLU 2025 — zone Ue</b> : l\'hébergement (FJT) y est <b>interdit</b>. Évolution du PLU à engager avec la Ville, en commun avec l\'opération SIDR.</li>',
       '<li><b>Assiette</b> : plan de division et servitude de réseaux à obtenir (SEMAC, NKN, géomètre).</li>',
       '<li><b>PPRN</b> : cote de référence B3 à obtenir ; l\'accès véhicules traverse la bande B2u : à faire valider.</li>',
       '<li><b>Stationnement</b> : %d places pour un besoin de %d (programme v2 : 20 places, 1 pour 3 logements).</li>' % (NPL, need['total']),
       '<li><b>Programme v2</b> : rez-de-chaussée libéré par le départ du pôle MLE et de la crèche, à affecter ; salle collective de %s m² inchangée.</li>' % (sep(salle) if salle else '—'),
       '<li><b>Topographie</b> : relevé géomètre à commander ; l\'étude repose sur le RGE ALTI 1 m (sol) et le LiDAR HD IGN (végétation) ; le sol LiDAR est peu fiable sous la friche.</li>']
if NPL < need['total']: vig[3] = '<li><b>Stationnement</b> : déficit de %d place(s) : %d places pour un besoin de %d, PMR %d / %d ; accepté provisoirement, à retrouver (décision de Mathias, 23/10).</li>' % (need['total'] - NPL, NPL, need['total'], pmr_have, pmr_need)
_cs = ((AC.get('vehicules') or {}).get('culDeSac') or [None])[0]
if _cs and 'ACCES_CUL_DE_SAC' in ACV: vig.append('<li><b>Accès véhicules</b> : impasse de %s m pour %d places, sans aire de retournement, %d seul portail (à valider).</li>' % (sep(_cs['longueur']), len(_cs['places']), ACR.get('portails', 1)))
if 'ACCES_LIAISON_PIETONNE_ESTIMEE' in ACV: vig.append('<li><b>Liaison piétonne</b> entre le stationnement et les halls : %s liaison(s) estimée(s) (%s m), à tracer au plan.</li>' % (ACR.get('liaisonsEstimees', '?'), (re.search(r'\((\d+) m\)', ACV['ACCES_LIAISON_PIETONNE_ESTIMEE']['msg']) or [0, '?'])[1]))
if AC.get('conflits'): vig.append('<li><b>Conflit piétons / véhicules</b> : %s m sur l’allée du parking.</li>' % f1(AC['conflits'][0]['longueur']))
_sas = [s for f_ in ('BtAsurparking', 'BtBsurparking') for s in (D._S.jload('logements-v1-%s.bimshow-house.json' % f_).get('sas') or [])] if os.path.exists(os.path.join(D.PL, 'logements-v1-BtAsurparking.bimshow-house.json')) else []
if _sas: vig.append('<li><b>Sas obligatoire</b> entre le parking couvert et les circulations (%d sas de %s m² mini, Bât. A’ et B’), avec paroi coupe-feu hall / parking.</li>' % (len(_sas), f1(min(s['surface'] for s in _sas)).replace(',0', '')))
_ty = LG.get('types', {}); _t2m = (_ty.get('T2') or {}).get('shabMoy'); _tbm = (_ty.get('T1bis') or {}).get('shabMoy')
vig.append('<li><b>T1 de 16 m²</b> : pièce à vivre de %s m² (cellule étroite), sous le repère de 14 m² ; au-dessus du minimum de décence (9 m²). Écart demandé par le programme v2, à valider avec la SEMAC et la MLE.</li>' % f2(CE['types']['T1s']['piece']))
_pl_ratio = NPL / N if N else 0
SEMAC_BOX = ('<div class=warn style="margin-top:3mm"><h3 style="margin-top:0">Cahier des prescriptions SEMAC 2023 — écarts restants</h3><ul>'
    '<li><b>Local d\'entretien</b> : 5 m² au programme v2, 9 m² minimum au cahier ; 9,5 m² conservés au plan.</li>'
    '<li><b>Stationnement</b> : %s place par logement pour 1 (ratio FJT à faire trancher).</li>'
    '<li><b>Terrasses</b> : sur toute la largeur du logement (%s m² en tout, programme : 240 m²) ; à réduire à 4 m² si le coût l\'exige.</li></ul>'
    '<p class=note>Points non évaluables à l\'esquisse (garde-corps, ventilation des salles d\'eau, revêtements…).</p></div>') % (('%.2f' % (NPL / N if N else 0)).replace('.', ','), sep(CE['geo']['terrasses']))
if alertes: vig.append('<li><b>Alertes de la sonde BVE</b> : %s.</li>' % ' ; '.join(alertes))
# indice V2 : écarts de studios du moteur (surfaces aux axes) non repris, les plans types sont ceux de la page A.9
_rp = {}
for _r in (R.get('circulationsOperation') or {}).get('rampes') or []: _rp.setdefault((_r['allee'].split('>')[0].replace('pieton-', ''), round(_r['longueur'], 1)), _r)
if _rp: vig.append('<li><b>Rampes à 5 %%</b> (%s) : à confirmer avec le terrassement.</li>' % ' ; '.join('accès %s : %s m, %d palier(s)' % ({'logements': 'résidents'}.get(u, u), f1(r['longueur']), r['paliers']) for (u, _), r in _rp.items()))
_lg = next((v for v in ((R.get('circulationsOperation') or {}).get('verdicts') or []) if v['code'] == 'CIRC_OP_LARGEUR'), None)
if _lg:
    _n = re.search(r'(\d+) passage', _lg['msg']); _v = [float(x) for x in re.findall(r'([\d.]+) m < [\d.]+ m', _lg['msg'])]; _s = re.search(r'< ([\d.]+) m', _lg['msg'])
    vig.append('<li><b>Circulations</b> : %s passage(s) de raccord coursive / palier sous la largeur libre de %s m (minimum %s m) : à élargir ou à valider avec le bureau de contrôle.</li>' % (_n.group(1) if _n else '?', f2(float(_s.group(1))) if _s else '1,20', f2(min(_v)) if _v else '?'))
if FSRC == 'sonde-clotures': vig.append('<li><b>Clôtures</b> : %s ml au total (grillage-haie sur les limites et dans la cour, grille sur bahut sur la voie). Zone B3 : transparence hydraulique à vérifier sur la grille à bahut ; tracé issu de la sonde des clôtures, à relire dans result.json (TODO).</li>' % sep(sum(D.poly_len(f['pts']) for f in fences)))
elif not fences: vig.append('<li><b>Clôtures et espaces extérieurs</b> (TODO) : tracé et métré à reprendre depuis le projet BVE.</li>')
P.append(page('A.13', VN1 + ' — tableau de surfaces et points de vigilance', '''
<div class="g2 w60"><div><h3>Programme par bâtiment et par niveau</h3><table class=grid><tr><th>Bât.</th><th>Niveau</th><th>Destination</th><th>T1 16</th><th>T1 25</th><th>T1 bis 30</th><th>Logements</th><th>SHAB nette m²</th><th>Annexes SU m²</th><th>SDP m²</th></tr>%s</table>
<h3 class=mt>Synthèse</h3>%s<div class=mt>%s</div>
<p class=note>SHAB nette : cellules types dessinées (page A.9) ; SU annexes : communs FJT ; SDP : logements au nu intérieur des façades + annexes avec leurs murs (page A.12) ; coursives et terrasses hors SDP. Projet BVE p_fjtbh513v2e, dossier %s.</p></div>
<div class="txt"><h3>Points de vigilance</h3><ol>%s</ol>
<h3>Suite proposée</h3><ul><li>Réunion Ville / SEMAC / SIDR sur l'évolution du PLU.</li><li>Affectation du rez libéré et choix de la cellule de studio.</li><li>Estimation des travaux et montage (LLTS, FSE, bonus EPFR).</li><li>Perspectives d'ambiance contrôlées pour la présentation aux élus.</li></ul>%s</div></div>''' % (
    rows, synt2, synth, D.PJ.get('cartouche', {}).get('dossier', ''), ''.join(vig), SEMAC_BOX), 'surf'))

CSS = open(os.path.join(HERE, 'build_report_v2.py'), encoding='utf-8').read().split("CSS = '''")[1].split("'''")[0] + '''
.fig.white{background:#fff}.fig img{width:100%;display:block}.fig.tall{height:170mm}.fig.tall img.cover-img{width:100%;height:100%;object-fit:cover}
.sections .sec{margin-bottom:2.5mm}.sections .sec svg.sx{width:100%;height:auto;max-height:78mm;display:block;border:1px solid #e6e6e6}
.planpage .body{left:6mm;right:6mm}.planrow{display:flex;gap:5mm;align-items:flex-start}.plancol{width:300mm;height:249.6mm;border:1px solid #999;flex:none}.plancol svg{display:block}\n.leg{flex:1;font-size:8.6pt}.leg h4{margin:0 0 2mm;font-size:11pt;color:#3e6f2c;text-transform:uppercase;letter-spacing:.04em}.leg h5{margin:3mm 0 1mm;font-size:8.5pt;border-bottom:1px solid #ccc;padding-bottom:.6mm}.leg .li{display:flex;align-items:center;gap:2mm;line-height:1.15;margin:.3mm 0}.leg .li svg{flex:none}
.plans .g2.eq{grid-template-columns:1fr 1fr;gap:6mm}.plans figure.pl img{width:100%;height:178mm;object-fit:contain;border:1px solid #ddd;background:#fff}
.types3{display:grid;grid-template-columns:1fr 1.2fr 1fr;gap:5mm;align-items:end}.types3 img{border:none;max-height:44mm;object-fit:contain}.todo{border:2px dashed #e08a2c;color:#8a4a00;padding:6mm;font-size:9pt;text-align:center}
.vimg{position:relative;height:100%}.vues .persp{height:238mm}.vues .persp figure{display:flex;flex-direction:column}.vues .persp .vimg{flex:1;overflow:hidden;border:1px solid #ddd}.vues .persp img{width:100%;height:100%;object-fit:cover;border:none}
.prov{position:absolute;left:3mm;top:3mm;background:rgba(224,138,44,.92);color:#fff;font-size:8pt;font-weight:700;padding:.8mm 2.5mm;letter-spacing:.06em}
.cmp{width:100%;border-collapse:collapse;font-size:9.5pt}.cmp th{background:#3e6f2c;color:#fff;padding:1.2mm 1.6mm;text-align:right}.cmp th:first-child{text-align:left}.cmp td{padding:1mm 1.6mm;border-bottom:1px solid #ddd}.cmp td.n{text-align:right;white-space:nowrap}.cmp tr.sec td{background:#eef6e8;font-weight:700}.cmp td.e{font-weight:700}
.circp .body{left:8mm;right:8mm}.a13{display:grid;grid-template-columns:250mm 1fr;gap:6mm}.cgrid2{display:grid;grid-template-columns:1fr 1fr;gap:3mm 4mm}.a13 .cf img{height:106mm}.a13r .cmp{font-size:9pt}.a13r .txt p{font-size:10pt;margin:0}.cgrid3{display:grid;grid-template-columns:1fr 1fr 1fr;gap:3mm 4mm}.g3t{display:grid;grid-template-columns:1fr 1fr 1fr;gap:4mm;align-items:start}.cf{margin:0;text-align:center}.cf img{height:75mm;width:100%;object-fit:contain;display:block}.cf figcaption{font-size:9pt;margin-top:.5mm}.circp .cmp{font-size:8.6pt}.circp .cmp td,.circp .cmp th{padding:.5mm 1.3mm;text-align:left}.circp .cmp tr.sec td{font-weight:700}.circp .txt p{font-size:10pt;margin:0}
footer .ef{width:100mm}
.a16{display:grid;grid-template-columns:1fr 170mm;gap:6mm;align-items:start}.a16p figure.pl img,.a16i figure.pl img{width:100%;height:auto;max-height:215mm;object-fit:contain;border:1px solid #ddd;background:#fff}.a16i figure.big img{border:1px solid #ddd}
.a11{display:grid;grid-template-columns:215mm 1fr;gap:6mm;align-items:start}.a11p{display:grid;grid-template-columns:1fr;gap:4mm}.a11p figure.pl img{height:116mm;object-fit:contain;border:1px solid #ddd;background:#fff}.a11i figure.big .vimg{height:auto}.a11i figure.big img{border:1px solid #ddd}.a11i .g2{margin-top:4mm;gap:4mm}
.a1{display:grid;grid-template-columns:200mm 1fr;gap:4mm 6mm;align-items:start}.a1imgs{display:grid;grid-template-columns:68mm 1fr;gap:4mm;align-items:start;margin-bottom:4mm}.a1L .plut{font-size:7.6pt}.a1R .prof{margin-top:2mm}.a1t{font-size:9pt}.a1t p,.a1t li{line-height:1.3;margin:0 0 1mm}.a1t h3{font-size:9.5pt;margin:1.5mm 0 1mm}
.a1mid{grid-column:1/-1;display:grid;grid-template-columns:285mm 1fr;gap:5mm;align-items:center}.a1mid .sec svg{border:1px solid #e6e6e6}.cap2{font-size:7.5pt;color:#555}
.a1bot{display:grid;grid-template-columns:1fr 1fr;gap:5mm;margin-top:3mm}.prof svg{width:100%;height:auto;display:block;border:1px solid #ddd}
.plut{font-size:7.4pt}.plut th{background:#7cb85f;color:#fff;padding:.7mm 1.2mm;text-align:left;font-size:7.4pt}.plut td{border-bottom:1px solid #e3e3e3;padding:.5mm 1.2mm;vertical-align:top;line-height:1.2}.plut td.c{text-align:center;white-space:nowrap;width:15mm}.plut .nt{color:#777;font-size:6.6pt}.conf{color:#b35d00;font-size:6.6pt}
.ok{color:#2e8b2e;font-size:10pt}.ko{color:#c62828;font-size:10pt}.chk{color:#b35d00;font-size:7pt}
.surf .grid{font-size:9pt}.surf .grid td,.surf .grid th{padding:1.1mm 1.4mm}.surf .grid th{font-size:9pt}.grid tr.sub td{background:#eef6e8;font-weight:600}.surf .txt{font-size:10pt}
'''
CSS += PHS['css'] + '.cel2{display:grid;grid-template-columns:1fr 1fr;gap:3mm 5mm}.cel2 img{width:100%;max-height:122mm;object-fit:contain;object-position:left top}.cel2 figure{margin:0}'
# rapport diffusé au client : A.17 (circulations) et A.18 (accès) restent en interne ; noms de variantes homogènes dans les tableaux et le texte
P = [p for p in P if '<b>A.17</b>' not in p and '<b>A.18</b>' not in p]
def _noms(h): return h
html = '<!doctype html><html lang=fr><head><meta charset=utf-8><title>Faisabilité Opération Mille Roches BH 513 — indice V2</title><style>%s</style></head><body>%s</body></html>' % (CSS, _noms(''.join(P)))
html_path = os.path.join(OUT, 'rapport.html'); open(html_path, 'w', encoding='utf-8').write(html)
print('pages', len(P), '| logts', N, T['logements'], '| SHAB', shab, '| SDP', sdp, '| emprise', empr, '| places', NPL, '| clôtures', len(fences), '| écarts studios', studio_ecarts)
pdf = os.path.join(OUT, 'rapport-indv2.pdf')
try: open(pdf, 'ab').close()
except OSError:   # PDF ouvert dans un lecteur (Windows verrouille le fichier) : on écrit à côté plutôt que d'échouer
    pdf = os.path.join(OUT, 'rapport-indv2-%s.pdf' % datetime.datetime.now().strftime('%H%M')); print('rapport-indv2.pdf verrouillé : écriture dans', pdf)
subprocess.run([NODE, SHOT, html_path, pdf], check=True, timeout=280)
print('PDF', pdf, os.path.getsize(pdf))
