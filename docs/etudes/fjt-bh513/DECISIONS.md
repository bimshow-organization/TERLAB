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
