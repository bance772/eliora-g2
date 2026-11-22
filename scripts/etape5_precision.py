#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ÉLIORA - Groupe G2 - Étape 5 : précision de l'alignement automatique (un annotateur)

À partir de annotation_A.csv (200 propositions jugées à la main), calcule :
  - la répartition des jugements (exact, proche, plus_large, plus_etroit, faux) ;
  - la précision : part des propositions acceptables (tout sauf « faux »), et la précision
    stricte (exact seulement) ;
  - la précision par ressource, par niveau automatique (exact / variante / partiel) et par langue ;
  - une COUVERTURE VALIDÉE ESTIMÉE : couverture automatique corrigée par la précision
    observée pour chaque niveau.
Le kappa de Cohen (deux annotateurs) se calcule avec scripts/etape5_kappa.py.

Utilisation : python scripts/etape5_precision.py
Sortie : thesaurus/alignements/precision_annotateur_A.md
"""

import argparse
from pathlib import Path

import pandas as pd

CATEGORIES = ["exact", "proche", "plus_large", "plus_etroit", "faux"]
SKOS = {"exact": "skos:exactMatch", "proche": "skos:closeMatch",
        "plus_large": "skos:broadMatch", "plus_etroit": "skos:narrowMatch", "faux": "rejeté"}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--annotation", default="thesaurus/alignements/annotation_A.csv")
    p.add_argument("--alignements", default="thesaurus/alignements/alignements_auto.csv")
    p.add_argument("--sortie", default="thesaurus/alignements/precision_annotateur_A.md")
    args = p.parse_args()

    a = pd.read_csv(args.annotation, sep=";", comment="#", dtype=str, encoding="utf-8-sig").fillna("")
    a.columns = [c.strip() for c in a.columns]
    if "jugement" not in a.columns:          # en-tête effacé par erreur : colonne H (8e)
        a = a.rename(columns={a.columns[7]: "jugement"})
        print("Remarque : en-tête « jugement » absent, la 8e colonne (H) est utilisée.")
    a["jugement"] = (a["jugement"].str.strip().str.lower().str.replace("é", "e")
                     .str.replace(" ", "_").str.replace("-", "_"))
    vides = a[a["jugement"] == ""]
    inconnus = a[~a["jugement"].isin(CATEGORIES + [""])]
    if len(inconnus):
        print("⚠️ Valeurs non reconnues (à corriger) :")
        print(inconnus[["id", "mot_cle", "jugement"]].to_string(index=False))
    j = a[a["jugement"].isin(CATEGORIES)].copy()
    j["acceptable"] = j["jugement"] != "faux"
    j["strict"] = j["jugement"] == "exact"
    n = len(j)
    print(f"{n} propositions jugées ; {len(vides)} vides ; {len(inconnus)} valeurs non reconnues.")

    def pc(x):
        return f"{x * 100:.1f} %"

    md = ["# Étape 5 - Précision de l'alignement automatique (annotateur A)", "",
          f"*{n} propositions jugées à la main sur un échantillon de 200, tiré au hasard et stratifié "
          "par langue. Généré par `scripts/etape5_precision.py`. Le kappa de Cohen nécessite un second "
          "annotateur (`scripts/etape5_kappa.py`).*", "",
          "## Répartition des jugements", "",
          "| Jugement | Correspondance SKOS | Nombre | Part |", "|---|---|---|---|"]
    for c in CATEGORIES:
        k = (j["jugement"] == c).sum()
        md.append(f"| {c} | {SKOS[c]} | {k} | {pc(k / max(n, 1))} |")
    md += ["", "## Précision", "",
           f"- **Précision (propositions acceptables, tout sauf « faux ») : {pc(j['acceptable'].mean())}**",
           f"- Précision stricte (exact seulement) : {pc(j['strict'].mean())}",
           f"- Exact ou proche : {pc(j['jugement'].isin(['exact', 'proche']).mean())}", ""]

    def tableau(col, titre):
        lignes = [f"### Par {titre}", "", f"| {titre.capitalize()} | n | Acceptable | Exact |", "|---|---|---|---|"]
        for v, g in j.groupby(col):
            lignes.append(f"| {v} | {len(g)} | {pc(g['acceptable'].mean())} | {pc(g['strict'].mean())} |")
        return lignes + [""]

    md += tableau("ressource", "ressource") + tableau("niveau_auto", "niveau automatique") + tableau("langue", "langue")

    fausses = j[j["jugement"] == "faux"][["id", "mot_cle", "ressource", "niveau_auto", "concept_propose"]]
    md += [f"## Propositions jugées fausses ({len(fausses)})", "",
           "| id | mot-clé | ressource | niveau | concept proposé |", "|---|---|---|---|---|"]
    md += [f"| {r.id} | {r.mot_cle} | {r.ressource} | {r.niveau_auto} | {r.concept_propose} |"
           for r in fausses.itertuples()]

    # Couverture validée estimée = couverture automatique corrigée par la précision de chaque niveau
    if Path(args.alignements).exists():
        al = pd.read_csv(args.alignements, dtype=str).fillna("")
        al = al[al["langue"] != "toponyme"]
        ordre = {"exact": 0, "variante": 1, "partiel": 2}

        def meilleur_niveau(r):
            nivs = [r[f"{x}_niveau"] for x in ("AGROVOC", "NALT", "NCBITaxon") if r[f"{x}_niveau"] in ordre]
            return min(nivs, key=ordre.get) if nivs else "absent"

        al["niv"] = al.apply(meilleur_niveau, axis=1)
        prec = j.groupby("niveau_auto")["acceptable"].mean().to_dict()
        total = len(al)
        auto = (al["niv"] != "absent").sum()
        estime = sum(prec.get(nv, 0) * (al["niv"] == nv).sum() for nv in ordre)
        md += ["", "## Couverture validée estimée", "",
               f"- Couverture automatique (exact, variante ou partiel) : {auto} / {total} = {pc(auto / total)}",
               f"- Couverture corrigée par la précision observée par niveau : **≈ {pc(estime / total)}**",
               "", "*Estimation : chaque niveau automatique est pondéré par la part de propositions jugées "
               "acceptables pour ce niveau dans l'échantillon.*"]
        for lg in ("fr", "en", "latin"):
            s = al[al["langue"] == lg]
            if len(s):
                e = sum(prec.get(nv, 0) * (s["niv"] == nv).sum() for nv in ordre)
                md.append(f"- Langue {lg} (n={len(s)}) : couverture validée estimée ≈ {pc(e / len(s))}")

    Path(args.sortie).write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md[:24]))
    print(f"\nRapport complet : {args.sortie}")


if __name__ == "__main__":
    main()
