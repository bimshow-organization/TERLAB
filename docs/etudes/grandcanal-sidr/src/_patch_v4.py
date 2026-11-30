# Génère build_report_gc_v4.py à partir de build_report_gc_v3.py (jetable ; le v4 est ensuite autonome). Usage : python -I -X utf8 src/_patch_v4.py
import os, re
HERE = os.path.dirname(os.path.abspath(__file__)); BS = chr(92)
s = open(os.path.join(HERE, 'build_report_gc_v3.py'), encoding='utf-8').read()
def rep(a, b, count=1):
    global s
    if a not in s: raise SystemExit('introuvable : ' + a[:80])
    s = s.replace(a, b, count)
def block(start, end, new):
    global s
    i = s.index(start); j = s.index(end, i); s = s[:i] + new + s[j:]
Q = BS + "'"   # apostrophe échappée dans un littéral Python à guillemets simples

# ───────── en-tête paramétré ─────────
i = s.index("CR = 'C:/GITHUB/code-runner'"); j = s.index("import gc_data as D")
s = s[:i] + '''CR = 'C:/GITHUB/code-runner'
def arg(k, d=None):
    a = [x for x in sys.argv[1:] if x.startswith('--' + k + '=')]
    return a[0].split('=', 1)[1] if a else d
VER = arg('ver', 'v4')                                                    # nom de la version : report/<ver>/, rapport-grandcanal-<ver>.pdf
PL3 = arg('planche', CR + '/docs/bve-pro/planches/grandcanal-v47r-rapport3')   # planche complète du projet (pieces-projet : sonde/result.json, pcmi.json, pièces, maquette.json)
PROJET = arg('projet', CR + '/data/projets/p_grandcanalv47rap.json')            # projet BVE (ops, masters SIDR)
RDC7 = arg('mesures-dir', CR + '/docs/bve-pro/planches/grandcanal-v47r-rdc7')   # dossier des mesures d\\'accès et de l\\'image du plan de niveau 0
MESURES = arg('mesures', 'mesures-RDC2.json')                                   # fichier de mesures dans ce dossier
CHOIX = arg('choix', os.path.join(HERE, 'choix_v3.json'))                       # logements types (codes) ; à adapter si la composition change
OUT3 = os.path.join(ETU, 'report', VER); os.makedirs(OUT3, exist_ok=True)
os.environ['GC_PLANCHE'] = PL3; os.environ['GC_OUT'] = OUT3
sys.path.insert(0, HERE)
'''.replace("d\\\\'", "d'") + s[j:]
rep("RDC7 = CR + '/docs/bve-pro/planches/grandcanal-v47r-rdc7'\n", "")
rep("PROJET = CR + '/data/projets/p_grandcanalv47rap.json'\n", "")
rep("IND = 'indice 0 · version 3 — document de travail interne · non transmis à la SIDR'", "IND = 'indice 0 · version %s — document de travail interne · non transmis à la SIDR' % VER.lstrip('v')")
rep("cp(os.path.join(RDC7, 'RDC2-plan-niveau0-niveau0.png'), os.path.join(AS, 'img', 'rdc7-niveau0.png'))\nfor f in ('sas-b1.png', 'sas-b2.png'): cp(os.path.join(RDC7, f), os.path.join(AS, 'img', f))\nfor f in ('types-a11.png', 'planche-logements-types-A3.png'): cp(os.path.join(ETU, 'report', 'assets-types-v3', f), os.path.join(AS, 'img', f))",
'''import glob
_n0 = sorted(glob.glob(os.path.join(RDC7, '*niveau0*.png')))
if _n0: cp(_n0[0], os.path.join(AS, 'img', 'niveau0.png'))
for f in ('sas-b1.png', 'sas-b2.png'):
    if os.path.exists(os.path.join(RDC7, f)): cp(os.path.join(RDC7, f), os.path.join(AS, 'img', f))
# logements types : tracé du POC (types_poc.mjs) régénéré depuis la planche et le projet donnés (azimut, cibles SIDR et choix lus ou passés en paramètre)
TY = os.path.join(OUT, 'assets-types'); os.makedirs(TY, exist_ok=True)
subprocess.run(['node', os.path.join(HERE, 'types_poc.mjs'), '--planche=' + PL3, '--out=' + TY, '--choix=' + CHOIX, '--projet=' + PROJET], check=True, timeout=280, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
subprocess.run(['node', os.path.join(HERE, 'svg2png.mjs'), '2', os.path.join(TY, 'types-a11.svg'), os.path.join(TY, 'planche-logements-types-A3.svg')], check=True, timeout=280)
for f in ('types-a11.png', 'planche-logements-types-A3.png'): cp(os.path.join(TY, f), os.path.join(AS, 'img', f))''')
rep("M = json.load(open(RDC7 + '/mesures-RDC2.json', encoding='utf-8'))", "M = json.load(open(os.path.join(RDC7, MESURES), encoding='utf-8'))")
rep("rdc7-niveau0.png", "niveau0.png")
rep("hp = os.path.join(OUT, 'rapport-v3.html')", "hp = os.path.join(OUT, 'rapport-%s.html' % VER)")
rep("pdf = os.path.join(ETU, 'report', 'rapport-grandcanal-v3.pdf')", "pdf = os.path.join(ETU, 'report', 'rapport-grandcanal-%s.pdf' % VER)")
rep("open(os.path.join(ETU, 'report', 'rapport-v3.html'), 'w', encoding='utf-8').write(html.replace('assets/', 'v3/assets/'))", "open(os.path.join(ETU, 'report', 'rapport-%s.html' % VER), 'w', encoding='utf-8').write(html.replace('assets/', '%s/assets/' % VER))")
rep("— version 3</title>", "— version @@V@@</title>")
rep("hp = os.path.join(OUT, 'rapport-%s.html' % VER); open(hp", "html = html.replace('@@V@@', VER.lstrip('v'))" + chr(10) + "hp = os.path.join(OUT, 'rapport-%s.html' % VER); open(hp")
rep("(indice 0, version 3)", "(indice 0, version ' + VER.lstrip('v') + ')")
rep("Les données manquantes sont listées en A.16.</div>'", "Les données manquantes sont listées en A.16.</div>'")

# ───────── état des écarts (calculé) ─────────
rep("# ── pièces générées ──", '''lim_dist = plu['distEntreBatiments']; lim_fac = plu['facadeMax']
dist_ko = min(d12, d23, d13) < lim_dist; fac_ko = [k for k in ('B1', 'B2', 'B3') if lens[k] > lim_fac]
ECARTS = []
if dist_ko: ECARTS.append('cour B1–B2 de %s m au lieu de %s m (art. 2.1.4, non conforme)' % (f1(d12), f1(lim_dist)))
if fac_ko: ECARTS.append('façade %s : %s m pour %s m (art. 2.2.1)' % (' et '.join(fac_ko), ' / '.join(f1(lens[k]) for k in fac_ko), f1(lim_fac)))
plain_pied = nlog_rdc = sum(sum(n['logements'].values()) for b in F['batiments'] for n in b['niveaux'] if n['level'] == 'RDC')
# ── pièces générées ──''')
# nlog est défini plus bas : on recalcule plain_pied plus tard si besoin (ici lecture directe de F)

# ───────── A.1 : images de situation recadrées + légendes tirées du projet ─────────
rep("for f in ['situation-commune.jpg', 'situation-quartier.jpg']: cp(os.path.join(PL, 'situation', f), os.path.join(AS, 'img', f))",
'''from PIL import Image
for f in ['situation-commune.jpg', 'situation-quartier.jpg']:     # la bande du haut porte un libellé du projet précédent : recadrée ; légende tirée du projet (A.1)
    im = Image.open(os.path.join(PL, 'situation', f)); im.crop((0, 56, im.size[0], im.size[1])).save(os.path.join(AS, 'img', f), quality=92)''')
rep("fig('assets/img/situation-commune.jpg', 'Situation dans la commune de Saint-André', 'sq')", "fig('assets/img/situation-commune.jpg', 'Commune de Saint-André : l\\'étoile marque le lot AX 255 + AX 256 (%s m², %s logements étudiés ; orthophoto IGN, nord en haut)' % (sep(lot), N), 'sq')".replace("\\'", Q))
rep("fig('assets/img/situation-quartier.jpg', 'Situation dans le quartier (orthophoto IGN)', 'sq')", "fig('assets/img/situation-quartier.jpg', 'Quartier : le lot AX 255 + AX 256 (contour orange) et le chemin Grand Canal à l\\'est (orthophoto IGN, nord en haut)', 'sq')".replace("\\'", Q))
rep("'<div class=\"card\"><b class=t>Écarts et vigilances</b>Cour B1–B2 de @@d12@@ m pour 12 m (art. 2.1.4) ; façade de B1 : @@l1@@ m pour 40 m ; 0 logement accessible sans escalier ; mur plein sur rue (PPRN).</div></div>'",
    "'<div class=\"card\"><b class=t>Écarts et vigilances</b>@@ec@@ ; 0 logement accessible sans escalier ; mur plein sur rue (PPRN).</div></div>'")
rep("npl=NPL, need=need, d12=f1(d12), l1=f1(lens['B1'])))", "npl=NPL, need=need, ec=(' ; '.join(ECARTS).capitalize() if ECARTS else 'Distance entre bâtiments (%s m) et façades (%s) conformes' % (f1(d12), ' / '.join(f1(lens[k]) for k in ('B1', 'B2', 'B3'))))))")
rep("i1=fig(", "ver=VER.lstrip('v'), i1=fig(") if False else None

# ───────── A.4 : lignes et encadrés dynamiques ─────────
rep("'non conforme : cour B1–B2 de %s m au lieu de 12 m ; à traiter ou à justifier' % f1(d12)),", "('non conforme : cour B1–B2 de %s m au lieu de %s m ; à traiter ou à justifier' % (f1(d12), f1(lim_dist))) if dist_ko else ('conforme : %s m retenus (décision 31/10)' % f1(d12))),")
rep("'chk' if fac_ko else 'ok', 'B1 dépasse de %s m (B2 et B3 respectent) ; la règle vise-t-elle les façades continues ? à valider' % f1(lens['B1'] - plu['facadeMax'])),", "'chk' if fac_ko else 'ok', ('dépassement : ' + ', '.join('%s +%s m' % (k, f1(lens[k] - lim_fac)) for k in fac_ko) + ' ; la règle vise-t-elle les façades continues ? à valider') if fac_ko else 'conforme (B1 ramené à 40 m maximum, décision 31/10)'),")
i = s.index("  + fill('<p class=note style=\"margin-top:3mm\">Règle lue dans"); j = s.index("P.append(page('A.4'")
s = s[:i] + '''  + fill('<p class=note style="margin-top:3mm">Règle lue dans <i>data/collectif/regles/saint-andre-ub1-sidr.json</i> (PLU de Saint-André approuvé le 02/07/2025, articles Ub 2.1.1 à 2.3.3 ; PPRN BRGM avril 2026). Les statuts « à confirmer » ne sont pas levés par ce rapport. Une règle d''' + Q + '''architecture non listée n''' + Q + '''est pas inventée : elle figure en A.16 comme « à valider ».</p>'
         '<div class="a4w"><div class="warn"><b>@@t1@@</b> @@e1@@</div><div class="warn"><b>Vigilances</b> : 0 logement accessible sans escalier (écrit à la SIDR, sans envoi) ; mur plein de moellons sur rue en zone inondable (validé le 31/10, vigilance conservée) ; sas et parois d''' + Q + '''isolement du parking à faire valider ; règle de mesure de la hauteur à confirmer.</div></div></div>',
         t1='Écarts à trancher :' if ECARTS else 'Écarts réglés le 31/10 :', e1=('; '.join(ECARTS)) if ECARTS else 'B1 et B2 écartés à %s m (12 m, art. 2.1.4) ; B1 ramené à %s m (40 m maximum, art. 2.2.1).' % (f1(d12), f1(lens['B1']))))
''' + s[j:]

# ───────── A.6 : pièces BVE retouchées (légende du plan masse, libellé du parking) ─────────
rep("P.append(page('A.6', 'Plan masse coté et plan du rez-de-chaussée',", '''def _svg(p): return open(os.path.join(AS, 'pieces', p + '.svg'), encoding='utf-8').read()
_pm = _svg('plan-masse-v1')
_pm = re.sub(r'(<text x="1080" y=")1176(" text-anchor="end" font-size="10" fill="#555">Plan de masse)', r'\\g<1>1201\\g<2>', _pm)     # le titre ne chevauche plus la légende
open(os.path.join(AS, 'pieces', 'plan-masse-v1.svg'), 'w', encoding='utf-8').write(_pm)
_n_res = sum(len(p['stalls']) for p in V['parks'] if p['kind'] != 'voie')
_rd = _svg('dessin-v1-niveau-RDC')
_rd = _rd.replace('Parking sous les lames · places de la poche du haut', 'Stationnement couvert · %d places sous les corps et la rangée' % _n_res)    # libellé tiré des places du projet
open(os.path.join(AS, 'pieces', 'dessin-v1-niveau-RDC.svg'), 'w', encoding='utf-8').write(_rd)
P.append(page('A.6', 'Plan masse coté et plan du rez-de-chaussée',''')

# ───────── A.9 : coupes et élévations extraites du GLB ─────────
block("# ── A.9 coupes et façades ──", "# ── A.10 vues 3D ──", '''# ── A.9 coupes et façades (toutes extraites du GLB détaillé : toit réel) ──
def svgfig(f, cap): return '<div class="fig sx1">%s<div class="cap">%s</div></div>' % (inline(os.path.join(OUT, f)), cap)
cps = ''.join(svgfig('coupe_%s.svg' % k, 'Coupe transversale de %s au milieu de la lame, extraite de la maquette 3D (dalles, poteaux, murs, toiture monopente ; ouvertures non remplies) ; terrain RGE ALTI + LiDAR ; cotes en m NGR.' % k) for k in ('B1', 'B2', 'B3'))
els = (svgfig('facade_long.svg', 'Élévation sur les faces à varangues (regard au cap %.0f°, perpendiculaire aux corps), tirée du GLB détaillé dans son contexte (terrain, voisins BD TOPO, arbres) ; cotes en m NGR, haut = haut du monopente.' % EL['brg_long']) +
       svgfig('facade_nord.svg', 'Élévation sur les faces à coursives et cages d' + chr(39) + 'escalier (regard au cap %.0f°), tirée du GLB.' % EL['brg_nord']) +
       svgfig('facade_rue.svg', 'Élévation depuis le chemin Grand Canal, regard le long des corps (cap %.0f°) : pignons de B1, B2 et B3.' % EL['brg_rue']))
P.append(page('A.9', 'Coupes et façades', '<div class="a9n"><div class="a9nl">' + cps + '</div><div class="a9nr">' + els + '</div></div>'))

''')

# ───────── A.10 : retire la mention de l'alternative ─────────
i = s.index("'B3 est couvert d"); j = s.index("</p></div>'))", i)
s = s[:i] + "'B3 est couvert d" + Q + "un seul pan de monopente (une bande), choix retenu par l" + Q + "architecte le 31/10." + s[j:]

# ───────── A.14 : détail des places calculé depuis le projet ─────────
block("# ── A.14 stationnement et accès ──", "# ── A.15 circulations", '''# ── A.14 stationnement et accès ──
ch = {c['corps']: c['longueur'] for c in M['chemins']}; pomp = {p['corps']: p for p in M['pompiers']}
def zone_nom(p):
    c = Polygon(p['poly']).centroid
    if p['kind'] == 'voie': return 'Poche extérieure'
    for k, pg in pgB.items():
        if pg.buffer(0.6).contains(c): return 'Sous %s (rez sur poteaux)' % k
    return 'Rangée hors emprise des corps (sous jardinière R+1, décision 30/10)'
zones = [(zone_nom(p), len(p['stalls']), sum(1 for x in p['stalls'] if x.get('pmr'))) for p in V['parks']]
zt = '<table class="cmp"><tr><th>Zone de places</th><th>Places</th><th>dont PMR</th></tr>' + ''.join('<tr><td>%s</td><td class=n>%d</td><td class=n>%d</td></tr>' % z for z in zones) + '<tr class="em"><td><b>Total</b></td><td class=n><b>%d</b></td><td class=n><b>%d</b></td></tr></table>' % (sum(z[1] for z in zones), sum(z[2] for z in zones))
tbl = lambda rows_: '<table class="cmp">' + ''.join('<tr class="%s"><td>%s</td><td class=n>%s</td></tr>' % rr for rr in rows_) + '</table>'
def cm(k, key, unit=' m'): v = M['corps'].get(k, {}).get(key); return (f1(v) + unit) if isinstance(v, (int, float)) else 'n.d.'
vl = lambda pts: sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))
mesures = tbl([('', 'Portails véhicules (double 3,50 m dans le mur ; voie 5,00 m)', '%d' % n_portails), ('', 'Voies internes (axe)', '%s m (%s m en zone R1, voirie admise)' % (f1(M['voie_m']), f1(M['enR1_m']))), ('', 'Voie hors des limites du lot', '%s m' % f1(M['horsLot_m'])),
  ('', 'Places posées / requises (SIDR)', '%d / %d' % (NPL, need)), ('em', '<b>Déficit</b>', '<b>%d</b> (excédent de %d)' % (max(0, need - NPL), max(0, NPL - need))), ('', 'Places atteintes par une voie', '%d / %d' % (M['placesAtteintes'], NPL)), ('', 'Places PMR (%d requises)' % pmr_need, '%d' % pmr_have),
  ('', 'Impasse la plus longue : ' + ' / '.join(k for k in sorted(M['corps'])), ' / '.join(cm(k, 'impasse') for k in sorted(M['corps']))), ('', 'Allée libre : ' + ' / '.join(sorted(M['corps'])), ' / '.join(f2(M['corps'][k]['allee']['largeurMin']) + ' m' for k in sorted(M['corps']))),
  ('', 'Marche maximale place → sas ou volée', ' / '.join(cm(k, 'marcheMaxPlaceSasOuVolee') for k in sorted(M['corps']))),
  ('', 'Approche piétonne portillon → porte : ' + ' / '.join(sorted(ch)), ' / '.join(f1(ch[k]) for k in sorted(ch)) + ' m'), ('', 'Approche pompiers voie → noyau : ' + ' / '.join(sorted(pomp)), ' / '.join(f1(pomp[k]['voie']) for k in sorted(pomp)) + ' m'),
  ('', 'Conflits piétons / véhicules', '%d' % M['conflitsPietonVehicule']), ('', 'Arbres abattus', '%d' % M['arbresAbattus'])])
vir = [(k, v) for k, c in (M.get('chaines') or {}).items() for v in c.get('virages', [])]
girations = ('; '.join('voie de %s : virage de %.0f° (rayon d' % (k, v['angle']) + chr(39) + 'axe %s m, tronçons %s et %s m)' % (f1(v['rayonAxeMax']), f1(v['l1']), f1(v['l2'])) for k, v in vir) or 'aucun virage mesuré') + ' ; longueurs d' + chr(39) + 'entrée : ' + ', '.join('%s %s m' % (k, f1(c['longueurPortailEntree'])) for k, c in (M.get('chaines') or {}).items())
imps = ', '.join('%s %s' % (k, cm(k, 'impasse')) for k in sorted(M['corps']))
a14 = fill('<div class="a14"><div class="a14i"><figure><img src="assets/img/niveau0.png"><figcaption>Plan du niveau 0 (rez-de-chaussée) du projet : voies grises claires, allées piétonnes fines, places sous B1 et B2, rangée sous jardinière, poche extérieure, sas isolés.</figcaption></figure></div>'
  '<div class="a14t"><h3>Stationnement : @@npl@@ places pour @@need@@ requises</h3>@@zt@@@@mes@@'
  '<p>Chaque rez de B1 et B2 ne tient qu' + chr(39) + 'un nombre limité de places (poteaux, sas, parois d' + chr(39) + 'isolement, volées et escalier de secours retirent une part du rang théorique). Le plan regroupe les zones contiguës sous un même label « P · n ». <b>À recaler</b> : les poteaux de la rangée sud sur la structure ; poche de B3 non agrandie ; la porte du sas ne donne jamais contre une place.</p>'
  '<h3>Accès : @@np@@ portails</h3><p>Un portail par bâtiment, chacun avec son portillon piéton ; longueurs de voie : @@lv@@. Les entrées de voie sur le chemin passent dans le mur de moellons (portails de 3,50 m). <b>Impasses</b> (@@imps@@) et <b>girations</b> (@@gir@@) : acceptées le 31/10 telles quelles ; giration des véhicules non contrôlée par l' + chr(39) + 'outil.</p>'
  '<p class=note>Historique : trois scénarios d' + chr(39) + 'accès (un, deux, trois portails) ont été comparés le 28/10 sur la base V47R ; l' + chr(39) + 'architecte a ensuite retenu trois portails avec bâtiments autonomes (29/10).</p></div></div>',
  npl=NPL, need=need, zt=zt, mes=mesures, np=n_portails, lv=', '.join('%s m' % f1(vl(v['pts'])) for v in voies), imps=imps, gir=girations)
P.append(page('A.14', 'Stationnement et accès', a14))

''')

# ───────── A.15 : décisions du 31/10 ─────────
rep("Décision du 29/10 : pas d" + Q + "ascenseur à R+2", "Décision du 29/10 : pas d" + Q + "ascenseur à R+2")
rep("L" + Q + "architecte l" + Q + "a accepté (« moins bien »). À écrire à la SIDR et à vérifier sur la règle applicable (accessibilité PMR des logements neufs, quotas de logements accessibles, financement LLI / PLS).</div>",
    "L" + Q + "architecte l" + Q + "a accepté (« moins bien ») et a autorisé le 31/10 à l" + Q + "écrire à la SIDR (<b>sans envoi</b> : la lettre reste à rédiger et à envoyer par l" + Q + "architecte). À vérifier aussi sur la règle applicable (accessibilité PMR des logements neufs, quotas, financement LLI / PLS).</div>")
rep("seul le T2 du rez de B3 est de plain-pied", "seuls les @@pp@@ logement(s) du rez sont de plain-pied")
rep("N=N, d1=f1(M['corps']['B1']['distMaxPorteEscalier']), d2=f1(M['corps']['B2']['distMaxPorteEscalier']), mur=f1(mur_len), net=f1(mur_net))", "N=N, pp=plain_pied, d1=f1(M['corps']['B1']['distMaxPorteEscalier']), d2=f1(M['corps']['B2']['distMaxPorteEscalier']), mur=f1(mur_len), net=f1(mur_net))")
rep("<b>Vigilance PPRN</b> : un mur plein est opaque aux écoulements ; la parade (bahut et claire-voie, barbacanes) a été écartée le 30/10 ; à valider avec la zone B3/B2 et le règlement.", "<b>Vigilance PPRN</b> : un mur plein est opaque aux écoulements ; mur plein validé par l" + Q + "architecte (30 et 31/10), parade (bahut et claire-voie, barbacanes) écartée ; vigilance conservée : à confirmer avec la zone B3/B2 et le règlement.")
rep("Défaut de la règle (actif ou non) : à décider.", "Défaut de la règle (actif ou non) : à décider.")

# ───────── A.16 réécrit : points restants, points tranchés ─────────
block("# ── A.16 points à trancher ──", "CSS = open(", '''# ── A.16 points restants, décisions, hypothèses, limites ──
ouverts = []
if ECARTS: ouverts.append('<li><b>Écarts réglementaires</b> : ' + '; '.join(ECARTS) + '.</li>')
ouverts += ['<li><b>Hauteur</b> : égout à @@he@@ m et haut du monopente à @@h1@@ m (B1, mesurés sur le GLB) pour 9 m à l' + chr(39) + 'égout et 12 m au faîtage : respectés ; règle de mesure à confirmer sur le PLU.</li>',
  '<li><b>Isolement du parking</b> : défaut de la règle moteur (actif ou non), résistance au feu des parois, porte du sas (étiquette « PF ½ h » à aligner), place PMR contre le mur du sas.</li>',
  '<li><b>Zone B2</b> : cote de référence du PPRN non disponible ; règle de clôture du PLU Ub1 et transparence hydraulique à lire.</li>',
  '<li><b>Courrier SIDR sur l' + chr(39) + 'accessibilité</b> : à rédiger (0 logement accessible sans escalier ; @@pp@@ logement(s) de plain-pied au rez) ; rien n' + chr(39) + 'est envoyé.</li>',
  '<li><b>Devis 26-07</b> non confirmé accepté.</li>']
a16 = fill('<div class="a13"><div class="a13a"><h3>Points restants à valider</h3><ol>@@ouv@@</ol>'
  '<h3>Décisions du 31/10 (Mathias)</h3><ul><li><b>Distance B1–B2</b> : écarter les bâtiments pour tenir les 12 m (art. 2.1.4) : <b>@@d12@@ m</b> dans le projet.</li><li><b>Façade de B1</b> : au plus 40 m (art. 2.2.1) : <b>@@l1@@ m</b> (B2 @@l2@@ m, B3 @@l3@@ m).</li>'
  '<li><b>Mur plein de moellons</b> sur le chemin : validé (vigilance règle de clôture et transparence hydraulique conservée).</li><li><b>Toit de B3</b> : monopente en une bande, retenu.</li><li><b>Accessibilité</b> : écrire à la SIDR que 0 logement est accessible sans escalier (sans envoi).</li>'
  '<li><b>Impasse, LLI / PLS, voirie</b> : impasses et girations, statut LLI / PLS par logement et valeurs « à valider » de la voirie acceptés tels quels.</li></ul>'
  '<h3>Journal des décisions (28 – 30/10)</h3><ul><li>28/10 : zone B2 confirmée ; base V47R remixée au mix SIDR ; déficit de places « pas grave » (résolu depuis : @@npl@@ places pour @@need@@).</li>'
  '<li>29/10 : ascenseur supprimé à R+2 ; bâtiments autonomes ; allées piétonnes légères ; 0 logement accessible accepté.</li>'
  '<li>30/10 : un seul style ; avancées de cages conservées ; mur de moellons et portails ; plantation en limite ; garde-corps à montants verticaux ; monopente ; plans d' + chr(39) + 'appartement les plus avancés ; excédent de places utilisé pour ajouter des logements ; sas seul à l' + chr(39) + 'arrière ; escalier partagé abandonné ; 2 T1 acceptés.</li>'
  '<li>31/10 : le sas ne s' + chr(39) + 'ouvre jamais contre une place ; l' + chr(39) + 'isolement du parking devient une règle du moteur.</li></ul></div>'
  '<div class="a13b"><h3>Hypothèses retenues</h3><ul><li>Zone PPRN B2 confirmée ; R1 : voirie et accès seulement ; cote de référence et sous-sol : voir A.2.</li><li>Rez à ±0,00 sur le terrain naturel (pente de @@pente@@ %) : pas de rampe ; hauteur libre sous dalle non vérifiée.</li>'
  '<li>Places 2,30 × 5,00 m, allée 5,00 m ; PMR 5 % ; sas de 6 m² ; murs d' + chr(39) + 'isolement de 0,20 m.</li><li>Surfaces de plancher estimées à ±10 % ; hauteurs mesurées sur la maquette 3D (GLB).</li></ul>'
  '<h3>Restes à faire</h3><ul><li>Poche de B3 non agrandie ; poteaux de la rangée sud à recaler sur la structure ; gaines techniques non placées ; escalier partagé abandonné (passerelle retirée).</li></ul>'
  '<h3>Limites et incertitudes</h3><ul><li><b>Alertes du moteur de plans</b> (cellules concernées) : @@alt@@. Les alertes d' + chr(39) + 'écart de SHAB comparent aux cibles par défaut du moteur, sans objet ici : les écarts réels aux cibles SIDR sont en A.12.</li>'
  '<li><b>Perspectives IA</b> : non contractuelles, trahisons de géométrie signalées en A.11.</li><li>Les verdicts de la carte de chaleur des accès de l' + chr(39) + 'éditeur ne sont pas fiables ici (« ACCES_LOGEMENTS ») : les mesures sont celles du script de plan.</li>'
  '<li>Coupes et élévations extraites de la maquette 3D au droit d' + chr(39) + 'un logement : ouvertures non remplies.</li>'
  '<li>Estimation générique TERLAB du lot (99 logements en multi-blocs avec parking en sous-sol) : <b>non retenue</b>, le sous-sol étant interdit.</li><li>Non traités : plan de réseaux, eaux pluviales, diagnostic des arbres, acoustique du chemin, ensoleillement chiffré, plan de bornage.</li></ul>'
  '<h3>Données manquantes</h3><ul><li>Relevé du géomètre ; cote de référence du PPRN B2 ; plan de bornage et surface exacte ; photographies du site ; texte exact des articles 2.1.4 et 2.2.1, de la règle de hauteur et de la clôture ; règle d' + chr(39) + 'accessibilité retenue.</li></ul></div></div>',
  ouv=fill(''.join(ouverts), he=f1(hE['B1']), h1=f1(hF['B1']), pp=plain_pied), d12=f1(d12), l1=f1(lens['B1']), l2=f1(lens['B2']), l3=f1(lens['B3']), pente=f1(TP['slope']), alt=alt, npl=NPL, need=need)
P.append(page('A.16', 'Points restants, décisions, hypothèses, limites et données manquantes', a16))

''')
rep("CSS = open(os.path.join(HERE, 'css_gc.css'), encoding='utf-8').read() + '''", "CSS = open(os.path.join(HERE, 'css_gc.css'), encoding='utf-8').read() + '''\n.a9n{display:grid;grid-template-columns:1fr 1fr;gap:6mm;align-items:start}.a9n .fig{margin-bottom:3mm;height:auto}.a9n .fig .cap{position:static;background:none;font-size:7.8pt}.a9n svg{width:100%;height:auto}\n.cmp th{text-align:left}")
rep("ver=VER.lstrip('v'), ", "") if False else None
open(os.path.join(HERE, 'build_report_gc_v4.py'), 'w', encoding='utf-8').write(s)
print('ok', len(s))
