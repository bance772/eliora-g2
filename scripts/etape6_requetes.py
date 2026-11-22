#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ÉLIORA - Groupe G2 - Étape 6 (3/3) : exécution des requêtes SPARQL des questions de compétence

Charge dans un même graphe :
    graph/donnees_g2.ttl              (publications, mots-clés, alignements)
    graph/referentiels_extraits.ttl   (hiérarchies AGROVOC / NALT / NCBITaxon extraites)
    thesaurus/thesaurus_g2_v*.ttl     (thésaurus G2, dernière version)
puis exécute chaque requête graph/sparql/QCxx_*.rq et écrit :
    graph/resultats/QCxx_*.csv        (résultat complet)
    graph/resultats/resultats.md      (synthèse : nombre de lignes et 10 premières lignes)

Les mêmes requêtes fonctionnent telles quelles dans Fuseki ou GraphDB après chargement
des mêmes fichiers.

Utilisation : python scripts/etape6_requetes.py
"""

import argparse
import csv
import time
from pathlib import Path

from rdflib import Graph


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--requetes", default="graph/sparql")
    p.add_argument("--sortie", default="graph/resultats")
    args = p.parse_args()

    g = Graph()
    fichiers = ["graph/donnees_g2.ttl", "graph/referentiels_extraits.ttl"]
    thes = sorted(Path("thesaurus").glob("thesaurus_g2_v*.ttl"))
    if thes:
        fichiers.append(str(thes[-1]))
    for f in fichiers:
        if Path(f).exists():
            g.parse(f, format="turtle")
            print(f"chargé : {f}")
        else:
            print(f"absent : {f} (les requêtes qui en dépendent seront vides)")
    print(f"{len(g)} triplets au total\n")

    sortie = Path(args.sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    md = ["# Étape 6 - Résultats des requêtes SPARQL (questions de compétence)", "",
          f"*Graphe interrogé : {', '.join(fichiers)} ({len(g)} triplets). "
          "Généré par `scripts/etape6_requetes.py`.*", ""]
    for rq in sorted(Path(args.requetes).glob("QC*.rq")):
        texte = rq.read_text(encoding="utf-8")
        question = next((l.lstrip("# ").strip() for l in texte.splitlines() if l.startswith("#")), rq.stem)
        t0 = time.time()
        try:
            res = g.query(texte)
            vars_ = [str(v) for v in res.vars]
            lignes = [["" if x is None else str(x) for x in row] for row in res]
            erreur = None
        except Exception as e:  # noqa: BLE001
            vars_, lignes, erreur = [], [], str(e)
        duree = time.time() - t0
        with open(sortie / (rq.stem + ".csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(vars_)
            w.writerows(lignes)
        print(f"{rq.stem:<45} {len(lignes):>5} lignes ({duree:.1f} s)" + (f"  ERREUR : {erreur}" if erreur else ""))
        md += [f"## {rq.stem}", "", f"**{question}**", "",
               f"Requête : `graph/sparql/{rq.name}` · {len(lignes)} lignes · résultat complet : "
               f"`graph/resultats/{rq.stem}.csv`", ""]
        if erreur:
            md += [f"Erreur : `{erreur}`", ""]
        elif lignes:
            md.append("| " + " | ".join(vars_) + " |")
            md.append("|" + "---|" * len(vars_))
            for l in lignes[:10]:
                md.append("| " + " | ".join(x.replace("|", "/")[:70] for x in l) + " |")
            md.append("")
        else:
            md += ["*Aucun résultat.*", ""]
    (sortie / "resultats.md").write_text("\n".join(md), encoding="utf-8")
    print(f"\nSynthèse : {sortie / 'resultats.md'}")


if __name__ == "__main__":
    main()
