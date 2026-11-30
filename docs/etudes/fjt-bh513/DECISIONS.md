# Opération Mille Roches BH 513 — journal des décisions

Choix tranchés par Mathias Giraud (mgA) pendant l'étude de faisabilité, indice 1. Chaque ligne : date, sujet, option retenue, options écartées, conséquence. Une décision contredite plus tard est barrée et suivie de la nouvelle, jamais effacée.

Abréviations : retenu = scénario retenu R+3 ; R+2 = variante R+2 ; B = variante bloc C.

## Outil et méthode (lot L4, 21-22/10/2026)

| Date | Sujet | Retenu | Écarté | Conséquence |
|---|---|---|---|---|
| 21/10 | Lot de travail | L4 objet Clôture pris par la session code-runner-75 | — | — |
| 21/10 | Catalogue des clôtures | 3 couches (soubassement, partie haute, doublage) + ouvertures ; 9 types nommés | liste fermée simple | `data/collectif/clotures/types.json` |
| 21/10 | Transparence hydraulique PPRN | avertissement « à vérifier » seulement | seuil chiffré (bahut ≤ 0,20 m + ajour ≥ 80 %), aucun soubassement | verdict `CLOTURE_PPRN_A_VERIFIER` |
| 21/10 | Manques du générateur BAM | comblés aussi dans BAM | BVE seulement | portillon, vantail plein, portail décentré, bahut, haie dans `fence-gate` |
| 21/10 | Clôtures du FJT | voie : grille sur bahut + haie ; ailleurs : grillage + haie | tout en grille sur bahut | — |
| 22/10 | Fonctions des côtés de clôture | séparer les fonctions entre limites, bâtiments et espaces extérieurs | — | `BVE.Espaces`, haie côté cour |
| 22/10 | Accès sur voie | 1 portail battant + 4 portillons | — | — |
| 22/10 | Défaut BAM « poteaux dans l'ouverture » | corrigé, référence de test mise à jour | conserver le bug | — |
| 22/10 | Matériaux des presets BAM d'origine | corrigés (aluminium, bois, fer forgé) | tout en acier | — |
| 22/10 | Règles de clôture du FJT | ajoutées depuis le PLU de Saint-André (2 m sur voie, à confirmer) | — | bloc `cloture` dans les règles |
| 22/10 | Espaces extérieurs | cour résidents au nord, équipement au sud, cour de crèche à 4,5 m au nord de l'aile est | sans cour de crèche | — |

## Dossier de faisabilité, indice 1 (22-25/10/2026)

| Date | Sujet | Retenu | Écarté | Conséquence |
|---|---|---|---|---|
| 22/10 | Forme du rapport | coller au premier rendu (ind 0) ; pas toutes les façades | ind 1 allégé | chemin de fer A3 de l'ind 0 + plans |
| 22/10 | Perspectives | IA après contrôle des vues de base | rendus 3D seuls | — |
| 22/10 | T1 bis / T2 | en têtes de lames | près des noyaux | — |
| 22/10 | Studios | 20 m² (varangue 3,00 m) | 24,8 m² | — |
| 22/10 | Alertes rouges du plan masse | corriger la géométrie | les reporter en vigilance | Bât. A déplacé |
| 22/10 | Vues de base | bâtiments 3D détaillés | volumes pleins | export GLB détaillé |
| 22/10 | Terrain | jamais au-dessus des routes, trottoirs, parkings | — | règle générale |
| 22/10 | Parking sur servitude SIDR | admis (point de vigilance) | poches dans la cour, voie entre les lames | `stationnement.servitudeAdmise` |
| 22/10 | Attique de A' | accepté | longueurs validées | — |
| 22/10 | Étages | portes-fenêtres sur varangue à chaque logement | — | — |
| 22/10 | Moteur IA | Nano Banana seul | KINO_XL (trop mauvais) | — |
| 22/10 | Choix des perspectives | aérienne, rue, cour, parking (sélection proposée) | relances | — |
| 22/10 | R+3 | jamais proscrit par le client (« R+3 maximum ») | — | — |
| 22/10 | Variante R+2 | demandée par le client : R+2 max, sans MLE ni crèche, parking du haut seul ; plan masse + tableaux | — | pages variante |
| 22/10 | RDC de la variante | communs FJT + logements | communs seuls | 49 logements |
| 22/10 | Capacité de la variante | le maximum possible | garder 60 | — |
| 22/10 | Place de la variante dans le PDF | pages en fin de rapport | une seule page | — |
| 22/10 | Cheminements | intérieur = circulations ; extérieur = piétons séparés des véhicules | trottoir le long de la voie | allées piétonnes |
| 22/10 | Chemin de la crèche | inchangé (scénario retenu) ; pas de crèche en R+2 | — | — |
| 23/10 | Façades | noir et blanc au trait | projection couleur | — |
| 23/10 | Circulations | graphe continu + carte de chaleur par scénario ; ascenseur non obligatoire en R+2 | — | — |
| 23/10 | Entrées résidents | 2e entrée par le portillon FJT | entrée unique | — |
| 23/10 | Pages circulations | une page dédiée | dans chaque scénario | — |
| 23/10 | Ascenseur du retenu | dans le noyau de A, en saillie sur cour | deux ascenseurs, tel quel en A' | — |
| 23/10 | Carte PMR | oui, à côté de la carte au plus court | — | — |
| 23/10 | Position de l'ascenseur | option noyau ou saillie ; FJT en saillie | — | — |
| 23/10 | Pente de l'entrée est | rampe à 5 % ; compromis accès / position souhaitée | point de vigilance seul | — |
| 23/10 | Jardin | tropical dense, gardé et commité | dernier commit | — |
| 23/10 | Sas et stationnement | déficit accepté provisoirement (« on le mentionne, on finira par la trouver ») | — | point de vigilance |
| 23/10 | Perspectives refaites | seulement la vue concernée (cour) | toutes | — |
| 23/10 | Rapport : texte et images | pas de « non contractuelle » ; pas de référence à l'ind 0 ; colonne Logements ; perspective R+3 à 4 niveaux | — | — |
| 23/10 | Profils A et B | terrain naturel avant travaux, bâti BD TOPO, cadastre | profil du projet | — |
| 23/10 | Butte LiDAR sous les lames | faux sol (végétation) : sol RGE ALTI | vraie butte, les deux | — |
| 23/10 | Carte PPRN | ajoutée en A.1 | — | — |
| 23/10 | Coupe paysagère | en A.1, avec rappels du PLU | page à part | — |
| 23/10 | Titre | « Opération Mille Roches » | « Foyer de Jeunes Travailleurs » | — |
| 23/10 | Variante R+2 | plans, images et une perspective | — | — |
| 24/10 | Reportage de Pierre | intégré à l'analyse du site (A.3, A.4) | — | — |
| 24/10 | Plaque d'immatriculation (photo 11) | floutée | retirée, gardée | — |
| 24/10 | Perspectives de la variante | au sol, Leonardo | — | — |
| 25/10 | Stationnement de la base | rangée sud unique de 8 places (P1) : 31 places pour 34 | ordre inversé (29), afficher 27 | doublon supprimé |

## Bloc C, variante B (23-25/10/2026)

| Date | Sujet | Retenu | Écarté | Conséquence |
|---|---|---|---|---|
| 23/10 | Logements de C | le maximum dans le bloc | 4 T2, 4 T1 bis | — |
| 23/10 | RDC de C | sur poteaux, voie dessous | parking du bloc seul | — |
| 24/10 | Objectif | 9 logements, retourner le bloc si besoin | — | bloc nord-sud à l'est de A' |
| 25/10 | Stationnement de C | P1 + mutualisation jour/nuit à présenter à la SEMAC | P2a, abandonner C | 26 places pour 37 (avant noyau voisin) |
| 25/10 | Noyau de C | pas de cage supplémentaire : on utilise l'existante et on adapte | noyau propre | — |
| 25/10 | Liaison de C | passerelle | escalier de secours dans C | — |
| 25/10 | ~~Coursive de C à l'est~~ | ~~côté chemin~~ | — | abandonné : secours 31,4 m |
| 25/10 | Adaptation de la cage A/A' | palier traversant à l'est + passerelle | escalier de secours seul, retour au noyau propre | aucune travée perdue |
| 25/10 | Orientation de C | p1w : coursive à l'ouest (secours 19,6 m) | p1n coursive à l'est (31,4 m) | 12 T1, 73 logements, C relevé de 0,25 m |
| 25/10 | Rendu de la variante B | vues de base puis Leonardo après validation ; plan d'étage type | rapport d'abord | — |
| 25/10 | Vues de la variante B pour Leonardo | nouvelle vue depuis le chemin est (C sur pilotis, voie dessous, portail) + aérienne | aérienne + passerelle ; 4 vues standard | — |
| 25/10 | Traçabilité | toutes les options de choix sont consignées ici | — | ce fichier |

## Correction du 25/10/2026 : le bloc C appartient à la variante R+2

| Date | Sujet | Retenu | Écarté | Conséquence |
|---|---|---|---|---|
| 25/10 | Rôle du bloc C | **C s'ajoute à la variante R+2** (49 logements) pour retrouver ~60 logements (59 acceptés) ; C en R+2 au plus, comme toute la variante | ~~C ajouté au scénario retenu R+3 (variante B, 70-73 logements)~~ : malentendu | les essais a1-a4, b1, p1-p4, p1n, p1w sur le R+3 sont des études d'outil, pas des options du dossier |
| 25/10 | Desserte de C (reconduite) | pas de cage propre, palier traversant de la cage voisine, coursive de C à l'ouest | — | à refaire sur la variante R+2 |
| 25/10 | Vue de base pour Leonardo | depuis l'angle de la rue, plus bas (hauteur d'homme) | vue « chemin est » en léger surplomb | à refaire sur la variante R+2 + C |
| 25/10 | Variante R+2 + bloc C | 60 logements (52 T1, 6 T1 bis, 2 T2), C 17,70 × 10,50 m en R+2 sur pilotis, 10 T1, palier traversant de A', coursive ouest ; 24 places pour 21 | — | config `fjt-bh513-r2-blocc` |
| 25/10 | Vue de base Leonardo de la variante R+2 + C | depuis la chaussée du chemin, hauteur d'homme, en biais (focale 45) | vue frontale trop proche ; vue « chemin est » en surplomb | `pers/base-angle-rue.png` |
| 25/10 | Rendu | Nano Banana sur la vue angle de rue, puis intégration au rapport à la place des pages « bloc C sur R+3 » | — | — |
| 25/10 | Perspective de la variante R+2 + C | proposition 1 (`angle-rue-nano-1`, enduit blanc et bois clair) | proposition 2 (bois foncé, fin de journée) | page variante du rapport |
| 25/10 | Bâtiment A' (variante R+2 + C) | retourné : ses 3 logements tournés de 90° (sens antihoraire), varangues au nord vers la limite, entrées au sud sur une coursive commune A'–C reliée à la coursive de C | A' inchangé (varangues face à la coursive de C à 1,5 m) ; simple inversion coursive/varangues | supprime le vis-à-vis |
| 25/10 | Audit cahier SEMAC 2023 : corrections | T2 hors du dernier étage ; local d'entretien ≥ 9 m² ; vérifier le compte des T1 (52 / 50) | — | scénario retenu puis variante R+2 + C |
| 25/10 | Surface des T2 | garder 46 m² (programme Konseyali) + note dans le rapport (cahier : 50 m²) | T2 portés à 50 m² | note de vigilance |
| 25/10 | T1 bis de la variante R+2 + C | 3 T1 bis, 60 logements (confirmé par Mathias) | 6 T1 bis en tête de C (58-59 logements) | à valider avec la SEMAC |
| 25/10 | Tête sud de B (scénario retenu) | allongée de 4,5 m pour placer le 3e T2 hors du dernier étage ; 33 places pour 34 | plafond max 0 (2 T2 seulement, programme non tenu) | `retypage.limites` |
| 25/10 | Hauteur libre d'un RDC en passage | 3,50 m sous une voie (cote des voies engins pompiers), 2,20 m sous un parking seul | — | `BVE.Blocks.PASSAGE` validé (dalle, trame, portée restent à valider) |
| 25/10 | Largeur des portes palières et des portes des parties communes | **1,00 m** | 0,90 m proposé le 22/10 | `BVE.Circulations.SEUILS.porteMin` = 1,00 ; portes intérieures des logements inchangées (0,90) |
| 25/10 | Hall du RDC | cible 12 m², minimum 8 m², largeur 2,40 m ; **plus si standing ou confort** (16 m² confort, 20 m² standing) | règle au nombre de logements proposée | `BVE.Collectif.HALL.parStanding`, `block.standing` |
| 25/10 | Combles (point combles § 6, déc. 5) | **les combles s'utilisent en général** : niveau à part entière, desservi par les parties communes ou en duplex ; conséquences (famille incendie, ascenseur) calculées et affichées, jamais interdites ; lucarnes entre égout et faîtage, surface relevée comptée | combles réservés à la partie haute d'un duplex (conseil de Claude) | L0-L3 du plan d'intégration ; PLU Ub1 : vérifier 9 m « à l'égout » |
| 25/10 | Forme du toit (déc. 6) | deux pans 28-30° par défaut, demi-croupe et **mansart** en variantes (« le meilleur exemple » pour gagner de la surface) | exclusion du mansart | la sonde compare la SHAB des combles par forme |
| 25/10 | Point combles, déc. 2, 3, 4, 7, 8, 9 | conseil repris : SHAB > 1,80, pièce principale 2,20, chambre ≥ 9 m² dont moitié ≥ 2,20 ; jambette 1,30, surcroît 0-0,90, catalogue lucarnes ; baie verticale avec varangue, fenêtre de toit en dernier recours ; vraie trémie + repli étages ; 2,80 m d'étage et 0,80 m de débord uniques ; bout de coursive et angle partagé sur demande | — | docs/POINT-COMBLES-2026-10-23.md § 6 |
| 26/10 | Parois coupe-feu du parking couvert et couloir protégé | **CF 2 h (EI 120)**, 0,20 m, pour séparer les halls du stationnement ; toute circulation intérieure qui traverse un RDC couvert (de l'entrée est, rampe, au hall / à l'escalier de B') est un **couloir fermé de deux parois CF 2 h** | CF 1 h (EI 60, « à valider ») du 23/10 ; circulation intérieure en simple pointillé dans le parking | `BVE.Circulations.PAROI_CF.ei` = 120 ; `pcmi.couloirsCF` (tools/city/pieces-collectif.mjs), dessiné en `couloir-cf-mur` ; portes des sas : PF ½ h à revoir (1 h minimum avec une paroi 2 h) |
| 29/10 | Pôle administratif et micro-crèche : emplacement | **RDC pour les deux**, dans les trois scénarios | étage pour le pôle administratif | prescription crèche : plain-pied + sortie directe sur la cour |
| 29/10 | Surface de la micro-crèche | 100 m² (programme MLE) ; **jusqu'à 120 m² si la PMI l'exige** | 100 m² intangible | à signaler à la SEMAC : ≈ 7 m²/enfant d'accueil usuel, à confirmer PMI |
| 29/10 | Gabarit des annexes (pôle admin, crèche) | locaux aux **surfaces réelles du programme Konseyali**, trame 3 m, forme compacte (rapport L/l < 2) au lieu de bandes de lame à parts fixes | parts fixes de la surface dans une bande de 8,7 m de profondeur | `src/bve/bve-annexes.mjs`, `bve-programme.js` ; sous-détail des surfaces + planches revues à renvoyer à la SEMAC (demande Nessus 27/10) |
| 29/10 | Sanitaires des bureaux FJT | **+ 8 m²** (2 cabines ≈ 2,1 × 1,9 m, Ø 1,50 m en cabine PMR, porte sur l'accueil), pris sur la largeur du couloir du pôle MLE (1,9 → 1,6 m) ; bureaux FJT = 80 m² | sanitaires absents ; pièce d'interface entre FJT et pôle MLE (étudiée, pas retenue) | `GABARITS` de `bve-annexes.mjs` ; référence : ERP 7-8 Maïdo (cabines PMR ≈ 3,8 m², bloc 14,7 m² pour 2 cabines + vasques) |
| 29/10 | Accès intérieur aux bureaux FJT | tous les bureaux (3 bureaux, sanitaires, accueil, open space) ouverts sur un **couloir intérieur de 1,5 m** pris sur l'open space (27 → 13,4 m², 3 postes ≈ 4,5 m² par poste) | portes directes sur la coursive | `GABARITS` (« bureaux fjt », `absorb`) ; à confirmer avec MLE (surface de l'open space) |
| 30/10 | Bât. A, RDC : hall et locaux extérieurs | hall des boîtes aux lettres **côté coursive**, local vélos / motos et local poubelles **côté jardin** (portes sur le jardin), séparés par un mur ; « buanderie » renommée **local technique** | locaux en bande étroite sur toute la profondeur | gabarit « hall et locaux » (`souple`) ; marge de 2 % sur la compression des bandes pour garder le vide à côté du noyau |
| 30/10 | Open space FJT remis à **27 m²** (annule le couloir du 29/10) | l'open space sert de circulation : les bureaux s'y ouvrent (portes dans l'open space), l'accueil aussi ; les sanitaires s'ouvrent sur l'accueil | couloir intérieur de 1,5 m pris sur l'open space (27 → 13,4 m²) | gabarit « bureaux fjt » (`open`) |

## Simulation des surfaces demandée par Konseyali (16/11/2026)

| Date | Sujet | Retenu | Écarté | Conséquence |
|---|---|---|---|---|
| 16/11 | Réponse à la présentation Konseyali du 11/11 (redevance, 3 scénarios de surfaces) | note A3 à part, 3 pages : tableau des 5 cas (ind 1, retour au programme, S1, S2, S3), T1 types, étages R+2 | pages ajoutées à l'ind 1 ; un rapport par scénario | `note-surfaces/` (PDF, scripts dans `note-surfaces/src`) ; réunion MLE du 17/11 |
| 16/11 | T1 sous 20 m² | **variante sans entrée** : porte palière dans le séjour, cuisine ouverte, la surface de l'entrée revient au séjour (proposition de Mathias) | baisser le minimum de séjour de 14 m² à 12 ou 9 m² pour un foyer (question posée, non tranchée) | 3,30 m : séjour-cuisine 14,85 m² ; 2,70 m : 12,35 m² ; recette absente du moteur (dessin de la note) |
| 16/11 | Méthode de simulation | même scénario retenu, logements rétrécis autour du noyau, bouts raccordés fixes (A–A', B–B'), 60 logements | augmenter le nombre de logements à longueur constante | rez-de-chaussée raccourci d'autant : à reprendre si un scénario est retenu |

## Indice V2 : programme v2 de la SEMAC (30/11/2026)

Source : mail d'Olivier Nessus « FJT St André » du 30/11 (comité d'engagement SEMAC, futur appel à projets DEETS) + `D:\2026\SEMAC FJT MILLE ROCHES\Programmation_MLE_FJT_Saint_Andre v2.xlsx`.

| Date | Sujet | Retenu | Écarté | Conséquence |
|---|---|---|---|---|
| 30/11 | Programme de l'indice V2 | programme v2 SEMAC : **pôle administratif MLE et micro-crèche supprimés** ; 50 T1 16 m² + 7 T1 25 m² + 3 T1 bis 30 m² = 1 065 m² SHAB ; communs FJT inchangés 202 m² (123 + 79 d'annexes) ; extérieurs : vélos 10, poubelles 9, kiosque 100 m², 20 places | ~~pôle MLE 151 m² et micro-crèche 100-120 m² au RDC (29/10)~~ ; typologies de l'ind 1 (T1 20, T1 bis 30, T2 46) | rez-de-chaussée à recomposer ; = scénario 3 Konseyali de la note du 16/11 |
| 30/11 | Espace extérieur des logements | **terrasse couverte de 4 m² par logement**, profondeur **1,50 m minimum** (Mathias : « pas de problème », « 1,50 est bien le minimum ») | varangue de 3,00 m de l'ind 1 | 240 m² de terrasses ; lames moins profondes |
| 30/11 | Référence du studio | **Kairos 2** (MGA, Le Tampon, 51 studios) : pas d'entrée, cuisine dans la pièce à vivre, salle d'eau en façade à côté de la varangue ; T1a/T1b 20,70 m² (pièce 5,10 × 3,30 = 16,65, SDB 4,05, varangue 2,40 × 1,60 = 3,85), T1c 24,65 m² (pièce 6,10 × 3,30 = 19,95, SDB 4,70, varangue 4,80) | — | plans copiés dans `D:\2026\SEMAC FJT MILLE ROCHES\REF KAIROS 2\` ; Kairos est à 20,70 m², pas à 16 m² : la cellule de 16 m² reste à dessiner |
| 30/11 | Fiabilité des surfaces | **plusieurs méthodes confrontées** (dessin du moteur mesuré pièce par pièce, cellule type calculée à la main, ratios d'une opération construite type Kairos, arithmétique du programme) ; un écart entre méthodes est expliqué dans le dossier | une seule source de surfaces | tableau de recoupement dans l'ind V2 ; l'écart du PowerPoint MLE (bât. B 168 / 150 m²) reste affiché |
| 30/11 | Ordre de travail | dossier mis à jour d'abord, puis **indice V2** | réponse à la SEMAC avant les plans | — |
| 30/11 | Cellule du T1 de 16 m² | **les deux cellules dessinées et comparées** dans l'ind V2 : étroite 2,70 × 5,70 (note du 16/11, sans entrée) et « Kairos compacte » 3,70 × 4,35 (salle d'eau en façade, terrasse en saillie) ; pièce à vivre ≈ 12,3 m² dans les deux cas | choisir avant d'avoir comparé | longueurs de lames, SDP et coût comparés sur pièces |
| 30/11 | Implantation de l'ind V2 | **les deux** : scénario retenu de l'ind 1 raccourci (méthode du 16/11) comme base du dossier, rez recomposé sans pôle MLE ni crèche ; une ou deux familles relancées en variantes | une seule piste | — |
| 30/11 | Surfaces des studios | largeur aux axes calée sur la **SHAB nette** (séparatif 0,18, façades 0,20, cloisons 0,07, gaine 0,25 — hypothèses à confirmer) : T1 16 m² = 3,30 m, T1 25 m² = 5,10 m, T1 bis 30 m² = 6,00 m aux axes (cellule étroite, 5,70 m) ; Kairos 4,20 / 6,30 / 7,50 m (4,50 m) | largeurs aux axes de la note du 16/11 (2,70 m ≈ 13 m² nets) | ind V2 : SHAB nette 1 111 m², SDP 1 464 m² au nu des façades (ratio moteur 1 718 m² écarté) |
| 30/11 | Rez libéré (≈ 230 m² sous A et B) | **à affecter** (logements, extension des communs ou lames plus courtes) ; local de rangement 20 m² descendu au RDC de B | — | question ouverte dans l'ind V2 (A.5) |
| 30/11 | Cellules de studio dans le moteur | **les variantes de logements construites (studio sans entrée, studio Kairos) doivent être intégrées dans houseg-speech (moteur des appartements) et vérifiées** (demande de Mathias) | dessin à part dans le dossier seulement (ind-v2/src/cellules-plans.mjs) | le moteur actuel n'a pas de recette sous 20 m² (50 studios en COMPOSITION_IMPOSSIBLE) ; à faire dans houseg-speech puis recopier dans BVE |
| 30/11 | Épaisseurs de murs | **validées** : séparatif 0,18 m, façades 0,20 m, cloisons 0,07 m | — | largeurs aux axes de l'ind V2 confirmées |
| 30/11 | Rez libéré | **logements** dans les espaces libérés par le pôle MLE et la crèche | extension des communs, lames raccourcies sans logement au rez | estimation cellule étroite : 1 T1 sous A, 3 sous B (communs FJT conservés) |
| 30/11 | Cellule hybride (proposition de Mathias) | **à l'essai** : pièces de vie dans un rectangle ou un carré côté coursive, salle d'eau et terrasse côte à côte en façade (terrasse dans l'enveloppe) ; deux calages dessinés, H1 SHAB 16 m² (vie 4,62 × 2,82) et H2 vie carrée 16 m² (SHAB 20,3 m²) | — | `ind-v2/src/hybride.mjs` ; rien n'est republié avant les décisions (demande de Mathias) |
| 30/11 | Cellule de l'ind V2 | **H2 pour les 50 T1** (pièces de vie carrées 4,00 × 4,00 ≈ 16 m², salle d'eau et terrasse en façade, SHAB ≈ 20,3 m²) ; **cellule étroite pour les T1 25 m² et T1 bis 30 m²**, calée sur la même profondeur de lame (6,49 m aux axes, terrasse comprise : logement 4,99 m + terrasse 1,50 m) ; « les logements hybrides sont assez adaptés » | H1 (SHAB 16, pièce en couloir) ; Kairos ; étroite partout | SHAB du programme dépassée (≈ +190 m²) : assumé, à signaler à la SEMAC |
| 30/11 | Nombre de logements | **60 conservés** : logements au rez libéré, autant de logements retirés en R+3 | 64 logements | épannelage en bout de lame |
| 30/11 | Terrasses / varangues | **chaque logement a une terrasse couverte d'au moins 6 m², plus petite dimension ≥ 1,80 m, en continuité du séjour** (cahier SEMAC 2023, T1 / T1 bis / T2) ; pas forcément sur toute la largeur (modes de façade de houseg : saillie, intégrée, trame propre) ; « l'objet de 4 m² n'est pas la meilleure solution, les espaces sont petits » | terrasse de 4 m² du programme v2 ; terrasse pleine largeur | T1 H2 : salle d'eau 1,70 × 2,86, terrasse intégrée 2,12 × 2,86 = 6,06 m², profondeur aux axes 7,13 m ; T1 25 et T1 bis : loggia intégrée 2,12 × 2,86, reste de la bande habitable (5,10 / 5,70 m aux axes) |
| 30/11 | Revenir à 60 logements | une colonne de 3 T1 retirée dans A' (A' 12,90 m) ; logements au rez plafonnés (1 sous A, 2 sous B) | retrait en R+3 (gradin non représentable en 3D) ; colonne dans B' (A' déborde) | plus aucun débordement d'enveloppe ; 28 places pour 21 |
| 30/11 | Appareils sanitaires | posés par houseg-speech `appareils.js` (débattement, passage, usage), jamais à la main ; à reprendre tel quel lors du report des cellules dans le moteur de logements collectifs | positions dessinées à la main (lavabo dans le débattement) | erreurs.md du skill |
| 30/11 | Surface des terrasses | **6 m² partout** (cahier SEMAC 2023), présenté à la SEMAC avec l'écart au programme v2 (4 m², soit + 120 m² de terrasses couvertes) | 4 m² « quand on peut » : impossible pour les T1 H2 à 4,20 m (douche, WC et lavabo ne tiennent plus dans 1,70 × 1,89 — appareils.js) ; seulement 10 logements réductibles | ligne d'arbitrage dans le dossier |
| 30/11 | Studios dans le moteur | recettes **studio-hybride** et **studio-loggia** dans houseg-speech (`engine/mac/collectif/cellule-studio.js`, sonde `tools/probe-collectif-studios.mjs` 46/46) : pièces qui pavent la travée aux axes (convention du moteur), surfaces NETTES par pièce, appareils posés par `poserAppareils` dans le rectangle net de la salle d'eau, terrasse ≥ 6 m² / 1,80 m ; module recopié à l'identique dans code-runner `vendor/houseg/collectif/`, branché dans `bve-logements.mjs` par `room.recette` | modifier `cellule-composition.js` (fichier en cours d'édition par une autre session houseg-speech) ; revendoriser tout le moteur (embarquerait les modifs non commitées de l'autre session) | planche v2m : 60 logements composés, SHAB nettes 20,8 / 26,6 / 30,7 ; reste RTAA : BAIE_SANS_PLACE et ART9_TAUX sur les studios |
| 30/11 | Baie du séjour sur la terrasse (RTAA) | **à valider par Mathias** : la porte-fenêtre séjour → terrasse est une BAIE posée par la règle de baies du moteur (1,80 m, la plus petite du master, + trumeaux 0,30) ; pour qu'elle tienne, salle d'eau du T1 H2 **1,61 m** nette au lieu de 1,70 (douche, WC, lavabo toujours posés hors débattement) et loggia des T1 25 / T1 bis **2,22 × 2,71 m** au lieu de 2,12 × 2,86 (6,0 m²) | ajouter une porte-fenêtre de 1,40 m au master (règle non validée) ; élargir le T1 H2 à 4,50 m (+15 m de façade) | 60 studios sans BAIE_SANS_PLACE ni ART9_TAUX ; T1 25 et T1 bis : séjour mono-orienté → brasseur d'air (ART9_BRASSEUR, Art. 10, signalé) ; SHAB nettes 20,8 / 26,7 / 30,8 |
| 30/11 | Noyau du bâtiment A | **noyau d'aplomb à tous les niveaux** (correction, pas un choix) : au rez, palier, ascenseur, escalier et gaines repris sur l'emprise des étages ; les locaux du rez se rangent autour | noyau du rez décalé de 4,50 m (ind 1) puis 3,17 m et comprimé (v2m) | le plan du rez de Bât. A de l’ind 1 portait ce défaut (à vérifier si l’ind 1 a été transmis) |
