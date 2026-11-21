#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ÉLIORA - Groupe G2 - Étape 5 : accord inter-annotateurs et précision de l'alignement automatique

Compare annotation_A.csv et annotation_B.csv (mêmes 200 propositions, jugées séparément) :
  - kappa de Cohen sur les 5 catégories (exact, proche, plus_large, plus_etroit, faux) ;
  - kappa sur la décision binaire « correspondance acceptable » (tout sauf « faux ») ;
  - précision de l'approche automatique, par ressource et par niveau (exact / variante / partiel),
    calculée sur les cas où les deux annotateurs sont d'accord ;
  - liste des désaccords, à trancher ensemble.

Utilisation (depuis la racine du dépôt) :
    python scripts/etape5_kappa.py
Sortie : thesaurus/alignements/accord_annotateurs.md et desaccords.csv
"""

import argparse
from pathlib import Path

import pandas as pd

CATEGORIES = ["exact", "proche", "plus_large", "plus_etroit", "faux"]
SKOS = {"exact": "skos:exactMatch", "proche": "skos:closeMatch",
        "plus_large": "skos:broadMatch", "plus_etroit": "skos:narrowMatch"}


def lire(chemin):
    df = pd.read_csv(chemin, sep=";", comment="#", dtype=str, encoding="utf-8-sig").fillna("")
    df["jugement"] = (df["jugement"].str.strip().str.lower()
                      .str.replace("é", "e").str.replace(" ", "_").str.replace("-", "_"))
    inconnus = df.loc[~df["jugement"].isin(CATEGORIES + [""]), ["id", "jugement"]]
    if len(inconnus):
        print(f"⚠️ {chemin.name} : valeurs inconnues :\n{inconnus.to_string(index=False)}")
    return df


def kappa(a, b, categories):
    n = len(a)
    if n == 0:
        return float("nan"), float("nan")
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((list(a).count(c) / n) * (list(b).count(c) / n) for c in categories)
    return po, (po - pe) / (1 - pe) if pe < 1 else 1.0


def interpretation(k):
    # Échelle de Landis et Koch (1977)
    for seuil, txt in ((0.81, "presque parfait"), (0.61, "substantiel"), (0.41, "modéré"),
                       (0.21, "faible"), (0.0, "léger")):
        if k >= seuil:
            return txt
    return "inférieur au hasard"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dossier", default="thesaurus/alignements")
    args = p.parse_args()
    d = Path(args.dossier)

    A, B = lire(d / "annotation_A.csv"), lire(d / "annotation_B.csv")
    m = A.merge(B[["id", "jugement", "commentaire"]], on="id", suffixes=("_A", "_B"))
    complets = m[(m["jugement_A"] != "") & (m["jugement_B"] != "")]
    print(f"{len(complets)} propositions jugées par les deux annotateurs (sur {len(m)}).")

    po5, k5 = kappa(complets["jugement_A"], complets["jugement_B"], CATEGORIES)
    binA = complets["jugement_A"].ne("faux").map({True: "ok", False: "faux"})
    binB = complets["jugement_B"].ne("faux").map({True: "ok", False: "faux"})
    po2, k2 = kappa(binA, binB, ["ok", "faux"])

    accord = complets[complets["jugement_A"] == complets["jugement_B"]].copy()
    accord["correct"] = accord["jugement_A"].ne("faux")

    def prec(g):
        return f"{g['correct'].mean() * 100:.1f} % (n={len(g)})"

    md = [
        "# Étape 5 - Accord inter-annotateurs et précision de l'alignement automatique",
        "",
        f"*{len(complets)} propositions jugées indépendamment par deux annotateurs. "
        "Généré par `scripts/etape5_kappa.py`.*",
        "",
        "## Accord inter-annotateurs (kappa de Cohen)",
        "",
        "| Décision | Accord observé | Kappa | Interprétation (Landis et Koch) |",
        "|---|---|---|---|",
        f"| 5 catégories | {po5 * 100:.1f} % | {k5:.2f} | {interpretation(k5)} |",
        f"| Acceptable / faux | {po2 * 100:.1f} % | {k2:.2f} | {interpretation(k2)} |",
        "",
        "## Matrice de confusion (lignes : A, colonnes : B)",
        "",
    ]
    mat = pd.crosstab(complets["jugement_A"], complets["jugement_B"]).reindex(
        index=CATEGORIES, columns=CATEGORIES, fill_value=0)
    md.append("| A \\ B | " + " | ".join(CATEGORIES) + " |")
    md.append("|---|" + "---|" * len(CATEGORIES))
    for c in CATEGORIES:
        md.append(f"| {c} | " + " | ".join(str(v) for v in mat.loc[c]) + " |")

    md += ["", "## Précision de l'approche automatique (cas d'accord)", "",
           f"- Globale : {prec(accord)}"]
    for r, g in accord.groupby("ressource"):
        md.append(f"- {r} : {prec(g)}")
    for niv, g in accord.groupby("niveau_auto"):
        md.append(f"- niveau « {niv} » : {prec(g)}")
    md += ["", "## Type de correspondance SKOS retenu (cas d'accord)", ""]
    for c, n in accord["jugement_A"].value_counts().items():
        md.append(f"- {SKOS.get(c, 'rejeté')} ({c}) : {n}")

    des = complets[complets["jugement_A"] != complets["jugement_B"]]
    des[["id", "mot_cle", "ressource", "concept_propose", "uri", "jugement_A", "jugement_B",
         "commentaire_A", "commentaire_B"]].to_csv(d / "desaccords.csv", index=False, encoding="utf-8")
    md += ["", f"## Désaccords : {len(des)}", "",
           "À trancher ensemble (`desaccords.csv`) ; la décision finale est saisie dans VocBench."]
    (d / "accord_annotateurs.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md[:14]))


if __name__ == "__main__":
    main()
