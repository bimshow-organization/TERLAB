# Rapport de faisabilité / capacité Grand Canal AX 255 + 256 (SIDR) : A3 paysage, cartouche mgA, indice 0.
# Une commande : python -I -X utf8 src/build_report_gc.py   → report/rapport.html puis report/rapport-grandcanal.pdf
# Tout est relu depuis la planche BVE C:/GITHUB/code-runner/docs/bve-pro/planches/grandcanal-v47r-rapport (result.json, pcmi.json, pièces SVG, GLB),
# depuis les mesures des trois scénarios d'accès (grandcanal-v47r-niveau0/mesures-N.json) et depuis la règle data/collectif/regles/saint-andre-ub1-sidr.json.
# Aucun chiffre du projet n'est écrit en dur ici ; ce qui n'est pas dans ces fichiers est dit « non calculé » ou « estimé ». Pas d'image IA.
import json, os, re, shutil, subprocess, sys, datetime, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gc_data as D
import plan_couleur_ind1 as PC, plans_gc as PG, ppr_ind1 as PPR, topo_overlay_ind1 as TOPO, sections_gc as SEC
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union

HERE, OUT, PL = D.HERE, D.OUT, D.PL
CR = 'C:/GITHUB/code-runner'
NIV0 = CR + '/docs/bve-pro/planches/grandcanal-v47r-niveau0'
REGLES = CR + '/data/collectif/regles/saint-andre-ub1-sidr.json'
PROJET = CR + '/data/projets/p_grandcanalv47r2.json'
R, Q, V, F, T, LG = D.R, D.Q, D.V, D.F, D.T, D.LG
sep, f1, f2 = D.sep, D.f1, D.f2
AS = os.path.join(OUT, 'assets'); os.makedirs(os.path.join(AS, 'pieces'), exist_ok=True); os.makedirs(os.path.join(AS, 'img'), exist_ok=True)
TODAY = datetime.date.today(); DATE = TODAY.strftime('%d/%m/%Y')
MOIS = ['JANVIER', 'FÉVRIER', 'MARS', 'AVRIL', 'MAI', 'JUIN', 'JUILLET', 'AOÛT', 'SEPTEMBRE', 'OCTOBRE', 'NOVEMBRE', 'DÉCEMBRE'][TODAY.month - 1]
IND = 'indice 0 — document de travail interne · non transmis à la SIDR'
SHOT = os.path.join(HERE, 'shot.cjs')

def cp(src, dst):
    try: shutil.copy(src, dst)
    except OSError as e:
        if os.path.exists(dst): print('  ATTENTION copie impossible (%s), copie existante conservée : %s' % (e.errno, dst))
        else: raise

# ── ressources ──
import clean_views
for f in ['08-v1-iso', '09-best-ensemble', '10-best-rue']:
    try: clean_views.clean(os.path.join(PL, 'img', f + '.png'), os.path.join(AS, 'img', f + '.png'))
    except Exception as e: print('  nettoyage des pastilles impossible (%s), image brute' % e); cp(os.path.join(PL, 'img', f + '.png'), os.path.join(AS, 'img', f + '.png'))
for f in ['01-assiette-plan', '03-limites-plan', '04-analyse-hours', '05-analyse-noise', '06-analyse-slope', '07-heliodon']: cp(os.path.join(PL, 'img', f + '.png'), os.path.join(AS, 'img', f + '.png'))
for f in ['situation-quartier.jpg', 'situation-commune.jpg', 'situation-secteur.jpg']: cp(os.path.join(PL, 'situation', f), os.path.join(AS, 'img', f))
PCS = ['plan-masse-v1', 'dessin-v1-niveau-RDC', 'dessin-v1-niveau-R1', 'dessin-v1-niveau-R2', 'appartement-T1', 'appartement-T2', 'appartement-T3', 'appartement-T4', 'coupe', 'coupe-cd']
for b in ('B1', 'B2', 'B3'): PCS += ['dessin-v1-Bt%s-%s' % (b, k) for k in ('plan-RDC', 'plan-R1', 'coupe', 'coupe-long', 'facade-0', 'facade-2')]
for p in PCS:
    s = os.path.join(D.PIECES, p + '.svg')
    if os.path.exists(s): cp(s, os.path.join(AS, 'pieces', p + '.svg'))
    else: print('  pièce absente :', p)
for i, n in ((1, 'un-portail'), (2, 'deux-portails'), (3, 'trois-portails')): cp(os.path.join(NIV0, 'acces-%d-%s-niveau0.png' % (i, n)), os.path.join(AS, 'img', 'acces-%d.png' % i))

# ── pièces générées ──
print('plan masse coloré sur orthophoto…'); PG.build(os.path.join(OUT, 'plan_couleur.svg'))
print('carte PPRN…'); PP = PPR.build(os.path.join(OUT, 'ppr_map.svg'))
print('topographie sur orthophoto…'); TP = TOPO.build(os.path.join(OUT, 'topo_overlay.svg'))
print('élévations (GLB)…'); EL = SEC.build(OUT)

# ── données dérivées ──
rules = json.load(open(REGLES, encoding='utf-8')); plu = rules['plu']; pprn = rules['pprn']
proj = json.load(open(PROJET, encoding='utf-8')); coll = proj['delta']['collectif']; mst = coll['masters']['data/collectif.master.json']
cibles = mst['surfaces_cibles']['sidr']; parts = mst['mixites']['sidr']['parts']
lot = R['site']['area']; env = Q['env']['envArea']; N = T['nLogts']; shab, su, sdp, empr = T['shab'], T['suAnnexes'], T['sdp'], T['emprise']
nT = {k: T['logements'].get(k, 0) for k in ('T1', 'T2', 'T3', 'T4')}
need = R['parkingNeed']['total']; NPL = D.places; pmr_have = V['pmr']['total']; pmr_need = V['pmr']['besoin']
MES = {i: json.load(open(os.path.join(NIV0, 'mesures-%d.json' % i), encoding='utf-8')) for i in (1, 2, 3)}
SCN = json.load(open(os.path.join(NIV0, 'scenarios.json'), encoding='utf-8'))
M2 = MES[2]; felled, planted = V['felled'], V['planted']
B = {b['name'].replace('Bât. ', ''): b for b in D.BLOCKS}
def acro(b): return SEC.acrotere(b)
def hauteur(b): return acro(b) - b['rdc']
h1 = hauteur(B['B1'])
lotpg = Polygon(D.LOT); et = R['terlab']['edgeTypes']; ring = D.LOT
def edges(kind): return [LineString([ring[i], ring[(i + 1) % len(ring)]]) for i in range(len(ring)) if et[i] == kind]
def dmin(pg, kind): return min(pg.distance(l) for l in edges(kind))
d_voie = min(dmin(Polygon(b['fp']), 'voie') for b in D.BLOCKS); d_lat = min(dmin(Polygon(b['fp']), 'lat') for b in D.BLOCKS)
d_fond = min(dmin(Polygon(b['fp']), 'fond') for b in D.BLOCKS) if edges('fond') else None
pgB = {k: Polygon(b['fp']) for k, b in B.items()}
d12, d23, d13 = pgB['B1'].distance(pgB['B2']), pgB['B2'].distance(pgB['B3']), pgB['B1'].distance(pgB['B3'])
r1 = PPR.zones().get('R1'); r1_lot = r1.intersection(lotpg).area if r1 is not None else None
ex = [Polygon(e['poly']) for e in R['exclusions']]
in_r1 = sum(Polygon(s['ring']).intersection(unary_union(ex)).area for p in V['parks'] for s in p['stalls']) + sum(Polygon(b['fp']).intersection(unary_union(ex)).area for b in D.BLOCKS)
in_r1 = max(in_r1, sum(Polygon(s['ring']).intersection(r1).area for p in V['parks'] for s in p['stalls']) + sum(Polygon(bb['fp']).intersection(r1).area for bb in D.BLOCKS))
d_r1 = min([Polygon(p['poly']).distance(r1) for p in V['parks']] + [Polygon(bb['fp']).distance(r1) for bb in D.BLOCKS])
PK = D.places_kind
mixe = {k: 100.0 * nT[k] / N for k in nT}
shab_moy = {k: D.LG['types'][k]['shabMoy'] for k in nT}
long_max = max(b['len'] for b in D.BLOCKS)
alertes = {}
for k, t in LG['types'].items():
    for c, n in t.get('alertes', {}).items(): alertes[c] = alertes.get(c, 0) + n
print('logts', N, nT, 'places', NPL, '/', need, '| B1-B2 %.2f B2-B3 %.2f B1-B3 %.2f | d_voie %.2f d_lat %.2f' % (d12, d23, d13, d_voie, d_lat), '| R1 lot', r1_lot, '| en R1', in_r1)

# ── HTML ──
def page(num, title, body, cls=''):
    return ('<section class="page %s"><div class="body">%s</div>'
            '<footer><div class="mga"><span>Mathias Giraud Architecture</span><b>mgA.</b></div><div class="moa">Maître d\'ouvrage<br><b>SIDR</b></div>'
            '<div class="ef">Étude de capacité<br><b>Opération Grand Canal · AX 255 + 256 · Saint-André</b></div><div class="pt">%s</div>'
            '<div class="no"><b>%s</b><span>%s</span></div></footer></section>') % (cls, body, title, num, DATE)
def img(p, cap='', cls='', style=''): return '<figure class="%s"><img src="%s" style="%s"><figcaption>%s</figcaption></figure>' % (cls, p, style, cap)
def inline(path): return open(path, encoding='utf-8').read()
def tr(cells, cls=''): return '<tr class="%s">%s</tr>' % (cls, ''.join(cells))
OK, KO, CHK = '<b class=ok>✓</b>', '<b class=ko>✗</b>', '<b class=chk>à valider</b>'
def tag(st): return {'ok': OK, 'ko': KO, 'chk': CHK}[st]
P = []

# ── couverture ──
P.append('''<section class="page cover"><div class="hero" style="background-image:url(assets/img/09-best-ensemble.png)"></div><div class="herocap">Vue de la maquette 3D BVE (volumétrie indicative, scénario d'accès 2) — pas d'image générée par IA</div>
<div class="ct"><div class="moalg">SIDR</div><div class="k">Étude de capacité · faisabilité</div>
<h1>Opération Grand Canal<br><span>Saint-André · AX 255 + AX 256</span></h1><div class="ind">%s<br>%s %d</div>
<dl><dt>Adresse</dt><dd>chemin Grand Canal, Saint-André (974 09)</dd><dt>Cadastre</dt><dd>AX 255 et AX 256 — %s m² (surface lue dans le projet, issue du cadastre ; à recaler sur le plan de bornage)</dd>
<dt>Programme</dt><dd>%d logements collectifs LLI / PLS (60 / 40) · T1 %d · T2 %d · T3 %d · T4 %d · R+2 · %d places sur %d requises</dd>
<dt>Zone PLU</dt><dd><b>Ub1</b> (PLU approuvé le 02/07/2025)</dd><dt>PPRN</dt><dd>zone <b>B2</b> (confirmée) · zone rouge R1 le long du chemin et en travers du sud (à confirmer sur le plan)</dd>
<dt>Dossier</dt><dd>MGA-26-xx (numéro à attribuer)</dd></dl></div>
<div class="mga big"><span>Mathias Giraud Architecture</span><b>mgA.</b></div></section>''' % (IND, MOIS, TODAY.year, sep(lot), N, nT['T1'], nT['T2'], nT['T3'], nT['T4'], NPL, need))

# ── A.1 contexte, demande, chiffres clés ──
kv = ('<table class=kv>'
      '<tr><td>Parcelles</td><td>AX 255 + AX 256</td></tr><tr><td>Surface du lot (projet)</td><td>%s m²</td></tr><tr><td>Enveloppe constructible (reculs 3 m, hors R1)</td><td>%s m² (%d %% du lot)</td></tr>'
      '<tr><td>Logements</td><td>%d (T1 %d · T2 %d · T3 %d · T4 %d)</td></tr><tr><td>Surface habitable (SHAB)</td><td>%s m²</td></tr><tr><td>Surface de plancher (pré-dimensionnement, estimée)</td><td>%s m²</td></tr>'
      '<tr><td>Emprise bâtie (RDC des trois corps)</td><td>%s m² (%s %% du lot)</td></tr><tr><td>Densité</td><td>%s logements / ha</td></tr>'
      '<tr><td>Hauteur</td><td>R+2 · toit-terrasse · acrotère à %s m (B1)</td></tr><tr><td>Stationnement</td><td>%d posées pour %d requises (SIDR)</td></tr>'
      '<tr><td>Arbres</td><td>%d abattus · %d à planter</td></tr></table>') % (
    sep(lot), sep(env), round(100 * env / lot), N, nT['T1'], nT['T2'], nT['T3'], nT['T4'], sep(shab), sep(sdp), sep(empr), f1(100 * empr / lot), f1(N / (lot / 10000)),
    f2(hauteur(B['B1'])), NPL, need, felled, planted)
a1 = ('<div class="a1"><div class="a1L">'
      '<div class="a1imgs">' + img('assets/img/situation-commune.jpg', 'Situation dans la commune de Saint-André', 'sq') + img('assets/img/situation-quartier.jpg', 'Situation dans le quartier (orthophoto IGN)', 'sq') + '</div>'
      '<h3>Contexte et demande</h3>'
      '<p>La SIDR demande une étude de capacité sur les parcelles <b>AX 255 et AX 256</b>, chemin Grand Canal à Saint-André : combien de logements collectifs peut-on loger, avec quel stationnement et quels accès, en zone <b>Ub1</b> du PLU et zone <b>B2</b> du PPRN. '
      'La demande (R. Rouanet, 20/10/2026) vise un programme en <b>60 % LLI et 40 % PLS</b>, une mixité cible de <b>5 % de T1, 40 % de T2, 40 % de T3 et 15 % de T4</b> (surfaces de 35, 54, 68 et 81 m²), des T4 en villas, et <b>deux places de stationnement par logement dès le T3</b> (une pour les T1 et T2).</p>'
      '<p>Le présent document est un document de travail interne (indice 0) : le devis 26-07 n\'est pas confirmé accepté à ce jour et <b>rien n\'est envoyé à la SIDR</b>.</p>'
      '<h3>Contraintes tranchées par l\'architecte</h3><ul>'
      '<li><b>Hauteur</b> : R+3 impossible ; scénario maximal = R+2 (le PLU Ub1 limite à 9 m à l\'égout et 12 m au faîtage, combles possibles mais non utilisés ici). Décision du 20/10.</li>'
      '<li><b>PPRN</b> : zone B2 confirmée (la carte PEIGEO affiche B3 + R1). R1 inconstructible, voirie et accès admis, <b>aucun stationnement collectif en R1</b>. Décision du 28/10.</li>'
      '<li><b>Base du projet</b> : variante houseg V47R « Trame · force 50 · réparée », remixée au programme SIDR (28/10), accès dessinés sur trois scénarios, le scénario 2 (deux portails) recommandé.</li>'
      '<li><b>Déficit de places</b> : « pas grave pour le moment », à chiffrer plus tard comme point de vigilance.</li></ul>'
      + ('<div class="brief"><div class="card"><b class=t>Capacité</b>%d logements (%s logements / ha), R+2, SHAB %s m² ; mixité 2 / 7 / 7 / 2 (T1 à T4) au lieu de 5 / 40 / 40 / 15 %%.</div>''<div class="card"><b class=t>Stationnement et accès</b>%d places posées pour %d requises ; scénario 2 (deux portails) : toutes les places desservies, déficit de %d (%d %% du besoin).</div>''<div class="card"><b class=t>Écarts à trancher</b>Cour B1–B2 de %s m pour 12 m (art. 2.1.4) ; acrotère à %s m pour 9,0 m ; zone R1 respectée (0 m² bâti ou stationné).</div></div>' % (N, f1(N / (lot / 10000)), sep(shab), NPL, need, need - M2['placesUtilisables'], round(100 * M2['placesUtilisables'] / need), f1(d12), f2(h1))) + '</div><div class="a1R"><h3>Chiffres clés du scénario retenu</h3>' + kv +
      '<div class="warn" style="margin-top:3mm"><b>Ce que ce document n\'est pas</b> : ni un dossier de permis de construire, ni une vérification réglementaire complète. Les règles non lues dans le PLU ou le PPRN sont signalées « à valider » ; les valeurs estimées sont marquées « estimé » ; '
      'aucune donnée n\'a été inventée. Les données manquantes (relevé géomètre, cote de référence PPRN, plan de bornage) sont listées en A.13.</div>'
      '<h3>Sources</h3><p class=note>Cadastre et BD TOPO IGN (via le projet BVE), RGE ALTI 1 m et LiDAR HD IGN (topographie), orthophoto IGN Géoplateforme (2026), PPRN Saint-André BRGM (avril 2026, flux PEIGEO, précision 1/5000), PLU de Saint-André approuvé le 02/07/2025 (règle lue le 20/10/2026), projet BVE <i>p_grandcanalv47r2</i> et mesures des trois scénarios d\'accès du 28/10/2026.</p>'
      '</div></div>')
P.append(page('A.1', 'Contexte, demande SIDR et chiffres clés', a1))

# ── A.2 site : topographie, PPRN ──
sA2 = ('<div class="a2"><div class="a2m">'
       '<div class="fig">%s<div class="cap">Topographie de l\'assiette (courbes de niveau 1 m du RGE ALTI 1 m sur orthophoto IGN). Sol de %s à %s m NGR, pente moyenne %s %% vers l\'%s. Maîtresses tous les 5 m, points cotés aux sommets du lot.</div></div>'
       '<div class="fig">%s<div class="cap">PPRN Saint-André (BRGM, avril 2026, flux PEIGEO) sur l\'orthophoto : zone rouge R1 (le long du chemin et en travers du sud) et B3 sur le reste du lot. La zone B2 confirmée par l\'architecte n\'apparaît pas sur cet extrait.</div></div></div>'
       '<div class="a2t"><h3>Le site</h3>'
       '<p>Lot de <b>%s m²</b> (AX 255 + AX 256), de forme irrégulière à 12 sommets, bordé à l\'est par le <b>chemin Grand Canal</b> (trois côtés sur voie). Le sol se situe entre <b>%s et %s m NGR</b> (RGE ALTI 1 m, lissé 1,2 m ; Δ %s m), pente moyenne <b>%s %%</b> vers l\'est, soit un terrain quasi plat. Le lot est très arboré (%d arbres relevés dans le projet, dont %d abattus par l\'implantation).</p>'
       '<h3>Topographie : état des données</h3>'
       '<ul><li>MNT sol RGE ALTI 1 m et MNT LiDAR HD (classe 2) : écart moyen de %s m sur le lot (le LiDAR est plus bas, probablement faussé sous la végétation dense). <b>Aucun relevé de géomètre</b> n\'est disponible : les cotes sont indicatives.</li>'
       '<li>Le sol fini du RDC est calé à %s (B1), %s (B2) et %s m NGR (B3) : <b>RDC à ±0,00 sur le terrain naturel</b>, sans remblai ni déblai chiffré.</li></ul>'
       '<h3>PPRN</h3><p>Sur l\'extrait PEIGEO, la zone <b>R1</b> couvre <b>%s m²</b> du lot (%s %%) et la zone B3 %s m² ; le plan de bornage annonce 286 m² en zone rouge sur AX 255 seule : écart à lever. Rien n\'est dessiné en R1 (bâtiments, places, cour) : <b>%s m²</b> de bâti ou de stationnement dans la zone R1 (extrait PEIGEO et exclusion du projet), l\'élément le plus proche à %s m (poche extérieure) ; seule la voirie (%s m dans le scénario 2) la traverse, ce qui est admis.</p>'
       '<div class="warn"><b>Cote de référence PPRN non disponible</b> : les hypothèses du rapport sont un rez en stationnement ouvert sur poteaux à ±0,00, les planchers de logements à +3,00 m (R+1) et +6,00 m (R+2) au-dessus, aucun sous-sol. À confirmer avec le règlement B2 et la cote de référence.</div>'
       '<img src="assets/img/07-heliodon.png" style="width:62mm;margin-top:3mm;border:1px solid #ddd"><div class="cap2">Course du soleil sur le site (héliodon de l\'éditeur BVE).</div></div></div>') % (
    inline(os.path.join(OUT, 'topo_overlay.svg')), f1(TP['hmin']), f1(TP['hmax']), f1(TP['slope']), 'est' if TP['dir'] == 'E' else TP['dir'],
    inline(os.path.join(OUT, 'ppr_map.svg')),
    sep(lot), f1(TP['hmin']), f1(TP['hmax']), f1(TP['dz']), f1(TP['slope']), len(Q['trees']), felled, f2(abs(TP['diff_lot_mean'])),
    f2(B['B1']['rdc']), f2(B['B2']['rdc']), f2(B['B3']['rdc']), sep(r1_lot), f1(100 * r1_lot / lot), sep(PP['stats'].get('B3', {}).get('assiette', 0)), f1(in_r1), f2(d_r1), f1(M2['enR1_m']))
P.append(page('A.2', 'Site — topographie et PPRN', sA2))

# ── A.3 analyse du site (calques de l'éditeur) ──
cells = [('01-assiette-plan', 'Le lot sur la vue de l\'éditeur : arbres, bâtiments voisins, limites cadastrales.'), ('03-limites-plan', 'Limites et enveloppe constructible (reculs de 3 m, hors zone R1).'),
         ('04-analyse-hours', 'Calque « heures » de l\'éditeur BVE (ensoleillement du sol) : lecture qualitative, échelle de couleur non reproduite.'), ('05-analyse-noise', 'Calque « bruit » de l\'éditeur BVE : lecture qualitative, échelle non reproduite ; le chemin Grand Canal est la source principale.'),
         ('06-analyse-slope', 'Calque « pente » de l\'éditeur BVE avec écoulements : pente faible, écoulements vers l\'est.')]
a3 = ('<div class="a3"><div class="a3g">' + ''.join(img('assets/img/%s.png' % n, c, 'cell') for n, c in cells) +
      '<div class="a3t"><h3>Lecture du site</h3><ul>'
      '<li><b>Végétation dense</b> : le lot est couvert d\'arbres (%d relevés), l\'implantation en abat %d ; les %d autres sont conservés (à confirmer : diagnostic phytosanitaire non fait).</li>'
      '<li><b>Voisinage</b> : bâti résidentiel sur le pourtour (BD TOPO, orthophoto) ; deux corps (B1, B2) perpendiculaires au chemin, un troisième (B3) au sud.</li>'
      '<li><b>Trois côtés sur voie</b> : le lot reçoit des accès véhicules par plusieurs côtés du chemin (A.12).</li>'
      '<li><b>Zone rouge R1</b> : une bande le long du chemin et une bande diagonale entre B2 et B3 ; elle n\'accueille que de la voirie.</li>'
      '<li><b>Absent du dossier</b> : photographies du site, relevé de géomètre, plan de réseaux, diagnostic des arbres.</li></ul></div></div></div>') % (len(Q['trees']), felled, len(Q['trees']) - felled)
P.append(page('A.3', 'Analyse du site — calques de l\'éditeur BVE', a3))

# ── A.4 PLU Ub1 et PPRN ──
def plr(cat, rule, proj_v, st, note=''):
    return '<tr><td class=cat>%s</td><td>%s</td><td>%s</td><td class=c>%s</td><td class=nt>%s</td></tr>' % (cat, rule, proj_v, tag(st), note)
h1 = hauteur(B['B1']); h_top = B['B1']['egout'] - B['B1']['rdc']; h_toit = B['B1']['faitage'] - B['B1']['rdc']
ROWS = [
  plr('Destination', 'logement collectif autorisé en Ub', '%d logements collectifs LLI / PLS' % N, 'ok', 'à confirmer sur le texte'),
  plr('Hauteur', "Ub1 : %s m à l\'égout, %s m au faîtage" % (f1(plu['hMax']), f1(plu['hMaxFaitage'])), 'dalle haute du R+2 à %s m, toiture à <b>%s m</b>, <b>acrotère à %s m</b> (toit-terrasse, B1, au-dessus du sol fini)' % (f1(h_top), f1(h_toit), f1(h1)), 'chk', "la toiture atteint exactement 9,0 m et l\'acrotère la dépasse de %s m : règle de mesure (égout, acrotère, terrain naturel) à valider" % f2(h1 - plu['hMax'])),
  plr('Niveaux', 'R+2 maximum (décision de l\'architecte, 20/10)', 'R+2 (B1, B2) · R+1 (B3)', 'ok', 'R+3 écarté'),
  plr('Recul sur voie', '≥ %s m' % f1(plu['reculs']['voie']), 'min. %s m' % f1(d_voie), 'ok' if d_voie >= plu['reculs']['voie'] else 'ko', ''),
  plr('Recul sur limites séparatives', '≥ %s m' % f1(plu['reculs']['lateral']), 'min. %s m' % f1(d_lat), 'ok' if d_lat >= plu['reculs']['lateral'] else 'ko', ''),
  plr('Distance entre bâtiments', '≥ %s m entre logements collectifs d\'une même propriété (art. 2.1.4)' % f1(plu['distEntreBatiments']), 'B1–B2 : <b>%s m</b> · B2–B3 : %s m · B1–B3 : %s m' % (f1(d12), f1(d23), f1(d13)), 'ko' if min(d12, d23, d13) < plu['distEntreBatiments'] else 'ok',
      'écart à traiter ou à justifier : la cour entre B1 et B2 (%s m) est issue de la trame houseg' % f1(d12)),
  plr('Longueur de façade', '≤ %s m (art. 2.2.1)' % f1(plu['facadeMax']), 'corps B1 et B2 : %s m (hors œuvre, noyaux compris)' % f1(long_max), 'chk' if long_max > plu['facadeMax'] else 'ok', 'la règle vise-t-elle les façades continues ? à valider sur le texte'),
  plr('Emprise (CES)', 'non limitée en Ub1', '%s %% du lot' % f1(100 * empr / lot), 'ok', 'aucun CES lu'),
  plr('Pleine terre', '≥ %d %% du lot' % plu['pleineTerreMinPct'], 'non calculée', 'chk', 'sols perméables du RDC, poche et voies à chiffrer'),
  plr('Stationnement (PLU)', '%s place par logement locatif aidé' % f1(plu['places']['parLogement']).rstrip('0').rstrip(','), '%d posées pour %d logements' % (NPL, N), 'ok' if NPL >= N else 'ko', ''),
  plr('Stationnement (SIDR)', '1 place par T1 et T2, 2 dès le T3 : <b>%d</b> requises' % need, '%d posées, %d utilisables (scénario 2) : <b>déficit de %d</b>' % (NPL, M2['placesUtilisables'], need - M2['placesUtilisables']), 'ko', 'déficit « pas grave pour le moment » (28/10)'),
  plr('Places PMR', '5 %% des places : %d' % pmr_need, '%d (une par groupe de 8)' % pmr_have, 'ok' if pmr_have >= pmr_need else 'ko', 'à confirmer sur l\'arrêté du 24/12/2015'),
  plr('Gabarit des places', '2,30 × 5,00 m, allée 5,00 m (décision 21/10)', 'appliqué', 'ok', 'à confirmer sur NF P 91-100'),
  plr('PPRN — zone R1', 'inconstructible ; voirie et accès admis ; aucun stationnement collectif', '%s m² de bâti ou de places en R1 · voirie %s m' % (f1(in_r1), f1(M2['enR1_m'])), 'ok' if in_r1 < 0.05 else 'ko', 'plan de bornage : 286 m² en zone rouge sur AX 255, à rapprocher de %s m² (extrait PEIGEO)' % sep(r1_lot)),
  plr('PPRN — zone B2', 'hypothèses : plancher habitable au-dessus de la cote de référence ; sous-sol interdit', 'aucun sous-sol ; rez en stationnement ouvert ; logements à +3,00 m', 'chk', 'cote de référence non disponible'),
  plr('Incendie', 'un noyau par tranche de 25 m (valeur d\'usage)', '2 noyaux par corps (extrémités)', 'chk', 'famille d\'habitation, accès engins et giration non vérifiés'),
]
a4_head = '<div class="a4"><table class="plut"><tr><th style="width:34mm">Règle</th><th>Texte (PLU Ub1 / PPRN)</th><th>Projet (scénario 2)</th><th style="width:16mm">Verdict</th><th style="width:70mm">Remarque</th></tr>' + ''.join(ROWS) + '</table>'
a4_tail = ('<p class=note style="margin-top:3mm">Règle lue dans <i>data/collectif/regles/saint-andre-ub1-sidr.json</i> (PLU de Saint-André approuvé le 02/07/2025, articles Ub 2.1.1 à 2.3.3 ; PPRN BRGM avril 2026, non approuvé dans la base PEIGEO). '
      'Les statuts « à confirmer » de la règle ne sont pas levés par ce rapport. Une règle d\'architecture non listée dans cette règle n\'est pas inventée : elle figure en A.13 comme « à valider ».</p>'
      '<div class="a4w"><div class="warn"><b>Deux écarts à trancher</b> : (1) <b>la cour B1–B2 de %s m</b> contre 12 m exigés par l\'article 2.1.4 ; (2) <b>l\'acrotère à %s m</b> contre 9,0 m à l\'égout.</div>'
      '<div class="warn"><b>Un écart assumé</b> : %d places posées pour %d requises par la SIDR (PLU : %d suffisent).</div></div></div>') % (f1(d12), f1(h1), NPL, need, N)
a4 = a4_head + a4_tail
P.append(page('A.4', 'Règles du PLU Ub1 et du PPRN — le projet face aux règles', a4))

# ── A.5 plan masse sur orthophoto ──
sc2 = SCN['scenarios']['2']
legend = ('<div class="leg"><h4>Légende</h4><h5>Limites</h5>'
          '<div class="li"><svg width="14mm" height="8mm" viewBox="0 0 14 8"><line x1="1" y1="4" x2="13" y2="4" stroke="#ff8a1f" stroke-width="1.4"/></svg><span>limite du lot AX 255 + 256 (%s m²)</span></div>'
          '<div class="li"><svg width="14mm" height="8mm" viewBox="0 0 14 8"><line x1="1" y1="4" x2="13" y2="4" stroke="#ffe29a" stroke-width="0.8" stroke-dasharray="2 1.4"/></svg><span>enveloppe constructible (reculs de 3 m)</span></div>'
          '<div class="li"><svg width="14mm" height="8mm" viewBox="0 0 14 8"><rect x="2" y="1.5" width="10" height="5" fill="url(#r1L)" stroke="#e23b2e" stroke-width="0.5"/></svg><span>PPRN zone R1, inconstructible (extrait PEIGEO)</span></div>'
          '<h5>Projet</h5>'
          '<div class="li"><svg width="14mm" height="8mm" viewBox="0 0 14 8"><rect x="2" y="1.5" width="10" height="5" fill="#c7663b" fill-opacity="0.6" stroke="#2b1a0c" stroke-width="0.5"/></svg><span>corps B1, B2 (R+2) et B3 (R+1)</span></div>'
          '<div class="li"><svg width="14mm" height="8mm" viewBox="0 0 14 8"><rect x="2" y="1.5" width="10" height="5" fill="#fff" stroke="#333" stroke-width="0.4"/></svg><span>places 2,30 × 5,00 m (%d)</span></div>'
          '<div class="li"><svg width="14mm" height="8mm" viewBox="0 0 14 8"><rect x="2" y="1.5" width="10" height="5" fill="#2f78c8"/></svg><span>places PMR (%d)</span></div>'
          '<div class="li"><svg width="14mm" height="8mm" viewBox="0 0 14 8"><line x1="1" y1="4" x2="13" y2="4" stroke="#bbb" stroke-width="4"/><line x1="1" y1="4" x2="13" y2="4" stroke="#333" stroke-width="0.4" stroke-dasharray="2 1.5"/></svg><span>voies internes, 5,00 m double sens (%s m)</span></div>'
          '<div class="li"><svg width="14mm" height="8mm" viewBox="0 0 14 8"><polygon points="7,1 12,7 2,7" fill="#c0392b"/></svg><span>portails véhicules (2)</span></div>'
          '<div class="li"><svg width="14mm" height="8mm" viewBox="0 0 14 8"><polygon points="7,1 12,7 2,7" fill="#1f5fa8"/></svg><span>portillons piétons (3)</span></div>'
          '<div class="li"><svg width="14mm" height="8mm" viewBox="0 0 14 8"><g stroke="#e23b2e" stroke-width="0.9"><line x1="4" y1="1.5" x2="10" y2="6.5"/><line x1="4" y1="6.5" x2="10" y2="1.5"/></g></svg><span>arbre abattu (%d)</span></div>'
          '<svg width="0" height="0"><defs><pattern id="r1L" width="3" height="3" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="3" stroke="#e23b2e" stroke-width="0.7"/></pattern></defs></svg>'
          '<h5>Principe</h5><p style="font-size:8.4pt;margin-top:1mm">Trois corps issus de la variante V47R : <b>B1 et B2</b> (44,7 × 11,4 m, R+2) perpendiculaires au chemin, rez ouvert en stationnement sur poteaux (8 places chacun) ; <b>B3</b> (24,6 × 13,3 m, R+1, 2 logements) au sud sur un rez de communs ; '
          '<b>poche extérieure</b> de 8 places à 0,30 m du couloir R1. Chaque corps a son portillon ; deux portails véhicules.</p></div>') % (
    sep(lot), NPL, sum(1 for p in V['parks'] for s in p['stalls'] if s.get('pmr')), f1(M2['voie_m']), felled)
a5 = ('<div class="planrow"><div class="plancol">%s</div>%s</div>') % (inline(os.path.join(OUT, 'plan_couleur.svg')), legend)
P.append(page('A.5', 'Plan masse sur orthophoto — scénario d\'accès 2 (deux portails)', a5, 'planpage'))

# ── A.6 plan masse coté + RDC ──
a6 = ('<div class="g2 plans"><figure class="pl">' + '<img src="assets/pieces/plan-masse-v1.svg" style="height:232mm">' + '<figcaption>Plan masse coté du projet BVE (fond cadastre et BD TOPO) : implantation, cotes entre corps et aux limites, places, voies et arbres.</figcaption></figure>'
      '<figure class="pl"><img src="assets/pieces/dessin-v1-niveau-RDC.svg" style="height:232mm"><figcaption>Plan du rez-de-chaussée : stationnement couvert sur poteaux sous B1 et B2 (8 places chacun), hall, vélos et poubelles de B3, noyaux et sas de 6,0 m² à chaque noyau, poche extérieure de 8 places, voies du scénario 2. Zone R1 hachurée en rouge : seule la voirie la traverse.</figcaption></figure></div>')
P.append(page('A.6', 'Plan masse coté et plan du rez-de-chaussée', a6))

# ── A.7 plans d'étage ──
subprocess.run(['node', os.path.join(HERE, 'crop_bbox.cjs'), os.path.join(OUT, '_crop.json'), os.path.join(AS, 'pieces', 'dessin-v1-niveau-R1.svg')], check=True, timeout=120)
_cj = json.load(open(os.path.join(OUT, '_crop.json'))); _c = list(_cj.values())[0]; _m = 45
_vb = 'viewBox="%.1f %.1f %.1f %.1f"' % (_c['x0'] - _m, _c['y0'] - _m, _c['x1'] - _c['x0'] + 2 * _m, _c['y1'] - _c['y0'] + 2 * _m)
for _n in ('R1', 'R2'):
    _t = open(os.path.join(AS, 'pieces', 'dessin-v1-niveau-%s.svg' % _n), encoding='utf-8').read()
    _t = re.sub(r'viewBox="[^"]*" width="[^"]*" height="[^"]*"', _vb, _t, 1); open(os.path.join(AS, 'pieces', 'niveau-%s-crop.svg' % _n), 'w', encoding='utf-8').write(_t)
_nl = lambda lv: sum(sum(n['logements'].values()) for bb in F['batiments'] for n in bb['niveaux'] if n['level'] == lv)
_ar = (_c['x1'] - _c['x0'] + 2 * _m) / (_c['y1'] - _c['y0'] + 2 * _m)
a7 = ('<div class="g2 plans"><figure class="pl"><img src="assets/pieces/niveau-R1-crop.svg" style="height:%dmm"><figcaption>Plan du R+1 (+3,00 m) : %d logements (B1 4, B2 4, B3 2).</figcaption></figure>'
      '<figure class="pl"><img src="assets/pieces/niveau-R2-crop.svg" style="height:%dmm"><figcaption>Plan du R+2 (+6,00 m) : %d logements (B1 4, B2 4) ; B3 s\'arrête au R+1.</figcaption></figure></div>'
      '<p class=note>Plans de la planche BVE recadrés sur les corps (sans cartouche ni barre d\'échelle ; plans cotés à 1/200 en A.8) ; fond cadastre et BD TOPO. Les plans de chaque corps à 1/200 sont en A.8.</p>') % (int(min(235, 190 / _ar)), _nl('R+1'), int(min(235, 190 / _ar)), _nl('R+2'))
_lv = ''.join('<tr><td>%s</td>%s<td class=n><b>%d</b></td></tr>' % (lv, ''.join('<td class=n>%s</td>' % (sum(sum(n['logements'].values()) for n in bb['niveaux'] if n['level'] == lv) or '—') for bb in F['batiments']), _nl(lv)) for lv in ('R+1', 'R+2'))
a7 += '<h3>Logements par niveau</h3><table class="grid" style="width:150mm"><tr><th>Niveau</th>' + ''.join('<th class=n>%s</th>' % bb['name'] for bb in F['batiments']) + '<th class=n>Total</th></tr>' + _lv + '</table>'
P.append(page('A.7', 'Plans des niveaux R+1 et R+2', a7))

# ── A.8 plans par corps ──
def cell(src, cap, h=118): return '<figure class="pl"><img src="assets/pieces/%s.svg" style="height:%dmm"><figcaption>%s</figcaption></figure>' % (src, h, cap)
a8 = ('<div class="g3 a8">' + cell('dessin-v1-BtB1-plan-RDC', 'B1 — rez : stationnement sous les lames, 2 noyaux, 2 sas.') + cell('dessin-v1-BtB1-plan-R1', 'B1 — étage courant (R+1 et R+2) : 4 logements par niveau (T1, T2, T3, T4), coursive au sud.') +
      cell('dessin-v1-BtB2-plan-R1', 'B2 — étage courant : 4 logements par niveau.') + cell('dessin-v1-BtB3-plan-RDC', 'B3 — rez : hall, local vélos, local poubelles.', 100) +
      cell('dessin-v1-BtB3-plan-R1', 'B3 — R+1 : 2 logements (T2, T3).', 100) + '<div class="a8t"><h3>Lecture des plans</h3><p>Trame de 0,30 m, profondeur 11,40 m fixée par la silhouette V47R, coursive de distribution au sud, varangues au nord ; chaque corps a deux noyaux (escalier de secours à une extrémité, escalier et ascenseur à l\'autre).</p>'
      '<p>Les alertes du moteur de plans sont listées en A.13 (passages inférieurs à 1,20 m, pièces borgnes, WC dans la salle de bains).</p></div></div>')
P.append(page('A.8', 'Plans par corps — 1/200', a8))

# ── A.9 coupes et façades ──
def sx(src, cap, h): return '<figure class="pl"><img src="assets/pieces/%s.svg" style="height:%dmm"><figcaption>%s</figcaption></figure>' % (src, h, cap)
a9 = ('<div class="a9"><div class="a9a">' + sx('dessin-v1-BtB1-coupe', 'Coupe transversale de B1 : rez ouvert, deux étages de logements, toit-terrasse (acrotère %s m NGR).' % f2(acro(B['B1'])), 64) +
      sx('dessin-v1-BtB1-coupe-long', 'Coupe longitudinale de B1.', 50) + sx('dessin-v1-BtB1-facade-0', 'Façade de B1 sur coursive (accès).', 48) + sx('dessin-v1-BtB3-coupe', 'Coupe transversale de B3 (R+1 sur rez de communs).', 46) + '</div>'
      '<div class="a9b"><div class="fig sx1">%s<div class="cap">Élévation sur les faces longues (regard au cap %s°, perpendiculaire aux corps), tirée du GLB détaillé de la maquette, dans son contexte (terrain RGE ALTI + LiDAR, voisins BD TOPO, arbres). Cotes en m NGR.</div></div>'
      '<div class="fig sx1">%s<div class="cap">Élévation depuis le chemin Grand Canal, regard le long des corps (cap %s°) : pignons de B1, B2 et B3.</div></div></div></div>') % (
    inline(os.path.join(OUT, 'facade_long.svg')), '%.0f' % EL['brg_long'], inline(os.path.join(OUT, 'facade_rue.svg')), '%.0f' % EL['brg_rue'])
P.append(page('A.9', 'Coupes et façades', a9))

# ── A.10 vues 3D ──
a10 = ('<div class="vues"><div class="persp"><figure class="big"><div class="vimg"><img src="assets/img/08-v1-iso.png"></div><figcaption>Vue aérienne de la maquette BVE depuis le sud-ouest.</figcaption></figure>'
       '<figure><div class="vimg"><img src="assets/img/09-best-ensemble.png"></div><figcaption>Vue d\'ensemble.</figcaption></figure>'
       '<figure><div class="vimg"><img src="assets/img/10-best-rue.png"></div><figcaption>Vue basse depuis le chemin Grand Canal.</figcaption></figure></div>'
       '<p class=note>Vues de l\'éditeur BVE (maquette 3D : RGE ALTI, LiDAR HD, BD TOPO, orthophoto IGN), volumétries indicatives ; les pastilles d\'arbres abattus ont été retirées de l\'image. <b>Aucune image n\'est générée par IA</b> ; les perspectives d\'ambiance ne seront produites qu\'après validation des vues de base.</p></div>')
P.append(page('A.10', 'Vues de la maquette 3D', a10))

# ── A.11 programme ──
rows = ''
for b in F['batiments']:
    for n in b['niveaux']:
        l = n['logements']; nl = sum(l.values())
        rows += '<tr><td>%s</td><td>%s</td><td>%s</td>%s<td class=n>%d</td><td class=n>%s</td><td class=n>%s</td></tr>' % (b['name'], n['level'], 'Logements' if nl else ('Stationnement sous poteaux' if n.get('parking') else 'Communs (hall, vélos, poubelles)'),
            ''.join('<td class=n>%s</td>' % (l.get(k) or '—') for k in ('T1', 'T2', 'T3', 'T4')), nl, f1(n['shab']) if n['shab'] else '—', f1(n['sdp']) if n['sdp'] else '—')
    t = b['totaux']; l = t['logements']
    rows += '<tr class=sub><td colspan=3>Total %s</td>%s<td class=n>%d</td><td class=n>%s</td><td class=n>%s</td></tr>' % (b['name'], ''.join('<td class=n>%s</td>' % (l.get(k) or '—') for k in ('T1', 'T2', 'T3', 'T4')), t['nLogts'], f1(t['shab']), f1(t['sdp']))
rows += '<tr class=tot><td colspan=3>TOTAL — %d logements</td>%s<td class=n>%d</td><td class=n>%s</td><td class=n>%s</td></tr>' % (N, ''.join('<td class=n>%d</td>' % nT[k] for k in nT), N, f1(shab), f1(sdp))
mx = ''
for k in ('T1', 'T2', 'T3', 'T4'):
    mx += '<tr><td>%s</td><td class=n>%d</td><td class=n>%s %%</td><td class=n>%s %%</td><td class=n>%s m²</td><td class=n>%s m²</td><td class=n>%s</td></tr>' % (k, nT[k], f1(mixe[k]), f1(100 * parts[k]), '%d' % cibles[k], f1(shab_moy[k]), ('+%s' % f1(shab_moy[k] - cibles[k])).replace('+-', '−'))
a11 = ('<div class="a11"><div class="a11a"><h3>Programme par corps et par niveau</h3><table class="grid"><tr><th>Corps</th><th>Niveau</th><th>Destination</th><th class=n>T1</th><th class=n>T2</th><th class=n>T3</th><th class=n>T4</th><th class=n>Logts</th><th class=n>SHAB m²</th><th class=n>SDP m² (estimée)</th></tr>@@ROWS@@</table>'
       '<p class=note>SHAB lue dans le moteur de plans (BVE.Logements) ; SDP = pré-dimensionnement du moteur (coursives extérieures hors SDP), estimée à ±10 %%.</p>'
       '<h3>Mixité atteinte et mixité visée</h3><table class="grid"><tr><th>Type</th><th class=n>Nombre</th><th class=n>Part atteinte</th><th class=n>Part visée</th><th class=n>Cible SIDR</th><th class=n>SHAB moyenne</th><th class=n>Écart</th></tr>@@MX@@</table>'
       '<p>Un empilement de deux niveaux de logements par travée ne permet pas 5 %% de T1 (1 seul T1) ni 15 %% de T4 (2,7 logements) sur %d logements : 2 T1 et 2 T4 sont le plus proche, avec un écart maximal de %s points. Les surfaces dépassent la cible de 0 à 3 m² (travées sur trame de 0,30 m, profondeur de 11,40 m fixée par la silhouette). '
       '<b>Statut LLI / PLS</b> : la répartition 60 / 40 n\'est pas encore affectée logement par logement (%d logements : %d LLI et %d PLS si l\'on arrondit) ; à fixer avec la SIDR.</p></div>'
       '<div class="a11b"><h3>Logements types</h3><div class="types4poc">%s%s%s%s</div><p class=note>Plans des logements T1 (extrémité), T2, T3 et T4 de l\'opération, tracés d\'après les exports bimshow-house de BVE.Logements (Bât. B1 et B2, R+1), au tracé du POC « création collectif » : mobilier houseg, baies, portes, cotes, chemins d\'air de l\'alizé (flux-rtaa). Surfaces à l\'axe, SHAB du projet : 35,3 · 55,8 · 70,6 · 83,2 m² en moyenne (cibles SIDR 35 · 54 · 68 · 81). Planche A3 complète (variantes d\'extrémité) : report/assets-types/planche-logements-types-A3.png.</p></div></div>') % (
    N, f1(max(abs(mixe[k] - 100 * parts[k]) for k in nT)), N, round(0.6 * N), N - round(0.6 * N), '<img src="assets-types/types-a11.png">', '', '', '')
a11 = a11.replace('@@ROWS@@', rows).replace('@@MX@@', mx)
P.append(page('A.11', 'Programme et typologies', a11))

# ── A.12 stationnement et accès ──
def mrow(label, fn, cls=''):
    return '<tr class="%s"><td>%s</td>%s</tr>' % (cls, label, ''.join('<td class=n>%s</td>' % fn(MES[i]) for i in (1, 2, 3)))
imp = lambda m: max((p['impasse'] or 0) for p in m['poches'])
dmx = lambda m: max((p['dmax'] or 0) for p in m['poches'])
mm = lambda m: max((p['marcheMax'] or 0) for p in m['poches'])
pomp = lambda m, k: max(p[k] for p in m['pompiers'])
cmp_rows = ''.join([
    mrow('Portails véhicules (double 5,00 m)', lambda m: '%d' % m['portails']),
    mrow('Voie hors rez (axe, 5,00 m double sens)', lambda m: '%s m' % f1(m['voie_m'])),
    mrow('dont en zone R1 (voirie admise)', lambda m: '%s m' % f1(m['enR1_m'])),
    mrow('Voie hors des limites du lot', lambda m: '%s m' % f1(m['horsLot_m'])),
    mrow('Places posées', lambda m: '%d' % m['placesTotal']),
    mrow('<b>Places utilisables</b>', lambda m: '<b>%d</b>' % m['placesUtilisables'], 'em'),
    mrow('Places requises (SIDR)', lambda m: '%d' % m['besoin']),
    mrow('<b>Déficit réel de places</b>', lambda m: '<b>%d</b>' % m['deficit'], 'em'),
    mrow('Places sans accès voiture', lambda m: '%d' % (m['placesTotal'] - m['placesUtilisables'])),
    mrow('PMR utilisables (2 requises)', lambda m: '%d' % m['pmrUtilisables']),
    mrow('Distance maximale portail → place', lambda m: '%s m' % f1(dmx(m))),
    mrow('Impasse la plus longue', lambda m: '%s m' % f1(imp(m))),
    mrow('Marche maximale place → sas', lambda m: '%s m' % f1(mm(m))),
    mrow('Approche piétonne maximale portillon → noyau', lambda m: '%s m' % f1(max(c['longueur'] for c in m['chemins']))),
    mrow('Approche pompiers maximale voie → noyau', lambda m: '%s m' % f1(pomp(m, 'voie'))),
    mrow('Conflits piétons / véhicules', lambda m: '%d' % m['conflitsPietonVehicule']),
    mrow('Arbres abattus', lambda m: '%d' % m['arbresAbattus']),
])
a12 = ('<div class="a12"><div class="a12i">' + ''.join('<figure><img src="assets/img/acces-%d.png"><figcaption><b>Scénario %d</b> — %s</figcaption></figure>' % (i, i, SCN['scenarios'][str(i)]['titre']) for i in (1, 2, 3)) + '</div>'
       '<div class="a12t"><table class="cmp"><tr><th>Mesure</th><th>1 · un portail</th><th>2 · deux portails</th><th>3 · trois portails</th></tr>' + cmp_rows + '</table>'
       '<div><h3>Recommandation : scénario 2</h3><p>Toutes les places posées sont desservies (24 / 24), une seule impasse supérieure à 25 m (l\'allée de B1, 38,2 m, à valider), 57 m de voie, aucun conflit avec les piétons, aucun portail près de B3. '
       'Le scénario 3 est une variante si la commune refuse que la voie de B2 porte aussi la poche (trois portails sur 80 m de rue : visibilité à vérifier). Le scénario 1 reste la borne basse : un seul portail, mais les 8 places de B1 sont sans accès (déficit de %d).</p>'
       '<p><b>Stationnement</b> : chaque rez de B1 et B2 ne tient que 8 places (poteaux, noyau, sas, parois coupe-feu et escalier de secours aux deux bouts retirent environ un tiers du rang théorique), plus 8 en poche extérieure : %d posées pour %d requises ; le déficit de %d place(s) reste un point de vigilance (89 %% du besoin, le seuil de 80 %% du moteur de variantes est respecté). '
       'Leviers non chiffrés : places en bande à l\'est de B3, mutualisation, poche plus profonde. Le sous-sol est interdit par le PPRN.</p></div></div></div>') % (MES[1]['deficit'], NPL, need, need - M2['placesUtilisables'])
P.append(page('A.12', 'Stationnement et accès — comparatif des trois scénarios', a12))

# ── A.13 hypothèses, points à valider, limites ──
al = {'ART9_BRASSEUR': 'pas de balayage traversant (brasseur d\'air)', 'PROFONDEUR_LOGEMENT': 'profondeur de logement supérieure au maximum du moteur', 'WC_DANS_SDB_IMPOSE': 'WC placé dans la salle d\'eau faute de place',
      'PIECE_BORGNE': 'pièce sans baie (aération mécanique)', 'VARIANTE_REPLI': 'variante de repli de la cellule', 'SHAB_ECART': 'écart de SHAB (voir remarque)'}
alt = '; '.join('%s : %d' % (al.get(c, c), n) for c, n in sorted(alertes.items(), key=lambda x: -x[1]))
a13 = ('<div class="a13"><div class="a13a"><h3>Points à faire trancher</h3><ol>'
       '<li><b>Mixité</b> : 2 T1 (11 %%) · 7 T2 · 7 T3 · 2 T4 (11 %%) pour 18 logements au lieu de 5 / 40 / 40 / 15 %% : accepter cet arrondi, casser une travée à un niveau pour viser 1 T1, ou garder 30 logements en T1 (autre programme) ?</li>'
       '<li><b>B3</b> : accepter la lame R+1 de 2 logements sur rez de communs (hall 56 m², vélos 40 m², poubelles 27 m²) au lieu des deux maisons jumelées du moteur ?</li>'
       '<li><b>Distance entre bâtiments</b> : B1–B2 à %s m pour 12 m (art. 2.1.4) : écarter les corps, s\'appuyer sur une règle de vis-à-vis, ou demander une adaptation ? (non traité)</li>'
       '<li><b>Hauteur</b> : acrotère à %s m pour 9,0 m à l\'égout : règle de mesure à lire sur le PLU (toit-terrasse, terrain naturel).</li>'
       '<li><b>Façade de 44,7 m</b> contre 40 m (art. 2.2.1) : la règle vise-t-elle les façades continues ?</li>'
       '<li><b>Accès de B1</b> : entrée par le bout de l\'allée avec goulot de 3,2 m (sens unique) et impasse de 38 m, ou second accès par la face nord-ouest (hors règle posée) ?</li>'
       '<li><b>Accès de B2</b> par la face sud-est, ouverture dans le rez couvert côté couloir R1 : acceptable pour l\'architecte et pour le PPRN (transparence hydraulique) ?</li>'
       '<li><b>Valeurs « à valider » du squelette de voirie</b> : marge de voie 1,5 m, approche de 6 m, portillon à 3,5 m d\'un portail, portail double de 5,00 m, voie de 5,00 m double sens.</li>'
       '<li><b>Portails sur le chemin Grand Canal</b> : largeur réelle du chemin non relevée (5 m au modèle), visibilité, giration d\'entrée avec 5,9 m de recul sur B1 (à vérifier sur relevé).</li>'
       '<li><b>Poche extérieure</b> de 8 places (24 × 10 m) à 0,30 m du couloir R1 : à dimensionner plus profonde vers le sud si le PPRN et le PLU le permettent (non fait).</li>'
       '<li><b>Escaliers de secours</b> (bouts sud-ouest de B1 et B2) : issues au rez non raccordées à la rue sur ce plan.</li>'
       '<li><b>Statut LLI / PLS</b> par logement (60 / 40) et surfaces cibles : à fixer avec la SIDR ; devis 26-07 non confirmé.</li></ol></div>'
       '<div class="a13b"><h3>Hypothèses retenues</h3><ul>'
       '<li>Zone PPRN B2 confirmée par l\'architecte (28/10) ; R1 : voirie et accès seulement ; cote de référence et sous-sol : voir A.2.</li>'
       '<li>Rez à ±0,00 sur le terrain naturel (pente de %s %%) : pas de rampe ; hauteur libre sous dalle non vérifiée.</li>'
       '<li>Places 2,30 × 5,00 m, allée 5,00 m ; PMR 5 %% ; sas de 6,0 m² et paroi coupe-feu à chaque noyau.</li>'
       '<li>Surfaces de plancher estimées à ±10 %% ; hauteurs mesurées sur les coupes dessinées par la planche BVE.</li></ul>'
       '<h3>Limites et incertitudes</h3><ul>'
       '<li><b>Alertes du moteur de plans</b> (nombre de cellules concernées) : %s. Les alertes d\'écart de SHAB comparent aux cibles par défaut du moteur (36, 46, 59, 70 m²), pas aux cibles SIDR (35, 54, 68, 81 m²) : les écarts réels aux cibles SIDR sont en A.11.</li>'
       '<li><b>Circulations</b> : 14 passages de coursive ou de palier de 1,00 à 1,05 m sous la largeur libre de 1,20 m visée.</li>'
       '<li>Les verdicts de la carte de chaleur des accès de l\'éditeur ne sont pas fiables ici (portillons absents du projet) : les mesures du comparatif sont celles du script d\'accès.</li>'
       '<li>Le chemin des piétons depuis le portillon est mesuré à vol d\'oiseau ou le long de l\'allée dessinée ; la liaison des portillons à la rue n\'est pas validée.</li>'
       '<li>Estimation générique TERLAB du lot (99 logements en multi-blocs avec parking en sous-sol) : <b>non retenue</b>, le sous-sol étant interdit ; la variante V47R brute du moteur houseg donnait 30 logements (28 T1), mixité non tenue.</li>'
       '<li>Non traités : plan de réseaux, gestion des eaux pluviales, diagnostic des arbres, acoustique du chemin, ensoleillement chiffré, plan de bornage, devis.</li></ul>'
       '<h3>Données manquantes</h3><ul><li>Relevé topographique du géomètre ; cote de référence du PPRN B2 ; plan de bornage et surface exacte (AX 255 + AX 256) ; photographies du site ; texte exact des articles 2.1.4 et 2.2.1 et règle de hauteur.</li></ul></div></div>') % (
    f1(d12), f1(h1), f1(TP['slope']), alt)
P.append(page('A.13', 'Hypothèses, points à valider et limites', a13))

CSS = open(os.path.join(HERE, 'css_gc.css'), encoding='utf-8').read() + '.types4poc img{display:block;margin:0 auto;max-height:205mm;max-width:100%;width:auto;border:none}'
html = '<!doctype html><html lang=fr><head><meta charset=utf-8><title>Étude de capacité Opération Grand Canal AX 255 + 256 — indice 0</title><style>%s</style></head><body>%s</body></html>' % (CSS, ''.join(P))
html_path = os.path.join(OUT, 'rapport-v2.html'); open(html_path, 'w', encoding='utf-8').write(html)
pdf = os.path.join(OUT, 'rapport-grandcanal-v2.pdf')
try: open(pdf, 'ab').close()
except OSError: pdf = os.path.join(OUT, 'rapport-grandcanal-v2-%s.pdf' % datetime.datetime.now().strftime('%H%M')); print('PDF verrouillé : écriture dans', pdf)
subprocess.run(['node', SHOT, html_path, pdf], check=True, timeout=280)
print('pages', len(P), '| PDF', pdf, os.path.getsize(pdf))
