<!-- Copie de bimshow-vision/etudes/marches/cahiers-bailleurs/audits/fjt-bh513-ind1_x_shlmr-2012.audit.md — régénérer avec auditer.py, ne pas éditer ici -->
# Audit « hors cahier » — fjt-bh513-ind1 × SHLMR 2012-05

Opération : FJT 60 logements Mille Roches — BH 513, scénario retenu (version définitive) — MOA SEMAC (exploitant : Mission Locale Est) — produit LLTS — 60 logements {'T2': 3, 'T1': 50, 'T1bis': 7}.

Cahier : CRAT — Cahier de Recommandations Architecturales et Techniques (fiches web « à prévoir / à proscrire ») (mise à jour 19 mai 2012 (pièces humides : 17 sept. 2012)), statut de la version : ancien.

Verdicts : **conforme** 270, **ecart** 60, **non_evaluable** 22, **sans_objet** 181.

Un verdict `non_evaluable` n'est jamais une conformité : c'est une donnée que la planche ne porte pas (ou que l'auditeur ne sait pas lire).

Note d'extraction : cellules dessinées ≠ programme — T1 : 52 dessinées pour 50 au programme.

Minima internes de la planche (ceux que le générateur s'impose) : chambre 9 m², sejour 14 m², cuisine 4.5 m², sdb 3 m² — à comparer aux seuils du cahier ci-dessous.

## Écarts (60)

| clé | condition | règle | mesure | détail | source |
|---|---|---|---|---|---|
| `sejour.surface.min` | typologie in [T1, T1bis] (studios : salon + repas + sommeil) | min 22 m² | 14.04 à 21.06 | 53 logements (T1, T1bis) : Bât. A/102-T1, Bât. A/103-T1, Bât. A/104-T1, Bât. A/105-T1, Bât. A/106-T1, Bât. A/202-T1 … (+47) | p. 3 Logement-2 Pièces sèches, SEJOUR |
| `sejour.surface.min` | typologie >= T2 | min 20 m² | 19.89 | T2 séjour = 19.89 | p. 3 Logement-2, SEJOUR |
| `local_om.sous_sol_ou_parking_couvert.interdit` |  | interdit True | Bât. A’ (sur parking) à Bât. B’ (sur parking) | 2 éléments : Bât. A’ (sur parking)/local-poubelles-0-10, Bât. B’ (sur parking)/local-poubelles-0-10 | p. 26 Communs-5, à proscrire |
| `local_velos.surface_par_logement` |  | cible 0.5 m² | 26.7 | locaux vélos : 13.36 m² + 13.32 m² = 26.7 m² pour 30.0 m² attendus (2 locaux) | p. 29 Communs-6 Locaux pour cycles, SURFACE |
| `stationnement.places_par_logement` |  | min 1 places | 0.52 | 31 places pour 60 logements = 0.52/logt ; le programme compte 34 places : FJT 21 (programme (60 logts × 0.3334)); Pôle MLE 7 (estimation); Micro-crèche 6 (estimation). Le cahier dit 1 place/logt (dérogation logement social) ; un FJT relève d'un autre ratio, à faire trancher par le bailleur | p. 55 Extérieurs-2 Aires de stationnement |

## Non évaluable (22)

| clé | condition | règle | mesure | détail | source |
|---|---|---|---|---|---|
| `piece.eclairage_par_autre_piece.interdit` |  | interdit True |  | pas d'évaluateur pour cette clé | p. 2 Logement-1, à proscrire |
| `sdb_wc.porte_en_vue_du_sejour.interdit` | typologie >= T3 (toléré T1, T1bis, T2) | interdit True |  | pas d'évaluateur pour cette clé | p. 2 Logement-1, à proscrire |
| `escalier_interieur.passage.min` |  | min 0.8 m |  | pas d'évaluateur pour cette clé | p. 1 Logement-1 |
| `varangue.passage_depuis_sejour.largeur.min` |  | min 1.2 m |  | pas d'évaluateur pour cette clé | p. 3 Logement-2, SEJOUR |
| `cuisine.circulation.largeur.min` |  | min 0.9 m |  | pas d'évaluateur pour cette clé | p. 5 Logement-3a, CUISINE |
| `wc.dimensions.min` | porte ouvrant vers l'extérieur ; 0,90 × 1,60 si la porte ouvre vers l'intérieur | min [0.9, 1.2] m |  | pas d'évaluateur pour cette clé | p. 5 Logement-3a, WC |
| `sdb.baignoire.longueur.min` | autres typologies que T1/T2 | min 1.6 m |  | pas d'évaluateur pour cette clé | p. 7 Logement-3a, SALLE DE BAINS |
| `sdb.pente_siphon_attente_douche` | si baignoire : siphon de sol en attente pour remplacement par douche (arrêté 1er août 2006 art. 15) | obligatoire True |  | pas d'évaluateur pour cette clé | p. 7 Logement-3a, SALLE DE BAINS |
| `sdb.supplementaire.a_partir_de_chambres` |  | min 4 chambres |  | pas d'évaluateur pour cette clé | p. 9 Logement-3b, SALLE D'EAU SUPPLEMENTAIRE |
| `varangue.sol.pente.min` |  | min 2 % |  | pas d'évaluateur pour cette clé | p. 11 Logement-4 Varangues, EAU DE PLUIE |
| `varangue.couverte` |  | obligatoire True |  | pas d'évaluateur pour cette clé | p. 11 Logement-4, VARANGUE |
| `varangue.pissette_sur_circulation.interdit` |  | interdit True |  | pas d'évaluateur pour cette clé | p. 12 Logement-4, à proscrire |
| `sechoir.surface.min` |  | min 3 m² |  | pas d'évaluateur pour cette clé | p. 11 Logement-4, SECHOIR |
| `sechoir.largeur.min` |  | min 1.2 m |  | pas d'évaluateur pour cette clé | p. 11 Logement-4, SECHOIR |
| `logement_rdc.anti_effraction_baies` | tous logements RDC (grilles A2P niveau 2 ou volets) ; étendu aux étages aisément accessibles | obligatoire True |  | pas d'évaluateur pour cette clé | p. 15 Logement-5 RDC |
| `coursive.couverture_devant_porte.min` |  | min 2 m² |  | pas d'évaluateur pour cette clé | p. 21 Communs-3 Escaliers, coursives, paliers |
| `local_om.revetement.hauteur.min` |  | min 1.6 m |  | hauteur de revêtement du local OM : second œuvre, pas dans une esquisse | p. 25 Communs-5, REVETEMENTS |
| `local_om.acces.pente.max` |  | max 5 % |  | pas d'évaluateur pour cette clé | p. 26 Communs-5, à proscrire |
| `local_velos.acces_exterieur_direct` | sans passer par couloirs ou coursives | obligatoire True |  | pas d'évaluateur pour cette clé | p. 29 Communs-6, POSITIONNEMENT |
| `facade.jardiniere_pergola_beton.interdit` |  | interdit True |  | pas d'évaluateur pour cette clé | p. 46 Enveloppe-2, à proscrire |
| `stationnement.place.dimensions` | perpendiculaire à la voie ; voie 6 m ; parallèle : 2,30 × 6 ; couverte : passage libre 2,05 | min [2.5, 5.0] m |  | pas d'évaluateur pour cette clé | p. 55 Extérieurs-2, DIMENSIONS |
| `stationnement.arbres_entre_places.interdit` |  | interdit True |  | pas d'évaluateur pour cette clé | p. 56 Extérieurs-2, à proscrire |

## Conforme (270)

| clé | condition | règle | mesure | détail | source |
|---|---|---|---|---|---|
| `hsp` |  | min 2.4 m | 2.6 | HSP des pièces 2.6 m (hauteur d'étage [2.85]) | p. 2 Logement-1 Prescriptions générales, à proscrire |
| `sejour.surface.min` | typologie in [T1, T1bis] (studios : salon + repas + sommeil) | min 22 m² | 22.68 | T1bis séjour = 22.68 | p. 3 Logement-2 Pièces sèches, SEJOUR |
| `sejour.largeur.min` |  | min 3.4 m | 3.4 à 4.07 | 62 logements (T1, T1bis, T2) : Bât. A/101-T2, Bât. A/102-T1, Bât. A/103-T1, Bât. A/104-T1, Bât. A/105-T1, Bât. A/106-T1 … (+56) | p. 3 Logement-2, SEJOUR |
| `chambre.principale.surface.min` |  | min 11 m² | 11.7 | T2 chambre principale = 11.7 | p. 3 Logement-2, CHAMBRES |
| `chambre.largeur.min` |  | min 2.7 m | 2.87 | T2 chambre, plus petite dimension = 2.87 | p. 3 Logement-2, CHAMBRES |
| `cuisine.surface.min` | cuisine fermée | min 7 m² | 7.02 | T2 cuisine = 7.02 | p. 5 Logement-3a, CUISINE |
| `varangue.surface.min` |  | min 9 m² | 10.8 à 12.6 | 62 logements (T1, T1bis, T2) : Bât. A/101-T2, Bât. A/102-T1, Bât. A/103-T1, Bât. A/104-T1, Bât. A/105-T1, Bât. A/106-T1 … (+56) | p. 11 Logement-4, VARANGUE |
| `varangue.surface.max` |  | max 14 m² | 10.8 à 12.6 | 62 logements (T1, T1bis, T2) : Bât. A/101-T2, Bât. A/102-T1, Bât. A/103-T1, Bât. A/104-T1, Bât. A/105-T1, Bât. A/106-T1 … (+56) | p. 11 Logement-4, VARANGUE |
| `varangue.plus_petite_dimension.min` |  | min 2.4 m | 2.85 | 62 logements (T1, T1bis, T2) : Bât. A/101-T2, Bât. A/102-T1, Bât. A/103-T1, Bât. A/104-T1, Bât. A/105-T1, Bât. A/106-T1 … (+56) | p. 11 Logement-4, VARANGUE |
| `local_om.niveau` | au plus proche des voies de collecte ; parcours sans escalier, pente ≤ 5 % | obligatoire RDC | 0 | 3 éléments : Bât. A’ (sur parking)/local-poubelles-0-10, Bât. B’ (sur parking)/local-poubelles-0-10, Bât. A/annexe/Local poubelles | p. 25 Communs-5 |
| `local_om.sous_sol_ou_parking_couvert.interdit` |  | interdit True | Bât. A | local poubelles au niveau RDC du bloc « Bât. A » | p. 26 Communs-5, à proscrire |
| `lcr.acces_pmr` |  | obligatoire True | 75 | LCR : Salle d’activités + espace cuisine = 75 m² pour 60 m² attendus | p. 33 Communs-8 LCR |
| `lcr.sanitaires_pmr_wc_independant` |  | obligatoire True | 75 | LCR : Salle d’activités + espace cuisine = 75 m² pour 60 m² attendus | p. 33 Communs-8 LCR |

## Sans objet (181)

| clé | condition | règle | mesure | détail | source |
|---|---|---|---|---|---|
| `chambre.principale.surface.min` |  | min 11 m² |  | 59 logements (T1, T1bis) : Bât. A/102-T1, Bât. A/103-T1, Bât. A/104-T1, Bât. A/105-T1, Bât. A/106-T1, Bât. A/202-T1 … (+53) | p. 3 Logement-2, CHAMBRES |
| `chambre.autre.surface.min` |  | min 9 m² |  | aucun logement à plus d'une chambre | p. 3 Logement-2, CHAMBRES |
| `chambre.largeur.min` |  | min 2.7 m |  | 59 logements (T1, T1bis) : Bât. A/102-T1, Bât. A/103-T1, Bât. A/104-T1, Bât. A/105-T1, Bât. A/106-T1, Bât. A/202-T1 … (+53) | p. 3 Logement-2, CHAMBRES |
| `cuisine.surface.min` | cuisine fermée | min 7 m² |  | 59 logements (T1, T1bis) : Bât. A/102-T1, Bât. A/103-T1, Bât. A/104-T1, Bât. A/105-T1, Bât. A/106-T1, Bât. A/202-T1 … (+53) | p. 5 Logement-3a, CUISINE |
| `cuisine.independante.a_partir_de_pieces` | logements > 2 pièces (sauf T1, T1bis, T2 et logements handicapés moteurs) | min 3 pièces |  | aucun logement de 3 pièces ou plus | p. 5 Logement-3a, CUISINE |
| `cuisine.ouverte_sur_sejour.interdit` | typologie >= T3 ; sauf nécessité RTAA DOM (alors encloisonnement maximum, tablette bar ou passe-plat) | interdit True |  | aucun logement concerné par « typologie >= T3 ; sauf nécessité RTAA DOM (alors encloisonnement maximum, tablette bar ou passe-plat) » | p. 6 Logement-3a, à proscrire |
| `wc.independant.a_partir_de_pieces` | logements > 2 pièces | min 3 pièces |  | aucun logement de 3 pièces ou plus | p. 5 Logement-3a, WC |
