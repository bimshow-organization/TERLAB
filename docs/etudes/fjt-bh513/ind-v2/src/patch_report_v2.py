# Fabrique src/build_report_indv2.py à partir de build_report_ind1.py (copie) : programme v2 SEMAC, sans MLE ni crèche, sans variantes ni images IA,
# surfaces issues du recoupement (ind-v2/out/recoupement.json), cellules types dessinées, pages « ce qui change », « cellules comparées », « recoupement ».
# Usage : python -I -X utf8 ind-v2/src/patch_report_v2.py   (depuis docs/etudes/fjt-bh513) ; chaque remplacement doit trouver son texte une fois.
import io, os, sys
ETU = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ETU, 'src', 'build_report_ind1.py'); DST = os.path.join(ETU, 'src', 'build_report_indv2.py')
s = io.open(SRC, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('ECHEC remplacement (%d trouvés, %d attendus) : %s' % (c, n, a[:90]))
    s = s.replace(a, b)
def cut(a, b, by=''):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + by + s[j:]

rep("# Rapport de faisabilité FJT Mille Roches — INDICE 1 : scénario retenu, (A3 paysage, 10 pages, cartouche mgA / SEMAC)\n# Une commande : python -I -X utf8 src/build_report_ind1.py   → report-ind1/rapport.html puis report-ind1/rapport-ind1.pdf",
    "# Rapport de faisabilité FJT Mille Roches — INDICE V2 : programme v2 SEMAC du 30/11/2026 (A3 paysage, cartouche mgA / SEMAC)\n# GÉNÉRÉ par ind-v2/src/patch_report_v2.py à partir de build_report_ind1.py : ne pas éditer à la main, corriger le patch.\n# Une commande : FJT_PLANCHE=<planche v2e> FJT_OUT=<ETU>/report-indv2 python -I -X utf8 src/build_report_indv2.py")
rep("VN = lambda k, S: 'Variante %d — %d logements R+%d' % (k, S.T['nLogts'], S.BLOCKS[0]['nlev'] - 1)\nVN1 = VN(1, D)",
    "VN1 = 'Indice V2 — %d logements R+%d' % (D.T['nLogts'], D.BLOCKS[0]['nlev'] - 1)")
rep("IND = 'ind 1 — scénario retenu · document de travail'", "IND = 'indice V2 — programme v2 SEMAC du 30/11/2026 · document de travail'")
# surfaces du recoupement (cellules dessinées, SDP au nu des façades) à la place de celles du moteur
rep("shab, su, sdp, empr = T['shab'], T['suAnnexes'], T['sdp'], T['emprise']\n",
    "shab, su, sdp, empr = T['shab'], T['suAnnexes'], T['sdp'], T['emprise']\n"
    "RC = json.load(open(os.path.join(D.ETU, 'ind-v2', 'out', 'recoupement.json'), encoding='utf-8'))\n"
    "shab_moteur, sdp_ratio = shab, sdp\n"
    "shab = RC['cellules']['etroite']['dessinee']; sdp = next(x['sdp'] for x in RC['sdp'] if x['id'] == 'nus')\n"
    "n16, n25, n30 = (sum(n[k] for n in RC['niveaux']) for k in ('T1s', 'T1', 'T1bis'))\n")
rep("m = re.search(r'SDP cible[^\\d]*(\\d[\\d\\s]*)', D.PJ['cartouche'].get('projet', '')); sdp_cible = int(m.group(1).replace(' ', '')) if m else None",
    "sdp_cible = None   # indice V2 : pas de SDP cible au programme v2")
rep("for f in ['aerienne-nano-1', 'rue-nano-1', 'cour-nano-1', 'parking-nano-1']: _cp(os.path.join(PL, 'pers', f + '.png'), os.path.join(OUT, f + '.png'))   # perspectives Nano Banana retenues par Mathias (22/10), depuis les vues de base validées\n",
    "# indice V2 : aucune image d'ambiance (règle : pas d'image IA avant validation des vues de base du nouveau projet)\n"
    "for f in os.listdir(os.path.join(ETU_V2, 'out', 'cellules')):\n"
    "    if f.endswith('.svg'): _cp(os.path.join(ETU_V2, 'out', 'cellules', f), os.path.join(OUT, 'pieces', f))\n")
rep("NODE = 'node'; SHOT", "ETU_V2 = os.path.join(D.ETU, 'ind-v2')\nNODE = 'node'; SHOT")
rep("prog_txt = '%d T1 de %s m², %d T1 bis de %s m², %d T2 de %s m²' % (nT1, '%.0f' % c1, nT1b, '%.0f' % c1b, nT2, '%.0f' % c2)",
    "prog_txt = '%d T1 de 16 m², %d T1 de 25 m², %d T1 bis de 30 m²' % (n16, n25, n30)")
rep("  '<tr><td>Logements</td><td>%d (%d T1 · %d T1 bis · %d T2)</td></tr><tr><td>Surface habitable (SHAB)</td><td>%s m²</td></tr>'\n  '<tr><td>Locaux annexes (SU) : communs FJT, micro-crèche, pôle MLE</td><td>%s m²</td></tr><tr><td>Surface de plancher</td><td>%s m²%s</td></tr>'",
    "  '<tr><td>Logements</td><td>%d (%d T1 16 m² · %d T1 25 m² · %d T1 bis 30 m²)</td></tr><tr><td>Surface habitable nette (cellules dessinées)</td><td>%s m²</td></tr>'\n  '<tr><td>Locaux annexes (SU) : communs FJT</td><td>%s m²</td></tr><tr><td>Surface de plancher (au nu intérieur des façades)</td><td>%s m²%s</td></tr>'")
rep("  sep(lot), sep(env), N, nT1, nT1b, nT2, sep(shab), sep(su), sep(sdp),", "  sep(lot), sep(env), N, n16, n25, n30, sep(shab), sep(su), sep(sdp),")
# couverture : vue 3D de la maquette (provisoire), programme v2
rep("<section class=\"page cover\"><div class=\"hero\" style=\"background-image:url(aerienne-nano-1.png)\"></div><div class=\"herocap\">Image d'ambiance générée à partir de la maquette 3D</div>",
    "<section class=\"page cover\"><div class=\"hero\" style=\"background-image:url(09-best-ensemble.png)\"></div><div class=\"herocap\">Vue de la maquette 3D BVE — vue provisoire, images d'ambiance après validation des vues de base</div>")
rep("<dt>Programme</dt><dd>FJT %d logements LLTS · communs · pôle administratif MLE · micro-crèche 12 places — exploitant MLE</dd>",
    "<dt>Programme</dt><dd>FJT %d logements LLTS (programme v2 SEMAC du 30/11/2026) · communs FJT — exploitant MLE</dd>")
rep("'pas de ratio en Ue : besoin du programme (1 pl. / 3 logts + MLE + crèche)'", "'pas de ratio en Ue : besoin du programme v2 (1 pl. / 3 logts)'")
rep("Programme : {prog_txt} (note Konseyali du 06/10, validée MLE le 07/10).</p>", "Programme v2 SEMAC du 30/11/2026 : {prog_txt}.</p>")

# ── A.5 : ce qui change (nouvelle page) + scénario V2 (A.6)
A5_OLD_START = "# ── A.5 scénario retenu (plan à gauche, principe, chiffres clés, petites vues)"
A5_NEW = r'''# ── A.5 programme v2 : ce qui change depuis l'indice 1 (mail O. Nessus du 30/11/2026)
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
P.append(page('A.6', VN1 + ' — deux lames recalées sur le programme v2', \'\'\'
<div class="g2 w60"><div class="fig white"><img src="pieces/plan-masse.svg"><div class="cap">Indice V2 — plan masse coté (BVE)</div></div>
<div class="txt"><h3>Principe</h3><p>Même parti qu'à l'indice 1 : deux lames R+%d à coursives autour d'une <b>cour plantée</b> réservée aux résidents, stationnement en haut de parcelle et rangée sur le chemin, prolongements A’ et B’ sur poteaux au-dessus du parking. Les lames sont plus courtes et moins profondes : studios de 3,30 m aux axes, terrasse couverte de 1,50 m.</p>
<ul><li><b>Bât. A</b> (est) : salle collective, sanitaires, locaux, hall des boîtes aux lettres au RDC ; logements aux étages.</li>
<li><b>Bât. B</b> (ouest) : bureaux FJT, accueil et rangement au RDC ; logements aux étages.</li>
<li>Entrées : résidence à l'est près de l'accès véhicules, FJT et public au sud ; partie clôturée des services FJT au RDC, cour des résidents au nord.</li>
<li>RDC calé au-dessus du terrain naturel (B3), sans sous-sol ; toitures 4 pans à 22°, débords 0,80 m.</li></ul>
<h3>Chiffres clés</h3>%s
<div class="g2 mt"><figure><img src="08-v1-iso.png"><figcaption>Maquette 3D — vue isométrique (vue de base)</figcaption></figure><figure><img src="10-best-rue.png"><figcaption>Maquette 3D — depuis le chemin (vue de base)</figcaption></figure></div></div></div>\'\'\' % (BA['nlev'] - 1, KV)))
'''
cut(A5_OLD_START, "# ── A.6 plan masse coloré", A5_NEW.replace("\\'\\'\\'", "'''") + "\n")
rep("P.append(plan_page('A.6', VN1 + ' — plan masse coloré 1/500'", "P.append(plan_page('A.7', VN1 + ' — plan masse coloré 1/500'")
# A.7 → A.8 plans ; logements types = cellules dessinées
rep("t1b_fig = img('pieces/appartement-T1bis.svg', 'T1 bis') if os.path.exists(os.path.join(OUT, 'pieces', 'appartement-T1bis.svg')) else '<div class=\"todo\">TODO — plan type du T1 bis (%d au programme) : pièce absente de la planche</div>' % nT1b\n", "")
cut("P.append(page('A.7', VN1 + ' — rez-de-chaussée et étage courant'", "# ── A.8 coupes et façades urbaines", r'''P.append(page('A.8', VN1 + ' — rez-de-chaussée et étage courant', """
<div class="g2 eq"><figure class="pl"><img src="pieces/plan-RDC.svg"><figcaption>Rez-de-chaussée (± 0,00 : %s à %s m NGR) — communs FJT, salle collective, bureaux ; parking sous A' et B'</figcaption></figure>
<figure class="pl"><img src="pieces/plan-R1.svg"><figcaption>Étage courant, R+1 (+ 3,00) — logements en travées, coursives sur la cour, terrasses côté extérieur</figcaption></figure></div>
<p class=note>Plans de la planche BVE, recadrés sur les bâtiments (échelle ≈ 1/250) ; trame 0,30 m ; profondeur des logements 5,70 m aux axes ; terrasse couverte 1,50 m. <b>L'aménagement intérieur dessiné par le moteur de cellules est un repli</b> (« entrée, séjour, varangue ») : il n'a pas de recette pour les studios de moins de 20 m². Les plans types de référence sont ceux de la page A.9.</p>""" % (f2(rdc_min), f2(max(b['rdc'] for b in D.BLOCKS))), 'plans'))

# ── A.9 cellules types de l'indice V2 (cellule étroite retenue pour le dessin)
P.append(page('A.9', VN1 + ' — logements types (cellule étroite)', """
<div class="types3">%s%s%s</div>
<p class=note>Plans cotés des cellules types, surfaces mesurées pièce par pièce (salle d'eau + pièce à vivre, gaine déduite). Murs : séparatif 0,18 m, façades 0,20 m, cloisons 0,07 m (hypothèses à confirmer). Porte palière de 1,00 m. Aucune entrée : la porte palière ouvre dans la pièce à vivre, cuisine ouverte le long du mur.</p>""" % (
    img('pieces/cellule-etroite-T1s.svg', 'T1 16 m² — 3,30 m aux axes'), img('pieces/cellule-etroite-T1.svg', 'T1 25 m² — 5,10 m aux axes'), img('pieces/cellule-etroite-T1bis.svg', 'T1 bis 30 m² — 6,00 m aux axes')), 'plans'))

''')
rep("P.append(page('A.8', VN1 + ' — coupes et façades urbaines'", "P.append(page('A.10', VN1 + ' — coupes et façades urbaines'")
rep("toitures 4 pans 22°, débord 0,80 m · cotes en m NGR · %s.</p>'''", "toitures 4 pans 22°, débord 0,80 m · terrasses couvertes 1,50 m · cotes en m NGR · %s.</p>'''")
# A.9 vues → A.11 cellules comparées + A.12 recoupement (les vues 3D sont en A.6 et en couverture)
cut("# ── A.9 vues (emplacements réservés)", "# ── A.10 surfaces et vigilance", r'''def vue(src, cap, cls='', pos='center'):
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

''')
# A.10 → A.13 : tableau par niveau en surfaces nettes, synthèse, vigilance
rep("rows = surf_rows(F, N, nT1, nT1b, nT2, shab, su, sdp)", r'''def surf_rows_v2():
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
rows = surf_rows_v2()''')
rep("synth = ('<table class=grid><tr><th>Type</th><th>Nombre</th><th>Surface cible</th><th>SHAB cible cumulée</th></tr>'\n         '<tr><td>T1</td><td class=n>%d</td><td class=n>%s m²</td><td class=n>%s m²</td></tr><tr><td>T1 bis</td><td class=n>%d</td><td class=n>%s m²</td><td class=n>%s m²</td></tr><tr><td>T2</td><td class=n>%d</td><td class=n>%s m²</td><td class=n>%s m²</td></tr></table>') % (\n    nT1, '%.0f' % c1, sep(nT1 * c1), nT1b, '%.0f' % c1b, sep(nT1b * c1b), nT2, '%.0f' % c2, sep(nT2 * c2))",
    "synth = ('<table class=grid><tr><th>Type</th><th>Nombre</th><th>Surface cible</th><th>SHAB cible cumulée</th><th>SHAB dessinée</th></tr>' + ''.join("
    "'<tr><td>%s</td><td class=n>%d</td><td class=n>%d m²</td><td class=n>%s m²</td><td class=n>%s m²</td></tr>' % (CE['types'][t]['libelle'], n_, CE['types'][t]['dessinee'] and int(RC['cellules']['etroite']['types'][t]['libelle'].split()[-2]), sep(n_ * int(RC['cellules']['etroite']['types'][t]['libelle'].split()[-2])), f2(CE['types'][t]['dessinee'])) for t, n_ in (('T1s', n16), ('T1', n25), ('T1bis', n30))) + '</table>')")
rep("  '<tr><td>Logements</td><td class=n>%d</td><td>%d T1 + %d T1 bis + %d T2</td></tr>'\n  '<tr><td>Surface habitable (SHAB)</td><td class=n>%s m²</td><td>moyenne %s m² / logement</td></tr>'\n  '<tr><td>Locaux annexes (SU)</td><td class=n>%s m²</td><td>communs FJT, micro-crèche %s m², pôle MLE %s m²</td></tr>'",
    "  '<tr><td>Logements</td><td class=n>%d</td><td>%d T1 16 m² + %d T1 25 m² + %d T1 bis 30 m²</td></tr>'\n  '<tr><td>Surface habitable nette</td><td class=n>%s m²</td><td>moyenne %s m² / logement (cellules dessinées)</td></tr>'\n  '<tr><td>Locaux annexes (SU)</td><td class=n>%s m²</td><td>communs FJT%s%s</td></tr>'")
rep("def fence_metre():", "synth = ''   # indice V2 : types et surfaces par type en A.9 et A.11 (page A.13 pleine)\ndef fence_metre():")
rep("  N, nT1, nT1b, nT2, f1(shab), f1(shab / N), f1(su), sep(creche_su), sep(mle_su), f1(sdp),", "  N, n16, n25, n30, f1(shab), f1(shab / N), f1(su), '', '', f1(sdp),")
rep("  '<tr><td>Ratio SHAB / SDP</td><td class=n>%s</td><td>coursives extérieures hors SDP</td></tr>'", "  '<tr><td>Ratio SHAB / SDP</td><td class=n>%s</td><td>coursives et terrasses extérieures hors SDP</td></tr>'")
rep("       '<li><b>Stationnement</b> : %d places pour un besoin estimé de %d (MLE et crèche à confirmer avec l\\'exploitant).</li>' % (NPL, need['total']),\n       '<li><b>Programme</b> : salle collective de %s m² à confirmer ; place du pôle MLE et de la micro-crèche validée sur le principe.</li>' % (sep(salle) if salle else '—'),",
    "       '<li><b>Stationnement</b> : %d places pour un besoin de %d (programme v2 : 20 places, 1 pour 3 logements).</li>' % (NPL, need['total']),\n       '<li><b>Programme v2</b> : rez-de-chaussée libéré par le départ du pôle MLE et de la crèche, à affecter ; salle collective de %s m² inchangée.</li>' % (sep(salle) if salle else '—'),")
rep("vig.append('<li><b>T2 de %s m²</b> (programme Konseyali, note du 06/10) : le cahier SEMAC 2023 vise 50 m² (T2B LLTS), avec une cuisine de 2,12 m de large et une chambre de 12 m² ; ici cuisine 1,67 m et chambre 11,7 m². Écart assumé, à arbitrer avec la SEMAC.</li>' % (f1(_t2m) if _t2m else '46'))",
    "vig.append('<li><b>T1 de 16 m²</b> : pièce à vivre de %s m² (cellule étroite), sous le repère de 14 m² ; au-dessus du minimum de décence (9 m²). Écart demandé par le programme v2, à valider avec la SEMAC et la MLE.</li>' % f2(CE['types']['T1s']['piece']))")
cut("SEMAC_BOX = ('<div class=warn style=\"margin-top:3mm\">", "if alertes: vig.append(", r'''SEMAC_BOX = ('<div class=warn style="margin-top:3mm"><h3 style="margin-top:0">Cahier des prescriptions SEMAC 2023 — écarts restants</h3><ul>'
    '<li><b>Local d\'entretien</b> : 5 m² au programme v2, 9 m² minimum au cahier ; 9,5 m² conservés au plan.</li>'
    '<li><b>Stationnement</b> : %s place par logement pour 1 (ratio FJT à faire trancher).</li>'
    '<li><b>Terrasses</b> : sur toute la largeur du logement (%s m² en tout, programme : 240 m²) ; à réduire à 4 m² si le coût l\'exige.</li></ul>'
    '<p class=note>Points non évaluables à l\'esquisse (garde-corps, ventilation des salles d\'eau, revêtements…).</p></div>') % (('%.2f' % (NPL / N if N else 0)).replace('.', ','), sep(CE['geo']['terrasses']))
''')
rep("if (R.get('circulationsOperation') or {}).get('rampes'): vig.append('<li><b>Rampes à 5 %%</b> (entrée est : %s m, 1 palier ; crèche : %s m) : à confirmer avec le terrassement.</li>' % tuple(f1(r['longueur']) for r in ([next(x for x in R['circulationsOperation']['rampes'] if 'logements' in x['allee']), next((x for x in R['circulationsOperation']['rampes'] if 'cr' in x['allee'] and 'pieton-cr' in x['allee']), R['circulationsOperation']['rampes'][-1])])))",
    "_rp = {}\nfor _r in (R.get('circulationsOperation') or {}).get('rampes') or []: _rp.setdefault((_r['allee'].split('>')[0].replace('pieton-', ''), round(_r['longueur'], 1)), _r)\n"
    "if _rp: vig.append('<li><b>Rampes à 5 %%</b> (%s) : à confirmer avec le terrassement.</li>' % ' ; '.join('accès %s : %s m, %d palier(s)' % ({'logements': 'résidents'}.get(u, u), f1(r['longueur']), r['paliers']) for (u, _), r in _rp.items()))")
rep("if studio_ecarts: vig.append('<li><b>Plans de cellules</b> (TODO) : %s.</li>' % ' ; '.join(studio_ecarts))\n", "# indice V2 : écarts de studios du moteur (surfaces aux axes) non repris, les plans types sont ceux de la page A.9\n")
rep("CSS += PHS['css']", "CSS += PHS['css'] + '.cel2{display:grid;grid-template-columns:1fr 1fr;gap:3mm 5mm}.cel2 img{width:100%;max-height:122mm;object-fit:contain;object-position:left top}.cel2 figure{margin:0}'")
rep("<li>Plans types T1, T1 bis et T2 calés sur le programme.</li>", "<li>Affectation du rez libéré et choix de la cellule de studio.</li>")
rep("P.append(page('A.10', VN1 + ' — tableau de surfaces et points de vigilance', '''\n<div class=\"g2 w60\"><div><h3>Programme par bâtiment et par niveau</h3><table class=grid><tr><th>Bât.</th><th>Niveau</th><th>Destination</th><th>T1</th><th>T1 bis</th><th>T2</th><th>Logements</th><th>SHAB m²</th><th>Annexes SU m²</th><th>SDP m²</th></tr>%s</table>",
    "P.append(page('A.13', VN1 + ' — tableau de surfaces et points de vigilance', '''\n<div class=\"g2 w60\"><div><h3>Programme par bâtiment et par niveau</h3><table class=grid><tr><th>Bât.</th><th>Niveau</th><th>Destination</th><th>T1 16</th><th>T1 25</th><th>T1 bis 30</th><th>Logements</th><th>SHAB nette m²</th><th>Annexes SU m²</th><th>SDP m²</th></tr>%s</table>")
rep("<p class=note>SHAB : surface habitable ; SU annexes : communs FJT, micro-crèche, pôle MLE ; SDP : pré-dimensionnement ±10 %% (coursives hors SDP). Source : sonde BVE « opération collective », projet %s.</p>",
    "<p class=note>SHAB nette : cellules types dessinées (page A.9) ; SU annexes : communs FJT ; SDP : logements au nu intérieur des façades + annexes avec leurs murs (page A.12) ; coursives et terrasses hors SDP. Projet BVE p_fjtbh513v2e, dossier %s.</p>")
# variantes R+2 / R+2 + bloc C, circulations et accès (pages internes, comparées à ces variantes) : supprimées
cut("# ── Variante R+2 (appel client du 22/10)", "CSS = open(", "")
cut("def _noms(h):", "html = '<!doctype html>", "def _noms(h): return h\n")
rep("<title>Faisabilité Opération Mille Roches BH 513 — ind 1</title>", "<title>Faisabilité Opération Mille Roches BH 513 — indice V2</title>")
rep("pdf = os.path.join(OUT, 'rapport-ind1.pdf')", "pdf = os.path.join(OUT, 'rapport-indv2.pdf')")
rep("    pdf = os.path.join(OUT, 'rapport-ind1-%s.pdf' % datetime.datetime.now().strftime('%H%M')); print('rapport-ind1.pdf verrouillé : écriture dans', pdf)",
    "    pdf = os.path.join(OUT, 'rapport-indv2-%s.pdf' % datetime.datetime.now().strftime('%H%M')); print('rapport-indv2.pdf verrouillé : écriture dans', pdf)")
io.open(DST, 'w', encoding='utf-8').write(s)
print('écrit', DST, s.count('\n'), 'lignes ; restes MLE/crèche :', sum(s.count(w) for w in ('crèche', 'MLE ')), '; nano :', s.count('nano'))
