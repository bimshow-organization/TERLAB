#!/usr/bin/env python3
"""TERLAB — vérifie que chaque fichier de plu-sources/ est bien le PLU de la commune annoncée par son nom.

Le code INSEE d'un fichier a déjà été faux (téléchargement numéroté à la suite, table décalée) : le nom ne prouve
rien, le CONTENU oui. Pour chaque PDF (et *_FULL_TEXT.txt), on compte les mentions des 24 communes dans les premières
pages et on compare au code porté par le nom de fichier (table officielle INSEE ci-dessous).

Usage : python -I -X utf8 scripts/verifier_plu_sources.py [--dossier plu-sources] [--pages 6] [--renommer]
Code retour 1 si un fichier ne correspond pas. `--renommer` propose les noms corrigés (`{insee}_{slug}_{suite}`),
sans rien déplacer ; ajouter `--appliquer` pour renommer réellement.
"""
import argparse, re, sys, unicodedata
from pathlib import Path

# Table OFFICIELLE (geo.api.gouv.fr, département 974). Ne jamais la recopier d'ailleurs sans la recontrôler.
INSEE = {
    "97401": "Les Avirons", "97402": "Bras-Panon", "97403": "Entre-Deux", "97404": "L'Étang-Salé",
    "97405": "Petite-Île", "97406": "La Plaine-des-Palmistes", "97407": "Le Port", "97408": "La Possession",
    "97409": "Saint-André", "97410": "Saint-Benoît", "97411": "Saint-Denis", "97412": "Saint-Joseph",
    "97413": "Saint-Leu", "97414": "Saint-Louis", "97415": "Saint-Paul", "97416": "Saint-Pierre",
    "97417": "Saint-Philippe", "97418": "Sainte-Marie", "97419": "Sainte-Rose", "97420": "Sainte-Suzanne",
    "97421": "Salazie", "97422": "Le Tampon", "97423": "Les Trois-Bassins", "97424": "Cilaos",
}

def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()

def slug(nom):
    return norm(nom).replace(" ", "-")

# Motifs de recherche : « le port » est ambigu (« le port de… »), on exige « commune du port », « ville du port » ou « le port » en titre
PATTERNS = {
    "97407": [r"commune du port\b", r"ville du port\b", r"\ble port\b"],
}

def compte(texte):
    t = norm(texte)
    res = {}
    for code, nom in INSEE.items():
        sans_article = re.sub(r"^(les|le|la|l) ", "", norm(nom))   # « Commune du Tampon », « PLU des Avirons »
        pats = PATTERNS.get(code) or [r"\b" + re.escape(sans_article) + r"\b"]
        # « Saint-Paul » ne doit pas compter dans « Saint-Paul-lès… » : le découpage par mots suffit ici
        res[code] = sum(len(re.findall(p, t)) for p in pats)
    return res

def texte_debut(chemin, pages):
    if chemin.suffix.lower() == ".pdf":
        import fitz
        d = fitz.open(chemin)
        return "\n".join(d[i].get_text() for i in range(min(pages, d.page_count)))
    return chemin.read_text(encoding="utf8", errors="ignore")[:400000]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dossier", default="plu-sources")
    ap.add_argument("--pages", type=int, default=6)
    ap.add_argument("--renommer", action="store_true")
    ap.add_argument("--appliquer", action="store_true")
    a = ap.parse_args()
    dossier = Path(a.dossier)
    mauvais = 0
    for f in sorted(dossier.iterdir()):
        if f.suffix.lower() not in (".pdf", ".txt") or f.name in ("INVENTAIRE.txt",) or f.name.startswith("SCOT"):
            continue
        m = re.match(r"(97\d{3})_", f.name)
        code_nom = m.group(1) if m else None
        try:
            c = compte(texte_debut(f, a.pages))
        except Exception as e:
            print(f"?  {f.name} : illisible ({e})"); continue
        meilleur = max(c, key=c.get)
        top = c[meilleur]
        second = sorted(c.values())[-2]
        sur = top >= 3 and top >= 2 * max(second, 1)
        ok = code_nom == meilleur
        etat = "OK " if ok and sur else ("?? " if not sur else "XX ")
        if etat != "OK ": mauvais += 1
        print(f"{etat}{f.name:48s} nom={code_nom}({INSEE.get(code_nom,'?')}) contenu={meilleur}({INSEE[meilleur]}) mentions={top} (2e={second})")
        if a.renommer and sur and not ok:
            suite = re.sub(r"^97\d{3}_", "", f.name)
            for s in (slug(n) for n in INSEE.values()):                 # retire l'ancien nom de commune
                if suite.lower().startswith(s + "_"):
                    suite = suite[len(s) + 1:]
                    break
            neuf = f"{meilleur}_{slug(INSEE[meilleur])}_{suite}"
            print(f"     -> {neuf}")
            if a.appliquer: f.rename(f.with_name(neuf))
    sys.exit(1 if mauvais else 0)

if __name__ == "__main__":
    main()
