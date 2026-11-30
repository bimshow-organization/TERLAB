// FJT Mille Roches — indice V2 : cellules de studio et surfaces NETTES (méthode « cellule type calculée »)
// Hypothèses de murs (à confirmer par Mathias, affichées dans le dossier) :
//   séparatif entre logements 0,18 m (voile béton, acoustique) : la largeur aux axes perd 0,18 m ;
//   mur côté coursive 0,20 m et mur de façade côté terrasse 0,20 m, posés à cheval sur les limites de la bande : la profondeur aux axes perd 0,20 m ;
//   cloisons de la salle d'eau (0,07 m) et gaine technique : déduction forfaitaire par typologie (DEDUCTION), recalée sur les plans dessinés.
export const MURS = { separatif: 0.18, facades: 0.20 };
export const DEDUCTION = { T1s: 0.5, T1: 0.6, T1bis: 0.7 };
export const TRAME = 0.30;

// Programme v2 SEMAC (30/11/2026) : SHAB cible nette par typologie (code interne : T1s = T1 16 m², T1 = T1 25 m², T1bis = T1 bis 30 m²)
export const PROG_V2 = {
  T1s: { libelle: 'T1 16 m²', n: 50, shab: 16 },
  T1: { libelle: 'T1 25 m²', n: 7, shab: 25 },
  T1bis: { libelle: 'T1 bis 30 m²', n: 3, shab: 30 },
};
export const TERRASSE = { aire: 4, profondeurMin: 1.5 };

// D = profondeur du logement aux axes (face coursive → façade terrasse) ; terrasse = profondeur de la terrasse couverte
export const CELLULES = {
  etroite: { titre: 'étroite (sans entrée, salle d’eau côté coursive)', D: 5.70, terrasse: 1.50, sdbFacade: false },
  etroiteH2: { titre: 'étroite calée sur la lame des T1 hybrides (6,49 m terrasse comprise)', D: 4.99, terrasse: 1.50, sdbFacade: false },
  etroiteLoggia: { titre: 'étroite à loggia intégrée de 6 m² (cahier SEMAC 2023), profondeur de la lame des T1 hybrides', D: 7.13, terrasse: 0, loggia: { w: 2.12, d: 2.86 }, sdbFacade: false },
  kairos: { titre: 'Kairos compacte (salle d’eau en façade, pièce en L)', D: 4.50, terrasse: 1.50, sdbFacade: true },
};

const r2 = v => Math.round(v * 100) / 100;
export const nette = (cel, W, typo) => r2((W - MURS.separatif) * (cel.D - MURS.facades) - (DEDUCTION[typo] || 0.5) - (cel.loggia ? (cel.loggia.w + MURS.facades) * cel.loggia.d : 0));   // loggia dans l'enveloppe : terrasse + mur qui la ferme côté logement
/** Plus petite largeur aux axes, multiple de la trame, dont la SHAB nette atteint la cible (sans tolérance). */
export function largeurPour(cel, cible, typo) {
  const t = typo || Object.keys(PROG_V2).find(k => PROG_V2[k].shab === cible);
  for (let W = TRAME * 6; W < 15; W = r2(W + TRAME)) if (nette(cel, W, t) >= cible - 1e-9) return W;
  throw new Error('largeur introuvable');
}
/** Terrasse : sur toute la largeur du logement, 1,50 m de profondeur minimum ; aire ≥ 4 m². */
export const terrasse = (cel, W) => ({ largeur: W - MURS.separatif, profondeur: cel.terrasse, aire: r2((W - MURS.separatif) * cel.terrasse) });

if (process.argv[1] && process.argv[1].endsWith('cellules.mjs')) {
  for (const [k, cel] of Object.entries(CELLULES)) {
    console.log('==', k, cel.titre, 'D', cel.D);
    for (const [t, p] of Object.entries(PROG_V2)) { const W = largeurPour(cel, p.shab, t); const te = terrasse(cel, W);
      console.log('  ', p.libelle.padEnd(14), 'largeur axes', W, '| aux axes', r2(W * cel.D), '| nette', nette(cel, W, t), '| terrasse', te.aire, 'm²', te.aire < TERRASSE.aire ? '(< 4 m²)' : ''); }
    const front = Object.entries(PROG_V2).reduce((s, [t, p]) => s + p.n * largeurPour(cel, p.shab, t), 0);
    console.log('   façade cumulée des 60 logements', r2(front), 'm');
  }
}
