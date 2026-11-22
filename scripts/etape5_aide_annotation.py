#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ÉLIORA - Groupe G2 - Étape 5 : fiche d'aide à l'annotation

Pour chacune des 200 propositions de l'échantillon, ajoute des informations qui aident
l'annotateur à COMPRENDRE les termes, sans donner de réponse :
  - le libellé français du concept proposé (AGROVOC ; NALT et NCBI n'ont pas de français),
  - son ou ses concepts parents (pour situer le sens),
  - le titre d'un article du corpus qui utilise le mot-clé (pour voir le contexte).

La même fiche sert aux deux annotateurs : elle ne contient aucun jugement.

Sortie : thesaurus/alignements/aide_annotation.csv (séparateur « ; », à ouvrir dans Excel
à côté de annotation_A.csv ou annotation_B.csv).
Utilisation : python scripts/etape5_aide_annotation.py
"""

import argparse
import json
import time
from pathlib import Path
from urllib.parse import quote

import pandas as pd
import requests

SESSION = requests.Session()
SESSION.headers["User-Agent"] = "ELIORA-G2-etudiants-UJKZ/1.0 (projet pedagogique)"
SKOSMOS = {"AGROVOC": "https://agrovoc.fao.org/browse/rest/v1/agrovoc",
           "NALT": "https://lod.nal.usda.gov/rest/v1/nalt"}
OLS = "https://www.ebi.ac.uk/ols4/api/ontologies/ncbitaxon/terms/{}"


def get(url, params=None, pause=0.25):
    for essai in range(3):
        try:
            r = SESSION.get(url, params=params, timeout=25)
            if r.status_code == 200:
                time.sleep(pause)
                return r.json()
            if r.status_code == 404:
                return None
        except (requests.RequestException, ValueError):
            pass
        time.sleep(2 * (essai + 1))
    return None


def infos_skosmos(base, uri, lang):
    lib = get(f"{base}/label", {"uri": uri, "lang": lang}) or {}
    br = get(f"{base}/broader", {"uri": uri, "lang": lang}) or {}
    parents = [b.get("prefLabel", "") for b in br.get("broader", []) if b.get("prefLabel")]
    return lib.get("prefLabel", ""), ", ".join(parents)


def infos_ncbi(uri):
    enc = quote(quote(uri, safe=""), safe="")
    t = get(OLS.format(enc)) or {}
    par = get(OLS.format(enc) + "/parents") or {}
    parents = [x.get("label", "") for x in (par.get("_embedded", {}) or {}).get("terms", [])]
    rang = ""
    for k, v in (t.get("annotation") or {}).items():
        if "rank" in k.lower() and v:
            rang = str(v[0]).rsplit("/", 1)[-1].replace("NCBITaxon_", "")
    return t.get("label", ""), ", ".join(parents), rang


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--annotation", default="thesaurus/alignements/annotation_A.csv")
    p.add_argument("--corpus", default="data/clean/corpus_G2_propre.csv")
    p.add_argument("--motscles", default="data/clean/publication_motcle.csv")
    p.add_argument("--sortie", default="thesaurus/alignements/aide_annotation.csv")
    args = p.parse_args()

    ann = pd.read_csv(args.annotation, sep=";", comment="#", dtype=str, encoding="utf-8-sig").fillna("")
    corpus = pd.read_csv(args.corpus, dtype=str, encoding="utf-8-sig").fillna("")
    pm = pd.read_csv(args.motscles, dtype=str, encoding="utf-8-sig").fillna("")
    titres = dict(zip(corpus["id_publication"], corpus["titre"]))
    exemple = pm.groupby("mot_cle")["id_publication"].first().map(titres).to_dict()

    cache_f = Path(args.sortie).with_name("cache_aide.json")
    cache = json.loads(cache_f.read_text(encoding="utf-8")) if cache_f.exists() else {}
    lignes = []
    for i, (_, a) in enumerate(ann.iterrows(), 1):
        r, uri = a["ressource"], a["uri"]
        if uri not in cache:
            if r in SKOSMOS:
                fr, par_fr = infos_skosmos(SKOSMOS[r], uri, "fr") if r == "AGROVOC" else ("", "")
                en, par_en = infos_skosmos(SKOSMOS[r], uri, "en")
                cache[uri] = {"fr": fr, "en": en, "parents": par_fr or par_en, "rang": ""}
            else:
                lab, par, rang = infos_ncbi(uri)
                cache[uri] = {"fr": "", "en": lab, "parents": par, "rang": rang}
        c = cache[uri]
        lignes.append({
            "id": a["id"],
            "mot_cle": a["mot_cle"],
            "concept_propose": a["concept_propose"],
            "concept_en_francais": c["fr"] or "(pas de libellé français dans cette ressource)",
            "concept_parent": c["parents"],
            "rang_taxonomique": c["rang"],
            "exemple_article_utilisant_le_mot_cle": exemple.get(a["mot_cle"], ""),
            "ouvrir_pour_verifier": uri,
        })
        if i % 20 == 0:
            cache_f.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
            print(f"[{i}/{len(ann)}]")
    cache_f.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
    pd.DataFrame(lignes).to_csv(args.sortie, sep=";", index=False, encoding="utf-8-sig")
    print(f"Fiche d'aide écrite : {args.sortie}")


if __name__ == "__main__":
    main()
