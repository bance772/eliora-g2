#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ÉLIORA - Groupe G2 - Étape 6 (2/3) : extraction des hiérarchies des référentiels externes

Les requêtes SPARQL QC2, QC3 et QC5 exploitent la hiérarchie d'un référentiel externe
(exigence de l'énoncé). Plutôt que d'importer AGROVOC ou NCBI Taxonomy en entier, on extrait
seulement les ascendants des concepts réellement alignés (même principe que MIREOT) :
  - AGROVOC et NALT : skos:broader (API Skosmos « broaderTransitive ») ;
  - NCBI Taxonomy   : rdfs:subClassOf (API OLS4 « parents », de proche en proche).

Sortie : graph/referentiels_extraits.ttl (+ cache graph/cache_hierarchies.json)
Utilisation : python scripts/etape6_hierarchies.py    (après etape6_construire_graphe.py)
"""

import argparse
import json
import time
from pathlib import Path
from urllib.parse import quote

import requests
from rdflib import Graph, Literal, URIRef
from rdflib.namespace import RDFS, SKOS

SESSION = requests.Session()
SESSION.headers["User-Agent"] = "ELIORA-G2-etudiants-UJKZ/1.0 (projet pedagogique)"
SKOSMOS = {
    "http://aims.fao.org/aos/agrovoc/": "https://agrovoc.fao.org/browse/rest/v1/agrovoc/broaderTransitive",
    "https://lod.nal.usda.gov/nalt/": "https://lod.nal.usda.gov/rest/v1/nalt/broaderTransitive",
}
OLS_PARENTS = "https://www.ebi.ac.uk/ols4/api/ontologies/ncbitaxon/terms/{}/parents"
NCBI = "http://purl.obolibrary.org/obo/NCBITaxon_"


class Cache(dict):
    def __init__(self, chemin):
        super().__init__(json.loads(chemin.read_text(encoding="utf-8")) if chemin.exists() else {})
        self.chemin = chemin

    def sauver(self):
        self.chemin.write_text(json.dumps(self, ensure_ascii=False), encoding="utf-8")


def get(url, params, pause):
    for essai in range(3):
        try:
            r = SESSION.get(url, params=params, timeout=30)
            if r.status_code == 200:
                time.sleep(pause)
                return r.json()
            if r.status_code == 404:
                return {}
        except (requests.RequestException, ValueError):
            pass
        time.sleep(3 * (essai + 1))
    return None


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--donnees", default="graph/donnees_g2.ttl")
    p.add_argument("--sortie", default="graph/referentiels_extraits.ttl")
    p.add_argument("--pause", type=float, default=0.25)
    args = p.parse_args()

    donnees = Graph().parse(args.donnees, format="turtle")
    cibles = set(donnees.objects(None, SKOS.exactMatch)) | set(donnees.objects(None, SKOS.closeMatch))
    cache = Cache(Path(args.sortie).with_name("cache_hierarchies.json"))
    out = Graph()
    out.bind("skos", SKOS)

    # --- AGROVOC et NALT : broaderTransitive ---
    thes = [c for c in cibles if any(str(c).startswith(b) for b in SKOSMOS)]
    print(f"{len(thes)} concepts AGROVOC / NALT à remonter")
    for i, c in enumerate(sorted(thes, key=str), 1):
        base = next(b for b in SKOSMOS if str(c).startswith(b))
        cle = "S|" + str(c)
        if cle not in cache:
            rep = get(SKOSMOS[base], {"uri": str(c), "lang": "en"}, args.pause)
            if rep is None:
                continue
            cache[cle] = rep
        for u, info in (cache[cle].get("broaderTransitive") or {}).items():
            if info.get("prefLabel"):
                out.add((URIRef(u), SKOS.prefLabel, Literal(info["prefLabel"], lang="en")))
            for b in info.get("broader", []) or []:
                out.add((URIRef(u), SKOS.broader, URIRef(b)))
        if i % 50 == 0:
            cache.sauver()
            print(f"  [{i}/{len(thes)}]")

    # --- NCBI Taxonomy : parents de proche en proche ---
    a_traiter = [str(c) for c in cibles if str(c).startswith(NCBI)]
    print(f"{len(a_traiter)} taxons NCBI à remonter")
    vus = set()
    while a_traiter:
        iri = a_traiter.pop()
        if iri in vus:
            continue
        vus.add(iri)
        cle = "N|" + iri
        if cle not in cache:
            rep = get(OLS_PARENTS.format(quote(quote(iri, safe=""), safe="")), {"size": 20}, args.pause)
            if rep is None:
                continue
            cache[cle] = [{"iri": t.get("iri"), "label": t.get("label")}
                          for t in (rep.get("_embedded", {}) or {}).get("terms", [])]
        for t in cache[cle]:
            if not t.get("iri"):
                continue
            out.add((URIRef(iri), RDFS.subClassOf, URIRef(t["iri"])))
            if t.get("label"):
                out.add((URIRef(t["iri"]), RDFS.label, Literal(t["label"])))
            a_traiter.append(t["iri"])
        if len(vus) % 100 == 0:
            cache.sauver()
            print(f"  {len(vus)} taxons parcourus")
    # libellés des taxons alignés eux-mêmes
    for c in cibles:
        if str(c).startswith(NCBI):
            for lib in donnees.objects(c, SKOS.prefLabel):
                out.add((c, RDFS.label, Literal(str(lib))))

    cache.sauver()
    out.serialize(args.sortie, format="turtle")
    print(f"Écrit : {args.sortie} ({len(out)} triplets)")


if __name__ == "__main__":
    main()
