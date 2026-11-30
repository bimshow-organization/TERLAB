# patch_types_poc.py — intègre les plans « logements types » au tracé du POC dans la page A.11, SANS toucher au rapport existant.
# Il lit build_report_gc.py, applique les remplacements en mémoire, écrit src/_build_report_gc_v2.py (jetable) et l'exécute :
#   report/rapport-v2.html + report/rapport-grandcanal-v2.pdf   (rapport-grandcanal.pdf et rapport.html ne sont pas modifiés).
# Prérequis : node src/types_poc.mjs && node src/svg2png.mjs 2 report/assets-types/types-a11.svg   (images dans report/assets-types/)
# Usage : python -I -X utf8 src/patch_types_poc.py [--dry]
import os, sys, re, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'build_report_gc.py'), encoding='utf-8').read()

def rep(a, b):
    global src
    if src.count(a) != 1: raise SystemExit('motif introuvable ou multiple (%d) : %s' % (src.count(a), a[:70]))
    src = src.replace(a, b)

# 1. le bloc « Logements types » : une seule image 2 × 2 issue de types_poc.mjs
rep('<div class="types4">%s%s%s%s</div>', '<div class="types4poc">%s%s%s%s</div>')
rep("*['<figure><img src=\"assets/pieces/appartement-%s.svg\"><figcaption>%s</figcaption></figure>' % (k, k) for k in ('T1', 'T2', 'T3', 'T4')]",
    "'<img src=\"assets-types/types-a11.png\">', '', '', ''")
# 2. la note : plus de cartouche moteur trompeur
a = src.index('<p class=note>Plans des cellules du moteur houseg')
b = src.index('</p></div></div>', a)
src = src[:a] + ("<p class=note>Plans des logements T1 (extrémité), T2, T3 et T4 de l\\'opération, tracés d\\'après les exports bimshow-house de BVE.Logements (Bât. B1 et B2, R+1), au tracé du POC « création collectif » : "
                 "mobilier houseg, baies, portes, cotes, chemins d\\'air de l\\'alizé (flux-rtaa). Surfaces à l\\'axe, SHAB du projet : 35,3 · 55,8 · 70,6 · 83,2 m² en moyenne (cibles SIDR 35 · 54 · 68 · 81). "
                 "Planche A3 complète (variantes d\\'extrémité) : report/assets-types/planche-logements-types-A3.png.") + src[b:]
# 3. CSS additionnel
rep("CSS = open(os.path.join(HERE, 'css_gc.css'), encoding='utf-8').read()",
    "CSS = open(os.path.join(HERE, 'css_gc.css'), encoding='utf-8').read() + '.types4poc img{display:block;margin:0 auto;max-height:205mm;max-width:100%;width:auto;border:none}'")
# 4. sorties à côté des originales
rep("html_path = os.path.join(OUT, 'rapport.html')", "html_path = os.path.join(OUT, 'rapport-v2.html')")
rep("pdf = os.path.join(OUT, 'rapport-grandcanal.pdf')", "pdf = os.path.join(OUT, 'rapport-grandcanal-v2.pdf')")
rep("pdf = os.path.join(OUT, 'rapport-grandcanal-%s.pdf' % datetime.datetime.now().strftime('%H%M'))", "pdf = os.path.join(OUT, 'rapport-grandcanal-v2-%s.pdf' % datetime.datetime.now().strftime('%H%M'))")

tmp = os.path.join(HERE, '_build_report_gc_v2.py')
open(tmp, 'w', encoding='utf-8').write(src)
print('généré :', tmp)
if '--dry' not in sys.argv:
    subprocess.run([sys.executable, '-I', '-X', 'utf8', tmp], check=True, cwd=os.path.dirname(HERE))
