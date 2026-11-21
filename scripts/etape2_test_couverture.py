#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ÉLIORA - Groupe G2 (Agriculture et environnement)
Étape 2 : test rapide de couverture des ressources candidates

L'énoncé demande de « chercher 30 mots-clés du top 100 dans chaque candidat ».
Ce script interroge les points d'accès publics de chaque ressource et note,
pour chaque mot-clé, s'il est trouvé :
    exact    : un concept porte ce libellé (préféré ou alternatif) ;
    partiel  : seul un libellé commençant par ce mot-clé existe (recherche « mot* ») ;
    absent   : rien trouvé ;
    erreur   : la ressource n'a pas répondu (à relancer).

Ressources interrogées (sans clé d'API) :
    AGROVOC       Skosmos REST de la FAO      https://agrovoc.fao.org/browse/rest/v1/
    NALT          Skosmos REST de l'USDA      https://lod.nal.usda.gov/rest/v1/
    GEMET         API de l'AEE                https://www.eionet.europa.eu/gemet/
    ENVO, PO, NCBITaxon : OLS4 (EMBL-EBI)     https://www.ebi.ac.uk/ols4/api/
Ressource interrogée avec une clé gratuite AgroPortal (option --cle-agroportal) :
    Crop Ontology (ontologies CO_xxx hébergées sur AgroPortal)

Utilisation (depuis la racine du dépôt, après l'étape 1) :
    pip install -r scripts/requirements.txt
    python scripts/etape2_test_couverture.py data/clean/stats/top100_motcles.csv
    python scripts/etape2_test_couverture.py data/clean/stats/top100_motcles.csv --aleatoire 42
    python scripts/etape2_test_couverture.py data/clean/stats/top100_motcles.csv --cle-agroportal VOTRE_CLE

Sorties (dossier thesaurus/ressources/) :
    test_couverture_detail.csv   un mot-clé par ligne, une colonne par ressource
    test_couverture_resume.md    taux de couverture par ressource et par langue
"""

import argparse
import time
from pathlib import Path

import pandas as pd
import requests

PAUSE = 0.4  # secondes entre deux appels, pour ne pas surcharger les serveurs publics
SESSION = requests.Session()
SESSION.headers["User-Agent"] = "ELIORA-G2-etudiants-UJKZ/1.0 (projet pedagogique)"

# Ontologies Crop Ontology sur AgroPortal pour les cultures du Burkina Faso.
# Vérifier les acronymes sur https://agroportal.lirmm.fr/ontologies avant usage.
CO_AGROPORTAL = "CO_324,CO_322,CO_320,CO_340"  # sorgho, maïs, riz, niébé


def appel(url, params):
    try:
        r = SESSION.get(url, params=params, timeout=20)
        r.raise_for_status()
        time.sleep(PAUSE)
        return r.json()
    except (requests.RequestException, ValueError):
        return None


def norm(t):
    return " ".join(str(t).lower().split())


# ---------- Skosmos (AGROVOC, NALT) ----------
def skosmos(base, vocab, mot, langue):
    params = {"query": mot}
    if langue in ("fr", "en", "es"):
        params["lang"] = langue
    rep = appel(f"{base}/{vocab}/search", params)
    if rep is None:
        return "erreur", ""
    for res in rep.get("results", []):
        etiquette = res.get("matchedPrefLabel") or res.get("altLabel") or res.get("prefLabel", "")
        if norm(etiquette) == norm(mot) or norm(res.get("prefLabel", "")) == norm(mot):
            return "exact", res.get("uri", "")
    if rep.get("results"):
        return "exact", rep["results"][0].get("uri", "")
    rep = appel(f"{base}/{vocab}/search", {**params, "query": mot + "*"})
    if rep and rep.get("results"):
        return "partiel", rep["results"][0].get("uri", "")
    return "absent", ""


def agrovoc(mot, langue):
    return skosmos("https://agrovoc.fao.org/browse/rest/v1", "agrovoc", mot, langue)


def nalt(mot, langue):
    # NALT n'existe qu'en anglais et en espagnol : un mot-clé français y sera rarement trouvé,
    # ce qui est en soi un résultat à commenter (couverture selon la langue).
    return skosmos("https://lod.nal.usda.gov/rest/v1", "nalt", mot, langue)


# ---------- GEMET ----------
def gemet(mot, langue):
    base = "https://www.eionet.europa.eu/gemet/getConceptsMatchingKeyword"
    lg = langue if langue in ("fr", "en") else "en"
    for mode, niveau in ((0, "exact"), (2, "partiel")):
        rep = appel(base, {
            "keyword": mot, "search_mode": mode, "language": lg,
            "thesaurus_uri": "http://www.eionet.europa.eu/gemet/concept/",
        })
        if rep is None:
            return "erreur", ""
        if rep:
            return niveau, rep[0].get("uri", "")
    return "absent", ""


# ---------- OLS4 (ENVO, PO, NCBITaxon) ----------
def ols(ontologie):
    def chercher(mot, langue):
        base = "https://www.ebi.ac.uk/ols4/api/search"
        for exact, niveau in (("true", "exact"), ("false", "partiel")):
            rep = appel(base, {"q": mot, "ontology": ontologie, "exact": exact,
                               "queryFields": "label,synonym", "rows": 1})
            if rep is None:
                return "erreur", ""
            docs = rep.get("response", {}).get("docs", [])
            if docs:
                if niveau == "partiel" and not norm(docs[0].get("label", "")).startswith(norm(mot)):
                    continue
                return niveau, docs[0].get("iri", "")
        return "absent", ""
    return chercher


# ---------- AgroPortal (Crop Ontology) ----------
def crop_ontology(cle):
    def chercher(mot, langue):
        rep = appel("https://data.agroportal.lirmm.fr/search",
                    {"q": mot, "ontologies": CO_AGROPORTAL, "require_exact_match": "true",
                     "apikey": cle})
        if rep is None:
            return "erreur", ""
        if rep.get("collection"):
            return "exact", rep["collection"][0].get("@id", "")
        rep = appel("https://data.agroportal.lirmm.fr/search",
                    {"q": mot, "ontologies": CO_AGROPORTAL, "apikey": cle})
        if rep and rep.get("collection"):
            return "partiel", rep["collection"][0].get("@id", "")
        return "absent", ""
    return chercher


def main():
    p = argparse.ArgumentParser(description="ÉLIORA G2 - Étape 2 : test de couverture")
    p.add_argument("top100", help="data/clean/stats/top100_motcles.csv (produit par l'étape 1)")
    p.add_argument("--n", type=int, default=30, help="nombre de mots-clés à tester (défaut : 30)")
    p.add_argument("--aleatoire", type=int, metavar="GRAINE",
                   help="tirer les mots-clés au hasard dans le top 100 (graine fixée pour la reproductibilité)")
    p.add_argument("--cle-agroportal", help="clé d'API AgroPortal (gratuite, après inscription)")
    p.add_argument("--sortie", default="thesaurus/ressources")
    args = p.parse_args()

    top = pd.read_csv(args.top100, dtype={"mot_cle": str})
    echantillon = (top.sample(n=min(args.n, len(top)), random_state=args.aleatoire)
                   if args.aleatoire is not None else top.head(args.n))

    ressources = {
        "AGROVOC": agrovoc,
        "NALT": nalt,
        "GEMET": gemet,
        "ENVO": ols("envo"),
        "PO": ols("po"),
        "NCBITaxon": ols("ncbitaxon"),
    }
    if args.cle_agroportal:
        ressources["CropOntology"] = crop_ontology(args.cle_agroportal)

    lignes = []
    for i, (_, ligne) in enumerate(echantillon.iterrows(), 1):
        mot, langue = ligne["mot_cle"], ligne.get("langue", "")
        res = {"mot_cle": mot, "langue": langue, "frequence": ligne.get("frequence", "")}
        for nom, fonction in ressources.items():
            niveau, uri = fonction(mot, langue)
            res[nom] = niveau
            res[f"{nom}_uri"] = uri
        lignes.append(res)
        print(f"[{i:>2}/{len(echantillon)}] {mot:<35} " +
              " ".join(f"{n}={res[n]}" for n in ressources))

    detail = pd.DataFrame(lignes)
    sortie = Path(args.sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    detail.to_csv(sortie / "test_couverture_detail.csv", index=False, encoding="utf-8")

    # Résumé : taux de couverture (exact, exact + partiel) par ressource, global et par langue
    def taux(sous, nom):
        n = len(sous)
        ex = (sous[nom] == "exact").sum()
        pa = (sous[nom] == "partiel").sum()
        er = (sous[nom] == "erreur").sum()
        return f"{ex / n * 100:.0f} %", f"{(ex + pa) / n * 100:.0f} %", int(er)

    lignes_md = [
        "# Étape 2 - Test rapide de couverture des ressources candidates",
        "",
        f"*{len(detail)} mots-clés du top 100 testés "
        f"({'tirage aléatoire, graine ' + str(args.aleatoire) if args.aleatoire is not None else 'les plus fréquents'}). "
        "Généré par `scripts/etape2_test_couverture.py`.*",
        "",
        "## Taux de couverture global",
        "",
        "| Ressource | Exact | Exact + partiel | Erreurs |",
        "|---|---|---|---|",
    ]
    for nom in ressources:
        e, ep, er = taux(detail, nom)
        lignes_md.append(f"| {nom} | {e} | {ep} | {er} |")

    lignes_md += ["", "## Couverture exacte par langue du mot-clé", ""]
    langues = [l for l in ("fr", "en", "latin", "toponyme", "sigle", "indetermine") if l in set(detail["langue"])]
    lignes_md.append("| Ressource | " + " | ".join(f"{l} (n={(detail['langue'] == l).sum()})" for l in langues) + " |")
    lignes_md.append("|---|" + "---|" * len(langues))
    for nom in ressources:
        cellules = [taux(detail[detail["langue"] == l], nom)[0] for l in langues]
        lignes_md.append(f"| {nom} | " + " | ".join(cellules) + " |")

    absents = detail[(detail[list(ressources)] == "absent").all(axis=1)]["mot_cle"].tolist()
    lignes_md += [
        "",
        "## Mots-clés trouvés dans aucune ressource",
        "",
        ", ".join(absents) if absents else "Aucun.",
        "",
        "*Ces mots-clés sont les premiers candidats pour le thésaurus G2 (étape 4).*",
    ]
    (sortie / "test_couverture_resume.md").write_text("\n".join(lignes_md), encoding="utf-8")
    print(f"\nRésultats écrits dans {sortie.resolve()}")


if __name__ == "__main__":
    main()
