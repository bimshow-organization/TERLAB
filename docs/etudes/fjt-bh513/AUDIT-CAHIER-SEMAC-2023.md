<!-- Copie de bimshow-vision/etudes/marches/cahiers-bailleurs/audits/fjt-bh513-ind1_x_semac-2023.audit.md — régénérer avec auditer.py, ne pas éditer ici -->
# Audit « hors cahier » — fjt-bh513-ind1 × SEMAC 2023-03

Opération : FJT 60 logements Mille Roches — BH 513, scénario retenu (version définitive) — MOA SEMAC (exploitant : Mission Locale Est) — produit LLTS — 60 logements {'T2': 3, 'T1': 50, 'T1bis': 7}.

Cahier : Cahier des prescriptions techniques — Construction neuve (mars 2023), statut de la version : inconnu.

Verdicts : **conforme** 199, **ecart** 11, **non_evaluable** 17, **sans_objet** 260.

Un verdict `non_evaluable` n'est jamais une conformité : c'est une donnée que la planche ne porte pas (ou que l'auditeur ne sait pas lire).

Note d'extraction : cellules dessinées ≠ programme — T1 : 52 dessinées pour 50 au programme.

Minima internes de la planche (ceux que le générateur s'impose) : chambre 9 m², sejour 14 m², cuisine 4.5 m², sdb 3 m² — à comparer aux seuils du cahier ci-dessous.

## Écarts (11)

| clé | condition | règle | mesure | détail | source |
|---|---|---|---|---|---|
| `logement.surface_cible.T1bis.LLTS` | collectif | cible 30 m² | 32.17 | T1bis : SHAB moyenne 32.17 m² sur 7 logements, +7 % par rapport au cahier (cible du programme : 30 m²) | p. 6 1.4 |
| `logement.surface_cible.T2B.LLTS` | collectif | cible 50 m² | 46.17 | T2 : SHAB moyenne 46.17 m² sur 3 logements, -8 % par rapport au cahier (cible du programme : 46 m²) | p. 6 1.4 |
| `grands_logements.dernier_etage.interdit` |  | interdit True | 1 | plus grands logements (T2) au dernier étage : 1 (Bât. A/301-T2) | p. 6 1.4 |
| `stationnement.places_par_logement` |  | cible 1 places | 0.52 | 31 places pour 60 logements = 0.52/logt ; le programme compte 34 places : FJT 21 (programme (60 logts × 0.3334)); Pôle MLE 7 (estimation); Micro-crèche 6 (estimation). Le cahier dit 1 place/logt (dérogation logement social) ; un FJT relève d'un autre ratio, à faire trancher par le bailleur | p. 10 2.5 |
| `local_entretien.surface.min` | au moins un par groupe de bâtiments | min 9 m² | 5 | local entretien « Local entretien » 5 m² | p. 12 2.9 |
| `cuisine.largeur.min` |  | min 2.12 m | 1.67 | T2 cuisine, plus petite dimension = 1.67 | p. 14 3) Cuisine |
| `chambre.principale.surface.min` |  | min 12 m² | 11.7 | T2 chambre principale = 11.7 | p. 15 3) Chambre |

## Non évaluable (17)

| clé | condition | règle | mesure | détail | source |
|---|---|---|---|---|---|
| `varangue.surface.min` | typologie >= T3 ; fermée sur 3 côtés | min 9 m² |  | nombre de côtés fermés de la varangue non lu dans la planche (condition : typologie >= T3 ; fermée sur 3 côtés) | p. 6 1.4 |
| `varangue.surface.min` | typologie >= T3 ; fermée sur 2 côtés | min 12 m² |  | nombre de côtés fermés de la varangue non lu dans la planche (condition : typologie >= T3 ; fermée sur 2 côtés) | p. 6 1.4 |
| `varangue.continuite_sejour` |  | obligatoire True |  | pas d'évaluateur pour cette clé | p. 16 3) Varangue |
| `garde_corps.hauteur.min` | varangue ; allège béton | min 1.1 m |  | pas d'évaluateur pour cette clé | p. 16 3) Varangue |
| `garde_corps.opaque` |  | obligatoire True |  | pas d'évaluateur pour cette clé | p. 16 3) Varangue |
| `local_om.pied_immeuble.interdit` |  | interdit True |  | pas d'évaluateur pour cette clé | p. 11 2.7 |
| `local_om.revetement.hauteur.min` |  | min 1.8 m |  | hauteur de revêtement du local OM : second œuvre, pas dans une esquisse | p. 11 2.7 |
| `bureau_employe.seuil_logements` |  | min 100 logements |  | pas d'évaluateur pour cette clé | p. 12 2.9 |
| `lcr.acces_exterieur_direct` |  | obligatoire True |  | accès direct depuis l'extérieur du LCR (Salle d’activités + espace cuisine) : à relire sur le plan RDC | p. 12 2.10 |
| `sejour.relation.cuisine_varangue` |  | obligatoire True |  | pas d'évaluateur pour cette clé | p. 14 3) Séjour |
| `sdb.eclairage_ventilation_naturels` |  | obligatoire True |  | pas d'évaluateur pour cette clé | p. 15 3) Salle de bains et WC |
| `sdb.baignoire.longueur.min` | T3-T5 en étage | min 1.7 m |  | pas d'évaluateur pour cette clé | p. 15 3) Salle de bains et WC |
| `wc.par_niveau.duplex_a_partir_de_pieces` |  | min 5 pièces |  | pas d'évaluateur pour cette clé | p. 15 3) Salle de bains et WC |
| `sdb.douche.dimensions.min` | douche à l'italienne ; passage libre 0,70 | min [0.9, 1.3] m |  | pas d'évaluateur pour cette clé | p. 15 3) Douches à l'italienne |
| `chambre.dans_sejour.interdit` |  | interdit True |  | pas d'évaluateur pour cette clé | p. 16 3) Chambre |
| `chambre.double_equipement.a_partir_de` |  | min T4 |  | pas d'évaluateur pour cette clé | p. 16 3) Chambre |
| `bim.niveau` |  | obligatoire 2 |  | pas d'évaluateur pour cette clé | p. 8 1.5 d |

## Conforme (199)

| clé | condition | règle | mesure | détail | source |
|---|---|---|---|---|---|
| `varangue.surface.min` | typologie in [T1, T1bis, T2] ; fermée sur 2 ou 3 côtés | min 6 m² | 10.8 à 12.6 | 62 logements (T1, T1bis, T2) : Bât. A/101-T2, Bât. A/102-T1, Bât. A/103-T1, Bât. A/104-T1, Bât. A/105-T1, Bât. A/106-T1 … (+56) | p. 6 1.4 |
| `varangue.plus_petite_dimension.min` | typologie in [T1, T1bis, T2] | min 1.8 m | 2.85 | 62 logements (T1, T1bis, T2) : Bât. A/101-T2, Bât. A/102-T1, Bât. A/103-T1, Bât. A/104-T1, Bât. A/105-T1, Bât. A/106-T1 … (+56) | p. 6 1.4 |
| `varangue.surface.max` |  | max 14 m² | 10.8 à 12.6 | 62 logements (T1, T1bis, T2) : Bât. A/101-T2, Bât. A/102-T1, Bât. A/103-T1, Bât. A/104-T1, Bât. A/105-T1, Bât. A/106-T1 … (+56) | p. 7 1.4 |
| `hsp` |  | cible 2.5 m | 2.6 | HSP des pièces 2.6 m (hauteur d'étage [2.85]) | p. 10 2.4 |
| `stationnement.arbres_pour_places` | aires extérieures : 1 arbre pour 4 places | max 4 places | 1.5 | 21 arbres plantés pour 31 places aériennes = 1 arbre pour 1.5 places (le plan ne dit pas lesquels ombragent le parking) | p. 10 2.5 |
| `local_velos.surface.min` | par entrée ou groupe de bâtiment | min 6 m² | 10 à 13.36 | 3 éléments : Bât. A’ (sur parking)/local-velos-0-9, Bât. B’ (sur parking)/local-velos-0-9, Bât. A/annexe/Local vélos | p. 11 2.8 |
| `lcr.seuil_logements` |  | min 50 logements | 60 | 60 logements : LCR exigé (seuil 50) | p. 12 2.10 |
| `lcr.surface_par_logement` |  | cible 0.75 m² | 75 | LCR : Salle d’activités + espace cuisine = 75 m² pour 45.0 m² attendus | p. 12 2.10 |
| `cuisine.surface.min` | cuisine fermée | min 7 m² | 7.02 | T2 cuisine = 7.02 | p. 14 3) Cuisine |
| `cuisine.surface.min` | cuisine américaine (privilégiée) | min 5 m² | 7.02 | T2 cuisine = 7.02 | p. 14 3) Cuisine |

## Sans objet (260)

| clé | condition | règle | mesure | détail | source |
|---|---|---|---|---|---|
| `logement.surface_cible.T1bis.LLS` | collectif | cible 30 m² |  | produit LLS ≠ LLTS | p. 6 1.4 |
| `logement.surface_cible.T2B.LLS` | collectif | cible 50 m² |  | produit LLS ≠ LLTS | p. 6 1.4 |
| `logement.surface_cible.T2B.RPA` | collectif | cible 46 m² |  | produit RPA ≠ LLTS | p. 6 1.4 |
| `logement.surface_cible.T2V.PLS` | collectif | cible 52 m² |  | produit PLS ≠ LLTS | p. 6 1.4 |
| `logement.surface_cible.T2V.PSLA` | collectif | cible 52 m² |  | produit PSLA ≠ LLTS | p. 6 1.4 |
| `logement.surface_cible.T2V.LLI` | collectif | cible 52 m² |  | produit LLI ≠ LLTS | p. 6 1.4 |
| `logement.surface_cible.T3V.LLTS` | collectif (individuel : 70) | cible 70 m² |  | aucun T3 dans l'opération | p. 6 1.4 |
| `logement.surface_cible.T3V.LLS` | collectif (individuel : 70) | cible 70 m² |  | produit LLS ≠ LLTS | p. 6 1.4 |
| `logement.surface_cible.T3V.PLS` | collectif (individuel : 70) | cible 70 m² |  | produit PLS ≠ LLTS | p. 6 1.4 |
| `logement.surface_cible.T3V.PSLA` | collectif (individuel : 65) | cible 65 m² |  | produit PSLA ≠ LLTS | p. 6 1.4 |
| `logement.surface_cible.T3V.LLI` | collectif | cible 75 m² |  | produit LLI ≠ LLTS | p. 6 1.4 |
| `logement.surface_cible.T4V.LLTS` | collectif (individuel : 80) | cible 80 m² |  | aucun T4 dans l'opération | p. 6 1.4 |
| `logement.surface_cible.T4V.LLS` | collectif (individuel : 80) | cible 80 m² |  | produit LLS ≠ LLTS | p. 6 1.4 |
| `logement.surface_cible.T4V.PLS` | collectif (individuel : 80) | cible 80 m² |  | produit PLS ≠ LLTS | p. 6 1.4 |
| `logement.surface_cible.T4V.PSLA` | collectif (individuel : 75) | cible 75 m² |  | produit PSLA ≠ LLTS | p. 6 1.4 |
| `logement.surface_cible.T4V.LLI` | collectif | cible 85 m² |  | produit LLI ≠ LLTS | p. 6 1.4 |
| `logement.surface_cible.T5V.LLTS` | individuel seulement | cible 95 m² |  | aucun T5 dans l'opération | p. 6 1.4 |
| `logement.surface_cible.T5V.LLS` | individuel seulement | cible 95 m² |  | produit LLS ≠ LLTS | p. 6 1.4 |
| `logement.surface_cible.T5V.PLS` | individuel seulement | cible 95 m² |  | produit PLS ≠ LLTS | p. 6 1.4 |
| `logement.surface_cible.T5V.PSLA` | individuel seulement | cible 85 m² |  | produit PSLA ≠ LLTS | p. 6 1.4 |
| `logement.surface_cible.T5V.LLI` | collectif | cible 100 m² |  | produit LLI ≠ LLTS | p. 6 1.4 |
| `varangue.plus_petite_dimension.min` | typologie >= T3 | min 2.0 m |  | aucun logement concerné par « typologie >= T3 » | p. 6 1.4 |
| `cuisine.surface.min` | cuisine fermée | min 7 m² |  | 59 logements (T1, T1bis) : Bât. A/102-T1, Bât. A/103-T1, Bât. A/104-T1, Bât. A/105-T1, Bât. A/106-T1, Bât. A/202-T1 … (+53) | p. 14 3) Cuisine |
| `cuisine.largeur.min` |  | min 2.12 m |  | 59 logements (T1, T1bis) : Bât. A/102-T1, Bât. A/103-T1, Bât. A/104-T1, Bât. A/105-T1, Bât. A/106-T1, Bât. A/202-T1 … (+53) | p. 14 3) Cuisine |
| `cuisine.surface.min` | cuisine américaine (privilégiée) | min 5 m² |  | 59 logements (T1, T1bis) : Bât. A/102-T1, Bât. A/103-T1, Bât. A/104-T1, Bât. A/105-T1, Bât. A/106-T1, Bât. A/202-T1 … (+53) | p. 14 3) Cuisine |
| `wc.independant.a_partir_de_pieces` | logements > 2 pièces | min 3 pièces |  | aucun logement de 3 pièces ou plus | p. 15 3) Salle de bains et WC |
| `chambre.principale.surface.min` |  | min 12 m² |  | 59 logements (T1, T1bis) : Bât. A/102-T1, Bât. A/103-T1, Bât. A/104-T1, Bât. A/105-T1, Bât. A/106-T1, Bât. A/202-T1 … (+53) | p. 15 3) Chambre |
| `chambre.autre.surface.min` |  | min 10 m² |  | aucun logement à plus d'une chambre | p. 16 3) Chambre |
