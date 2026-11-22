#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ÉLIORA - Groupe G2 - Étape 8 : 5 exemples de balisage JSON-LD schema.org

L'énoncé demande, pour 5 publications, le bloc JSON-LD (schema.org) que la page publique
de ProGRES devrait contenir pour être moissonnée par Google Scholar, OpenAlex, etc.
Les sujets (« about ») renvoient aux concepts AGROVOC / NALT / NCBI Taxonomy alignés à
l'étape 5 : c'est ce qui relie la page au web de données.

Choix des 5 publications : une par discipline ProGRES du G2, avec un DOI et le plus grand
nombre de mots-clés alignés (exact ou variante).

Sorties :
    graph/jsonld/G2-xxx.jsonld       un fichier par publication
    graph/jsonld/exemple_page.html   comment insérer le bloc dans une page web
Utilisation : python scripts/etape8_jsonld.py
"""

import argparse
import json
from pathlib import Path

import pandas as pd

ENSEMBLES = {
    "AGROVOC": ("AGROVOC", "https://agrovoc.fao.org"),
    "NALT": ("NAL Thesaurus", "https://lod.nal.usda.gov/nalt"),
    "NCBITaxon": ("NCBI Taxonomy", "https://www.ncbi.nlm.nih.gov/taxonomy"),
}
TYPES = {"article": "ScholarlyArticle", "communication": "ScholarlyArticle",
         "thèse": "Thesis", "these": "Thesis", "prépublication": "ScholarlyArticle"}


def lire(chemin):
    with open(chemin, encoding="utf-8-sig") as f:
        sep = ";" if f.readline().count(";") > 1 else ","
    return pd.read_csv(chemin, sep=sep, dtype=str, encoding="utf-8-sig").fillna("")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--corpus", default="data/clean/corpus_G2_propre.csv")
    p.add_argument("--motscles", default="data/clean/publication_motcle.csv")
    p.add_argument("--alignements", default="thesaurus/alignements/alignements_auto.csv")
    p.add_argument("--sortie", default="graph/jsonld")
    args = p.parse_args()

    corpus, pm, al = lire(args.corpus), lire(args.motscles), lire(args.alignements)
    al = al.set_index("mot_cle")

    def sujets(pid):
        res = []
        for mc in pm.loc[pm["id_publication"] == pid, "mot_cle"]:
            if mc not in al.index:
                continue
            ligne = al.loc[mc]
            for r in ("AGROVOC", "NALT", "NCBITaxon"):
                if ligne.get(f"{r}_niveau") in ("exact", "variante") and ligne.get(f"{r}_uri"):
                    res.append((mc, r, ligne[f"{r}_uri"], ligne.get(f"{r}_libelle", "")))
                    break   # un seul concept par mot-clé, dans l'ordre AGROVOC > NALT > NCBI
        return res

    corpus["nb_alignes"] = corpus["id_publication"].map(lambda x: len(sujets(x)))
    candidats = corpus[(corpus["doi"] != "") & (corpus["nb_alignes"] > 0)]
    choix = (candidats.sort_values("nb_alignes", ascending=False)
             .groupby("discipline").head(1).head(5))
    if len(choix) < 5:   # compléter si une discipline n'a pas de candidat
        reste = candidats[~candidats["id_publication"].isin(choix["id_publication"])]
        choix = pd.concat([choix, reste.sort_values("nb_alignes", ascending=False).head(5 - len(choix))])

    sortie = Path(args.sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    resume = []
    for _, pub in choix.iterrows():
        pid = pub["id_publication"]
        revue = pub["revue"].split(" : ")[0].strip()
        bloc = {
            "@context": "https://schema.org",
            "@type": TYPES.get(pub["type"], "ScholarlyArticle"),
            "@id": f"https://eliora.ujkz.bf/data/g2/pub/{pid}",
            "url": pub["url"],
            "headline": pub["titre"][:110],
            "name": pub["titre"],
            "abstract": pub["resume"],
            "datePublished": pub["annee"],
            "genre": pub["discipline"],
            "identifier": {"@type": "PropertyValue", "propertyID": "DOI", "value": pub["doi"]},
            "sameAs": f"https://doi.org/{pub['doi']}",
            "isPartOf": {"@type": "Periodical", "name": revue} if revue else None,
            "author": [{"@type": "Person", "identifier": a.strip()}
                       for a in pub.get("id_auteurs", "").split(";") if a.strip()],
            "sourceOrganization": {"@type": "CollegeOrUniversity",
                                   "name": "Université Joseph KI-ZERBO",
                                   "address": {"@type": "PostalAddress", "addressLocality": "Ouagadougou",
                                               "addressCountry": "BF"}},
            "keywords": [k for k in pm.loc[pm["id_publication"] == pid, "mot_cle"]],
            "about": [{"@type": "DefinedTerm", "@id": uri, "name": lib or mc, "termCode": uri.rsplit("/", 1)[-1],
                       "inDefinedTermSet": {"@type": "DefinedTermSet", "name": ENSEMBLES[r][0],
                                            "url": ENSEMBLES[r][1]}}
                      for mc, r, uri, lib in sujets(pid)],
            "isAccessibleForFree": True,
        }
        bloc = {k: v for k, v in bloc.items() if v not in (None, "", [])}
        (sortie / f"{pid}.jsonld").write_text(json.dumps(bloc, ensure_ascii=False, indent=2), encoding="utf-8")
        resume.append((pid, pub["discipline"], len(bloc.get("about", [])), pub["titre"][:70]))
        print(f"{pid} ({pub['discipline']}) : {len(bloc.get('about', []))} sujets alignés - {pub['titre'][:60]}")

    premier = (sortie / f"{resume[0][0]}.jsonld").read_text(encoding="utf-8")
    html = f"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>{choix.iloc[0]['titre'][:80]} - ProGRES</title>
  <!-- Bloc à insérer dans l'en-tête de chaque page de publication ProGRES :
       il décrit la publication avec le vocabulaire schema.org, compris par
       Google Scholar, Google Dataset Search, OpenAlex et les moissonneurs du web. -->
  <script type="application/ld+json">
{premier}
  </script>
</head>
<body>
  <p>Page de détail de la publication (contenu actuel de ProGRES).</p>
</body>
</html>
"""
    (sortie / "exemple_page.html").write_text(html, encoding="utf-8")
    print(f"\n{len(resume)} fichiers JSON-LD et exemple_page.html écrits dans {sortie}")
    print("Vérification conseillée : copier un fichier dans https://validator.schema.org")


if __name__ == "__main__":
    main()
