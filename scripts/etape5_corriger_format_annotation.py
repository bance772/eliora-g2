#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ÉLIORA - Groupe G2 - Étape 5 : corrections de FORMAT d'un fichier d'annotation

Ne modifie aucun jugement sur le fond ; corrige seulement :
  - l'en-tête de la colonne H (« jugement ») s'il a été effacé ;
  - les fautes de frappe connues (« eaxct » -> « exact ») et la casse (« Exact » -> « exact ») ;
  - le libellé « different » employé par l'annotateur pour « sans rapport » -> « faux » ;
  - les colonnes recopiées par erreur : le texte d'un jugement collé à la fin de
    « concept_propose » (ex. « anti-inflammatory activityPlus_etroit ») est retiré.
Une copie de sauvegarde est créée avant modification (annotation_A_sauvegarde.csv).

Utilisation : python scripts/etape5_corriger_format_annotation.py
"""

import argparse
import re
import shutil
from pathlib import Path

import pandas as pd

VALIDES = ["exact", "proche", "plus_large", "plus_etroit", "faux"]
SYNONYMES = {"eaxct": "exact", "exacte": "exact", "different": "faux", "différent": "faux",
             "plus large": "plus_large", "plus etroit": "plus_etroit", "plus_étroit": "plus_etroit"}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--fichier", default="thesaurus/alignements/annotation_A.csv")
    args = p.parse_args()
    f = Path(args.fichier)

    brut = f.read_text(encoding="utf-8-sig").splitlines()
    commentaires = [l for l in brut if l.startswith("#")]
    sauvegarde = f.with_name(f.stem + "_sauvegarde.csv")
    shutil.copyfile(f, sauvegarde)

    df = pd.read_csv(f, sep=";", comment="#", dtype=str, encoding="utf-8-sig").fillna("")
    df.columns = [c.strip() for c in df.columns]
    if "jugement" not in df.columns:
        df = df.rename(columns={df.columns[7]: "jugement"})
        print("En-tête « jugement » rétabli (colonne H).")

    changements = []
    for i, r in df.iterrows():
        j0 = r["jugement"]
        j = j0.strip().lower()
        j = SYNONYMES.get(j, j)
        if j != j0:
            df.at[i, "jugement"] = j
            if j0.strip().lower() != j:
                changements.append(f"{r['id']} : « {j0} » -> « {j} »")
        c0 = r["concept_propose"]
        c = re.sub(r"(?i)(exact|proche|plus_large|plus_etroit|faux|different)$", "", c0).rstrip()
        if c != c0 and c:
            df.at[i, "concept_propose"] = c
            changements.append(f"{r['id']} : concept_propose « {c0} » -> « {c} »")

    restants = df[~df["jugement"].isin(VALIDES)]
    with open(f, "w", encoding="utf-8-sig", newline="") as fh:
        fh.write("\n".join(commentaires) + "\n")
        df.to_csv(fh, sep=";", index=False)

    print(f"{len(changements)} correction(s) de forme :")
    for c in changements:
        print("  " + c)
    if len(restants):
        print("\nÀ compléter à la main (vide ou valeur inconnue) :")
        print(restants[["id", "mot_cle", "jugement"]].to_string(index=False))
    else:
        print("\nToutes les lignes ont une valeur valide.")
    print(f"Sauvegarde de l'original : {sauvegarde}")


if __name__ == "__main__":
    main()
