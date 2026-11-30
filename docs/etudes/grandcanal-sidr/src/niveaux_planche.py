# niveaux_planche.py — planches A2 des PLANS DE NIVEAU du scénario 4 (lotissement dense), au graphisme du rapport v7.
# Lit report/lotissement/niveaux/niveau-{0,1,2}.svg et plans.json (src/plans_lotissement.mjs, moteurs houseg) et chiffres.json.
# Usage : python -X utf8 src/niveaux_planche.py ; node src/pdf_v7.mjs lotissement/plans-de-niveau.pdf report/lotissement/niveaux/plans-de-niveau.html
import os, json, html
ICI = os.path.dirname(__file__)
NIV = os.path.join(ICI, '..', 'report', 'lotissement', 'niveaux')
CSS = open(os.path.join(ICI, 'build_report_v7.py'), encoding='utf-8').read().split("CSS = '''")[1].split("'''")[0]
CSS = CSS.replace('@page { size: 420mm 297mm; margin: 0 }', '@page { size: 594mm 420mm; margin: 0 }').replace('.page{width:420mm;height:297mm;', '.page{width:594mm;height:420mm;')
PL = json.load(open(os.path.join(NIV, 'plans.json'), encoding='utf-8'))
CH = json.load(open(os.path.join(NIV, '..', 'chiffres.json'), encoding='utf-8'))
TITRES = {'C': 'Plan des circulations · véhicules et piétons', 0: 'Plan du niveau 0 · rez-de-chaussée', 1: 'Plan du niveau 1 · combles des maisons, étage des plots', 2: 'Plan du niveau 2 · plots'}
PP = CH.get('parcours_pietons', {}); PD_ = CH.get('places_detail', {})
TEXTE = {'C': "Véhicules (brun) : accès par le haut, allée transversale et allée longitudinale du stationnement nord (stationnement en T) ; accès par le bas, voie le long de la limite sud vers le stationnement sud. Piétons (magenta) : depuis l'entrée piétonne commune, par l'artère paysagée et la placette, jusqu'à chaque porte et à l'escalier des plots : %d parcours, le plus long %s m, %s, %s. Places : %d au nord, %d au sud, %d sur la voie basse, %d PMR (5 %%), 2,30 × 5,00 m, allées de 5,00 m." % (
        CH['maisons'] + 1, str(PP.get('max_m', '?')).replace('.', ','), 'tous sur un cheminement' if not PP.get('hors_chemin') else 'hors cheminement : ' + ', '.join(c for c, _ in PP['hors_chemin']),
        'aucune traversée de voie' if not PP.get('sur_voie') else 'traversées : ' + ', '.join(c for c, _ in PP['sur_voie']), PD_.get('nord', 0), PD_.get('sud', 0), PD_.get('voie_basse', 0), PD_.get('pmr', 0)),
         0: "Accès véhicules par le haut (pointe nord) et par une voie basse le long de la limite sud (4 places longitudinales, bande plantée) ; entrée piétonne commune par une artère paysagée vers une placette, locaux (poubelles, vélos, technique) hors zone R1 ; bande verte le long de la mitoyenneté nord ; 2 places PMR. Maisons : séjour-cuisine, entrée, WC, escalier en quarts tournants aux deux bouts (départ vers l'entrée, arrivée vers le dégagement), varangue sur le jardin. Plots : stationnement couvert sous la dalle, escalier extérieur.",
         1: "Maisons : chambres et salle d'eau SOUS COMBLES (toit à deux pans parallèle à la rue, surcroît 1,30 m, pente 35°) : murs bas, fenêtres de toit ; tirets rouges : hauteur sous rampant de 1,80 m, au-delà rangements. Rangée sud-ouest en R+1. Plots : logement côté rue et côté cour de part et d'autre de la coursive, profondeur selon le type.",
         2: "Plots : second niveau de logements. Maisons : toitures."}
LEG = ''.join('<div><span style="background:%s"></span>%s</div>' % (c, l) for c, l in [('#fdf1d8', 'Séjour'), ('#e4eefb', 'Chambre'), ('#dff2f0', 'Salle de bains, WC'), ('#f3f3f1', 'Entrée, dégagement'),
              ('#eef6e3', 'Cuisine'), ('#e6f2e0', 'Varangue'), ('#ecebe6', 'Rangement, cellier'), ('#e6f1da', 'Jardin privé'), ('#d6e9c9', 'Jardin commun (R1)'), ('#efe5d1', 'Cheminement'), ('#efe2c4', 'Placette'), ('#3f5a99', 'Locaux'), ('#dbe7fb', 'Place PMR'), ('#cfe6b8', 'Bande plantée')])
pages = []
for k in (0, 1, 2, 'C'):
    svg = open(os.path.join(NIV, ('niveau-%d.svg' % k) if k != 'C' else 'circulations.svg'), encoding='utf-8').read()
    lignes = '' if k == 'C' else ''.join('<tr><td>%s</td><td>%s</td><td>%s m²</td></tr>' % (html.escape(p['nom']), p['typo'], str(p['shab']).replace('.', ',')) for p in PL['poses'][str(k)])
    corps = '''<div class="fig" style="left:0;top:0">%s</div>
<div class="fig" style="left:392mm;top:2mm;width:178mm">
<h2>Scénario 4 · lotissement dense</h2><p>%s</p>
<p style="font-size:9pt;color:#555">Plans composés par les moteurs de houseg-speech (maisons en duplex : rez de jour, étage en enfilade ; logements des plots : cellules de collectif sur coursive). Fenêtres en bleu (fenêtres de toit : contour bleu pointillé), portes d'entrée en rouge.</p>
<h3>Légende</h3><div class="leg">%s</div>
%s
<p class="chiffres" style="margin-top:4mm;font-size:9.5pt"><b>Opération</b>%d logements (%s)<br><b>Stationnement</b>%d places pour %d requises</p>
</div>''' % (svg, TEXTE[k], LEG, ('<h3>Logements à ce niveau</h3><div style="columns:2;column-gap:6mm"><table class="t" style="font-size:8pt"><tr><th>Logement</th><th>Type</th><th>SHAB du niveau</th></tr>%s</table></div>' % lignes) if lignes else '', CH['logements'], ' · '.join('%d %s' % (v, t) for t, v in CH['typologies'].items() if v), CH['places'], CH['places_requises'])
    cart = ('<div class="cadre"></div><div class="cart"><div class="logo"><div class="mgt">Mathias Giraud Architecture</div><div class="mga">mgA.</div></div>'
            '<div class="etude">FAISABILITE GRAND CANAL<br>CHEMIN GRAND CANAL - SAINT-ANDRÉ - AX 255-256</div><div class="titre">%s<div class="ech">ECHELLE 1/250</div></div>'
            '<div class="date">NOVEMBRE 2026</div><div class="num">%s</div><div class="sidr"><img src="../../v7/img/sidr.png"></div></div>') % (TITRES[k], ('N.%d' % k) if k != 'C' else 'C.1')
    pages.append('<div class="page"><div class="zone">%s</div>%s</div>' % (corps, cart))
out = os.path.join(NIV, 'plans-de-niveau.html')
open(out, 'w', encoding='utf-8').write('<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Grand Canal · plans de niveau</title><style>%s</style></head><body>%s</body></html>' % (CSS, '\n'.join(pages)))
print(out)
