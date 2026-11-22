#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ÉLIORA - Groupe G2 - Étape 7 : validation SHACL du graphe avec pySHACL

Valide graph/donnees_g2.ttl et le thésaurus G2 contre graph/shacl/formes_g2.ttl.
Sorties :
    graph/shacl/rapport_shacl.ttl   rapport complet au format SHACL (RDF)
    graph/shacl/rapport_shacl.md    synthèse lisible : nombre de résultats par règle et
                                    par sévérité, exemples de nœuds concernés

Utilisation : python scripts/etape7_shacl.py
"""

import argparse
from collections import Counter, defaultdict
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Namespace
from rdflib.namespace import RDF, RDFS, DCTERMS

SH = Namespace("http://www.w3.org/ns/shacl#")


def court(u):
    s = str(u)
    for base, pfx in (("https://eliora.ujkz.bf/data/g2/", ":"),
                      ("https://eliora.ujkz.bf/vocab/agriculture-environnement/", "voc:")):
        if s.startswith(base):
            return pfx + s[len(base):]
    return s


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--formes", default="graph/shacl/formes_g2.ttl")
    p.add_argument("--sortie", default="graph/shacl")
    args = p.parse_args()

    donnees = Graph()
    fichiers = ["graph/donnees_g2.ttl"] + [str(sorted(Path("thesaurus").glob("thesaurus_g2_v*.ttl"))[-1])]
    for f in fichiers:
        donnees.parse(f, format="turtle")
    formes = Graph().parse(args.formes, format="turtle")
    print(f"Données : {', '.join(fichiers)} ({len(donnees)} triplets)")

    conforme, rapport, _ = validate(donnees, shacl_graph=formes, inference="none",
                                    advanced=True, allow_warnings=True, abort_on_first=False)
    sortie = Path(args.sortie)
    rapport.serialize(sortie / "rapport_shacl.ttl", format="turtle")

    # Synthèse par message et sévérité
    compte, exemples, sev_total = Counter(), defaultdict(list), Counter()
    for r in rapport.subjects(RDF.type, SH.ValidationResult):
        sev = str(rapport.value(r, SH.resultSeverity)).split("#")[-1]
        msg = str(rapport.value(r, SH.resultMessage) or rapport.value(r, SH.sourceConstraintComponent))
        noeud = rapport.value(r, SH.focusNode)
        cle = (sev, msg)
        compte[cle] += 1
        sev_total[sev] += 1
        if len(exemples[cle]) < 5:
            titre = donnees.value(noeud, DCTERMS.title) or donnees.value(noeud, RDFS.label) or ""
            exemples[cle].append(f"{court(noeud)} {('« ' + str(titre)[:60] + ' »') if titre else ''}")

    ordre = {"Violation": 0, "Warning": 1, "Info": 2}
    md = ["# Étape 7 - Rapport de validation SHACL", "",
          f"*Formes : `{args.formes}` · données : {', '.join(f'`{f}`' for f in fichiers)} "
          f"({len(donnees)} triplets) · outil : pySHACL. Généré par `scripts/etape7_shacl.py`.*", "",
          f"**Conforme : {'oui' if conforme else 'non'}** — "
          f"{sev_total['Violation']} violation(s), {sev_total['Warning']} avertissement(s), {sev_total['Info']} information(s).",
          "", "| Sévérité | Règle | Nombre | Exemples |", "|---|---|---|---|"]
    for (sev, msg), n in sorted(compte.items(), key=lambda x: (ordre.get(x[0][0], 9), -x[1])):
        md.append(f"| {sev} | {msg} | {n} | {'<br>'.join(exemples[(sev, msg)])} |")
    if not compte:
        md.append("| - | Aucun écart | 0 | - |")
    md += ["", "## Corrections apportées", "",
           "*À compléter après analyse : pour chaque violation, la cause et la correction "
           "(dans le corpus, le script de construction ou les formes).*"]
    (sortie / "rapport_shacl.md").write_text("\n".join(md), encoding="utf-8")

    print(f"Conforme : {conforme} ; violations : {sev_total['Violation']} ; "
          f"avertissements : {sev_total['Warning']}")
    for (sev, msg), n in sorted(compte.items(), key=lambda x: (ordre.get(x[0][0], 9), -x[1])):
        print(f"  [{sev}] {n:>4} × {msg}")
    print(f"Rapport : {sortie / 'rapport_shacl.md'}")


if __name__ == "__main__":
    main()
