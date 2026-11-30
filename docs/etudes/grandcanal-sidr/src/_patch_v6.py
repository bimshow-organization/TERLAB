# Génère build_report_gc_v6.py à partir de build_report_gc_v4.py (jetable, rejouable) : page A.16 « scénario max » (R+2 + combles, décisions du 04/11), points restants en A.17.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
s = open(os.path.join(HERE, 'build_report_gc_v4.py'), encoding='utf-8').read()
Q = chr(92) + chr(39)          # apostrophe échappée telle qu'elle figure dans les chaînes du générateur
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)

rep("# Rapport Grand Canal AX 255 + 256 (SIDR) — VERSION 3 (31/10/2026) : projet rdc7 (24 logements) habillé « style unique monopente ».",
    "# Rapport Grand Canal AX 255 + 256 (SIDR) — VERSION 6 (04/11/2026) : v5 (projet rdc11, 22 logements, idéal R+2) + page A.16 « scénario max » (R+2 + combles, scenario_max.py).\n"
    "# Généré par _patch_v6.py depuis build_report_gc_v4.py. Commande : python -I -X utf8 src/build_report_gc_v6.py --ver=v6 --planche=C:/GITHUB/code-runner/docs/bve-pro/planches/grandcanal-v47r-rapport5\n"
    "#   --projet=C:/GITHUB/code-runner/data/projets/p_grandcanalv47rap11.json --mesures-dir=C:/GITHUB/code-runner/docs/bve-pro/planches/grandcanal-v47r-rdc11 --mesures=mesures-RDC2.json --choix=src/choix_v5.json")
rep("VER = arg('ver', 'v4')", "VER = arg('ver', 'v6')")

# ── calcul du scénario max ──
rep("plain_pied = nlog_rdc = sum(", "import scenario_max as SM\n_scx = D.Scen(D.PL); MX = SM.calcul(_scx, rules); BX, BX0 = SM.bilan(MX, _scx)\n"
    "assert BX0['n'] == N and BX0['req'] == need, ('scénario max : base incohérente', BX0, N, need)\n"
    "open(os.path.join(OUT, 'coupes_max.svg'), 'w', encoding='utf-8').write(SM.svg_coupes(MX))\n"
    "print('max', {f: (b['n'], b['T'], b['req'], b['deficit']) for f, b in BX.items()})\nplain_pied = nlog_rdc = sum(")

# ── renvois A.16 → A.17 ──
rep("Les données manquantes sont listées en A.16.", "Les données manquantes sont listées en A.17.")
rep("elle figure en A.16 comme « à valider ».", "elle figure en A.17 comme « à valider ».")
rep("Les alertes du moteur de plans sont en A.16.", "Les alertes du moteur de plans sont en A.17.")
rep("# ── A.16 points restants", "# ── A.17 points restants")
rep("P.append(page('A.16', 'Points restants", "P.append(page('A.17', 'Points restants")

# ── couverture et A.1 : deux scénarios ──
rep("· R+2 · @@npl@@ places sur @@need@@ requises</dd>", "· R+2 · @@npl@@ places sur @@need@@ requises (scénario idéal R+2) · scénario max R+2 + combles : @@nmax@@ logements (A.16)</dd>")
rep("npl=NPL, need=need)\nP.append(cover)", "npl=NPL, need=need, nmax=BX['lucarnes']['n'])\nP.append(cover)")
rep("(une pour les T1 et T2).</p>'", "(une pour les T1 et T2). Deux scénarios sont demandés : <b>max</b> (PLU et PPRN, sans la limite communale de R+2) et <b>idéal R+2</b>. Ce dossier développe l" + Q + "idéal R+2 ; le scénario max (R+2 + combles) est estimé en A.16.</p>'")
rep("<h3>Décisions de l" + Q + "architecte (20 – 31/10)</h3>", "<h3>Décisions de l" + Q + "architecte (20/10 – 04/11)</h3>")
rep("0 logement accessible sans escalier accepté (point de vigilance, A.15).</li></ul></div>'",
    "0 logement accessible sans escalier accepté (point de vigilance, A.15).</li><li><b>Scénario max</b> (04/11) : combles en niveau en plus, deux pans + lucarnes comparé au mansart, coursive des combles à l" + Q + "air libre ; déficit de places chiffré seulement (A.16).</li></ul></div>'")
rep("<h3>Chiffres clés du scénario retenu</h3>", "<h3>Chiffres clés du scénario idéal R+2</h3>")
rep("'<div class=\"card\"><b class=t>Écarts et vigilances</b>", "'<div class=\"card\"><b class=t>Scénario max (A.16)</b>@@nmax@@ logements estimés (R+2 + combles, +@@amax@@) ; @@reqmax@@ places requises pour @@npl@@ posées : déficit de @@defmax@@ ; ascenseur obligatoire.</div>'\n    '<div class=\"card\"><b class=t>Écarts et vigilances</b>")
rep("N=N, d=f1(N / (lot / 10000)), s=sep(shab), a=nT['T1']", "nmax=BX['lucarnes']['n'], amax=BX['lucarnes']['ajout'], reqmax=BX['lucarnes']['req'], defmax=BX['lucarnes']['deficit'], N=N, d=f1(N / (lot / 10000)), s=sep(shab), a=nT['T1']")

# ── page A.16 scénario max ──
PAGE = open(os.path.join(HERE, 'page_max.py'), encoding='utf-8').read()
rep("# ── A.17 points restants", PAGE + "\n# ── A.17 points restants")

# ── A.17 : décisions du 04/11 et vigilances du max ──
rep("'<li><b>Devis 26-07</b> non confirmé accepté.</li>']", "'<li><b>Devis 26-07</b> non confirmé accepté.</li>',\n"
    "  '<li><b>Scénario max</b> : lucarnes non définies au PLU (ponctuelles, au plus la moitié de la façade) ; hauteur mesurée depuis le point le plus bas du terrain naturel d' + chr(39) + 'emprise (Ub 2.1.1) à vérifier par bâtiment ; déficit de places ; plans des combles non dessinés (A.16).</li>']")
rep("'<li>31/10 : le sas ne s' + chr(39) + 'ouvre jamais contre une place ; l' + chr(39) + 'isolement du parking devient une règle du moteur.</li></ul></div>'",
    "'<li>31/10 : le sas ne s' + chr(39) + 'ouvre jamais contre une place ; l' + chr(39) + 'isolement du parking devient une règle du moteur.</li>'\n"
    "  '<li>04/11 : scénario max = R+2 + combles en niveau en plus, B3 monté, deux pans + lucarnes (toit arrêté au mur côté accès, coursive à l' + chr(39) + 'air libre, lucarnes-portes) comparé au mansart ; déficit de places chiffré seulement.</li></ul></div>'")
rep("<h3>Journal des décisions (28 – 30/10)</h3>", "<h3>Journal des décisions (28/10 – 04/11)</h3>")

open(os.path.join(HERE, 'build_report_gc_v6.py'), 'w', encoding='utf-8', newline='\n').write(s)
print('ok build_report_gc_v6.py')
