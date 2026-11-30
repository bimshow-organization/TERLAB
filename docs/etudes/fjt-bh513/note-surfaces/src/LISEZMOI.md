# Note « Simulation des surfaces » (16/11/2026)

Réponse à la présentation Konseyali du 11/11/2026 (3 scénarios de réduction des surfaces). Depuis `C:\GITHUB\code-runner` :

1. `node --no-warnings <ici>/surfaces.mjs <rapport.json>` : lit `data/projets/p_fjtbh513final.json`, écrit `p_fjtbh513surf{p0,s1,s2,s3}.json` (logements rétrécis autour du noyau, bouts raccordés fixes, compositions figées réécrites). `p_fjtbh513surfref.json` = copie du final (id changé).
2. Pour chaque cas : `node --no-warnings tools/city/pieces-projet.mjs p_fjtbh513surf<k> --out=docs/bve-pro/planches/standre-bh513-fjt-surf-<k> --source=docs/bve-pro/planches/standre-bh513-fjt-final --config=tools/city/sonde-bve-collectif.fjt-bh513-final.json --no-situation` (le cas p0 sort dans `…-surf-prog`).
3. `node --no-warnings <ici>/metrics.mjs <metrics.json>` puis `node --no-warnings <ici>/note.mjs <metrics.json> C:/GITHUB/TERLAB/docs/etudes/fjt-bh513/note-surfaces` → PDF A3 + aperçus.

Les T1 « sans entrée » de la page 2 sont dessinés par `note.mjs` (le moteur BVE n'a pas cette recette : il refuse les T1 sous 20 m², séjour < 14 m²).
