#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ÉLIORA - Groupe G2 - Étape 6 (1/3) : transformation du corpus en graphe RDF

Construit graph/donnees_g2.ttl selon l'ontologie d'application (ontology/eliora-g2.ttl) :
  - chaque publication       : fabio:Expression (sous-classe FaBiO selon le type ProGRES)
  - titre, résumé, année     : dcterms:title, dcterms:abstract, fabio:hasPublicationYear
  - revue, DOI, page ProGRES : dcterms:isPartOf (fabio:Journal), prism:doi, dcterms:source
  - auteurs anonymisés       : dcterms:creator -> foaf:Person (identifiant AUT-xxxx)
  - discipline ProGRES       : fabio:hasDiscipline -> skos:Concept (schéma des disciplines)
  - mots-clés                : dcterms:subject -> skos:Concept (schéma des mots-clés G2),
                               libellé et langue (dcterms:language -> Lexvo)
  - terrains d'étude         : dcterms:spatial -> dcterms:Location (mots-clés toponymes)
  - alignements              : skos:exactMatch / skos:closeMatch vers AGROVOC, NALT, NCBITaxon,
                               chaque alignement décrit aussi comme progres:Alignement (PROV-O)
  - thésaurus G2             : skos:exactMatch des mots-clés vers les concepts locaux
  - ODD                      : dcterms:subject -> objectifs de développement durable (règles
                               lexicales, data/correspondances/odd_regles.csv)

Utilisation (depuis la racine du dépôt) :
    python scripts/etape6_construire_graphe.py
"""

import argparse
import csv
import re
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from rdflib import Graph, Literal, Namespace, URIRef, BNode
from rdflib.namespace import DCTERMS, FOAF, OWL, RDF, RDFS, SKOS, XSD

D = Namespace("https://eliora.ujkz.bf/data/g2/")
G2 = Namespace("https://eliora.ujkz.bf/ontology/g2#")
PROGRES = Namespace("https://eliora.ujkz.bf/ontology/progres#")
VOC = Namespace("https://eliora.ujkz.bf/vocab/agriculture-environnement/")
FABIO = Namespace("http://purl.org/spar/fabio/")
PRISM = Namespace("http://prismstandard.org/namespaces/basic/2.0/")
PROV = Namespace("http://www.w3.org/ns/prov#")
ORG = Namespace("http://www.w3.org/ns/org#")
LEXVO = Namespace("http://lexvo.org/id/iso639-3/")
SDG = Namespace("http://metadata.un.org/sdg/")

TYPES = {  # types ProGRES -> classes FaBiO
    "article": FABIO.JournalArticle,
    "communication": FABIO.ConferencePaper,
    "thèse": FABIO.DoctoralThesis, "these": FABIO.DoctoralThesis,
    "prépublication": FABIO.Preprint, "prepublication": FABIO.Preprint,
    "autre": FABIO.Expression,
}
LANGUES = {"fr": LEXVO.fra, "en": LEXVO.eng, "latin": LEXVO.lat}
TAGS = {"fr": "fr", "en": "en", "latin": "la"}

# Règles lexicales mots-clés -> ODD (heuristique documentée, à affiner)
ODD_DEFAUT = [
    ("2", "Faim zéro", r"food security|sécurité alimentaire|malnutrition|yield|rendement|crop|culture|agricultur|seed|semence|cowpea|niébé|sorgh|millet|maize|maïs|rice|riz|peanut|arachide|livestock|élevage|cattle|pest|ravageur"),
    ("3", "Bonne santé et bien-être", r"malaria|paludisme|dengue|chikungunya|zika|arbovirus|vector|vecteur|anopheles|aedes|disease|maladie|toxicity|toxicité|medicin|médecin|health|santé|hiv|cancer"),
    ("6", "Eau propre et assainissement", r"water|eau|groundwater|irrigation|greywater|wastewater|runoff|ruissellement|aquifer|hydrolog|reservoir|réservoir"),
    ("13", "Mesures relatives à la lutte contre les changements climatiques", r"climat|climate|drought|sécheresse|rainfall|pluviom|carbon|carbone|emission"),
    ("15", "Vie terrestre", r"biodivers|forest|forêt|land use|land cover|occupation des terres|land degradation|dégradation|soil|sol\b|sols|restoration|restauration|agroforest|savan|protected area|aire protégée|species|espèces"),
]


def slug(texte):
    t = unicodedata.normalize("NFKD", str(texte)).encode("ascii", "ignore").decode()
    t = re.sub(r"[^a-zA-Z0-9]+", "-", t.lower()).strip("-")
    return t[:80] or "x"


def lire_csv(chemin):
    with open(chemin, encoding="utf-8-sig") as f:
        entete = f.readline()
    sep = ";" if entete.count(";") > entete.count(",") else ","
    return pd.read_csv(chemin, sep=sep, dtype=str, encoding="utf-8-sig").fillna("")


def mots_cles_du_thesaurus(chemin):
    """Lit les scopeNote « Mots-clés du corpus : a, b, c. » du thésaurus G2."""
    g = Graph()
    g.parse(chemin, format="turtle")
    corresp = {}
    for c, note in g.subject_objects(SKOS.scopeNote):
        m = re.search(r"Mots-clés du corpus\s*:\s*(.+?)(?:\.\s|\.$|;)", str(note))
        if not m:
            continue
        for mc in re.split(r",", m.group(1)):
            mc = re.sub(r"\s*\(.*?\)", "", mc).strip().lower()
            if mc:
                corresp.setdefault(mc, set()).add(c)
    return g, corresp


def main():
    p = argparse.ArgumentParser(description="ÉLIORA G2 - Étape 6 : corpus -> RDF")
    p.add_argument("--corpus", default="data/clean/corpus_G2_propre.csv")
    p.add_argument("--motscles", default="data/clean/publication_motcle.csv")
    p.add_argument("--alignements", default="thesaurus/alignements/alignements_auto.csv")
    p.add_argument("--thesaurus", default="thesaurus/thesaurus_g2_v0.1.ttl")
    p.add_argument("--odd", default="data/correspondances/odd_regles.csv")
    p.add_argument("--corrections", default="data/correspondances/corrections_manuelles.csv")
    p.add_argument("--sortie", default="graph/donnees_g2.ttl")
    args = p.parse_args()

    g = Graph()
    for pfx, ns in (("", D), ("g2", G2), ("progres", PROGRES), ("voc", VOC), ("fabio", FABIO),
                    ("prism", PRISM), ("prov", PROV), ("org", ORG), ("dcterms", DCTERMS),
                    ("foaf", FOAF), ("skos", SKOS), ("lexvo", LEXVO), ("sdg", SDG)):
        g.bind(pfx, ns)

    # En-tête et déclarations (sans elles, OWL API classe ces propriétés en annotations)
    onto = URIRef("https://eliora.ujkz.bf/data/g2")
    g.add((onto, RDF.type, OWL.Ontology))
    g.add((onto, OWL.imports, URIRef("https://eliora.ujkz.bf/ontology/g2")))
    g.add((onto, RDFS.comment, Literal("Graphe des publications ProGRES du groupe G2 (données anonymisées).", lang="fr")))
    g.add((onto, DCTERMS.created, Literal(datetime.now(timezone.utc).date().isoformat(), datatype=XSD.date)))
    for prop in (PROGRES.aPourMotCle, PROGRES.aPourConceptCible, PROV.wasAttributedTo,
                 FABIO.hasDiscipline, SKOS.inScheme, SKOS.exactMatch, SKOS.closeMatch):
        g.add((prop, RDF.type, OWL.ObjectProperty))
    for prop in (PROGRES.typeCorrespondance, PROGRES.methodeAlignement, PROGRES.statutValidation,
                 PROGRES.scoreConfiance, PROV.generatedAtTime, FABIO.hasPublicationYear, PRISM.doi):
        g.add((prop, RDF.type, OWL.DatatypeProperty))

    # Schémas de concepts
    sch_mc, sch_disc = D["schema-motscles-g2"], D["schema-disciplines-progres"]
    g.add((sch_mc, RDF.type, SKOS.ConceptScheme))
    g.add((sch_mc, SKOS.prefLabel, Literal("Mots-clés ProGRES - groupe G2", lang="fr")))
    g.add((sch_disc, RDF.type, SKOS.ConceptScheme))
    g.add((sch_disc, SKOS.prefLabel, Literal("Disciplines ProGRES (à aligner sur OECD FORD par le groupe transversal)", lang="fr")))

    corpus = lire_csv(args.corpus)
    # Corrections manuelles documentées (erreurs de la source détectées par SHACL) :
    # la donnée brute n'est jamais modifiée, la correction est appliquée ici et tracée.
    n_corr = 0
    if Path(args.corrections).exists():
        for c in csv.DictReader(open(args.corrections, encoding="utf-8")):
            masque = corpus["id_publication"] == c["id_publication"]
            if masque.any() and c["champ"] in corpus.columns:
                corpus.loc[masque, c["champ"]] = c["valeur_corrigee"]
                n_corr += 1
    pm = lire_csv(args.motscles)
    al = lire_csv(args.alignements) if Path(args.alignements).exists() else pd.DataFrame()

    # ---------- Mots-clés ----------
    langue_mc = dict(zip(pm["mot_cle"], pm["langue"]))
    mc_uri = {}
    deja = set()      # identifiants déjà créés : variantes de ponctuation fusionnées
    n_fusion = 0
    for mc, lg in langue_mc.items():
        u = D["mc/" + slug(mc)]
        mc_uri[mc] = u
        if lg == "toponyme":
            continue
        lit = Literal(mc, lang=TAGS[lg]) if lg in TAGS else Literal(mc)
        if u in deja:
            # « stone rows » / « stone-rows » : même concept ; le second devient un libellé
            # alternatif (SKOS : un seul prefLabel par langue). Correction issue de SHACL.
            g.add((u, SKOS.altLabel, lit))
            n_fusion += 1
            continue
        deja.add(u)
        g.add((u, RDF.type, SKOS.Concept))
        g.add((u, SKOS.inScheme, sch_mc))
        g.add((u, SKOS.prefLabel, lit))
        if lg in LANGUES:
            g.add((u, DCTERMS.language, LANGUES[lg]))
        else:
            g.add((u, SKOS.note, Literal(f"catégorie : {lg}", lang="fr")))

    # ---------- Alignements automatiques ----------
    agent = D["agent/alignement-automatique"]
    g.add((agent, RDF.type, PROV.SoftwareAgent))
    g.add((agent, RDFS.label, Literal("scripts/etape5_alignement_auto.py (annotateur lexical)", lang="fr")))
    maintenant = Literal(datetime.now(timezone.utc).replace(microsecond=0).isoformat(), datatype=XSD.dateTime)
    n_align = 0
    for _, a in al.iterrows():
        u = mc_uri.get(a["mot_cle"])
        if u is None:
            continue
        for r in ("AGROVOC", "NALT", "NCBITaxon"):
            niv, cible = a.get(f"{r}_niveau", ""), a.get(f"{r}_uri", "")
            if niv not in ("exact", "variante", "partiel") or not cible:
                continue
            cible = URIRef(cible)
            prop = SKOS.exactMatch if niv in ("exact", "variante") else SKOS.closeMatch
            g.add((u, prop, cible))
            lib = a.get(f"{r}_libelle", "")
            if lib:
                g.add((cible, SKOS.prefLabel, Literal(lib)))
            n_align += 1
            al_node = D[f"alignement/{slug(a['mot_cle'])}-{r.lower()}"]
            g.add((al_node, RDF.type, PROGRES.Alignement))
            g.add((al_node, PROGRES.aPourMotCle, u))
            g.add((al_node, PROGRES.aPourConceptCible, cible))
            g.add((al_node, PROGRES.typeCorrespondance, Literal("exactMatch" if prop == SKOS.exactMatch else "closeMatch")))
            g.add((al_node, PROGRES.methodeAlignement, Literal("automatique")))
            g.add((al_node, PROGRES.statutValidation, Literal("propose")))
            g.add((al_node, RDFS.comment, Literal(f"ressource : {r} ; niveau : {niv}", lang="fr")))
            g.add((al_node, PROV.wasAttributedTo, agent))
            g.add((al_node, PROV.generatedAtTime, maintenant))

    # ---------- Thésaurus G2 ----------
    n_voc = 0
    if Path(args.thesaurus).exists():
        _, corresp = mots_cles_du_thesaurus(args.thesaurus)
        for mc, u in mc_uri.items():
            for c in corresp.get(mc.lower(), ()):
                g.add((u, SKOS.exactMatch, c))
                n_voc += 1

    # ---------- Règles ODD ----------
    regles = ODD_DEFAUT
    if Path(args.odd).exists():
        regles = [(r["odd"], r["libelle"], r["motif"]) for r in csv.DictReader(open(args.odd, encoding="utf-8"))]
    else:
        Path(args.odd).parent.mkdir(parents=True, exist_ok=True)
        with open(args.odd, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["odd", "libelle", "motif"])
            w.writerows(regles)
    for num, lib, _ in regles:
        g.add((SDG[num], RDF.type, SKOS.Concept))
        g.add((SDG[num], SKOS.prefLabel, Literal(f"ODD {num} - {lib}", lang="fr")))

    # ---------- Publications ----------
    disc_uri, revue_uri, lieu_uri = {}, {}, {}
    mc_par_pub = pm.groupby("id_publication")["mot_cle"].apply(list).to_dict()
    for _, pub in corpus.iterrows():
        pid = pub["id_publication"]
        u = D["pub/" + pid]
        g.add((u, RDF.type, TYPES.get(pub.get("type", "").lower(), FABIO.Expression)))
        g.add((u, DCTERMS.identifier, Literal(pid)))
        if pub.get("titre"):
            g.add((u, DCTERMS.title, Literal(pub["titre"])))
        if pub.get("resume"):
            g.add((u, DCTERMS.abstract, Literal(pub["resume"])))
        if re.fullmatch(r"(19|20)\d{2}", pub.get("annee", "")):
            g.add((u, FABIO.hasPublicationYear, Literal(pub["annee"], datatype=XSD.gYear)))
        if pub.get("doi"):
            g.add((u, PRISM.doi, Literal(pub["doi"])))
        if pub.get("url"):
            g.add((u, DCTERMS.source, URIRef(pub["url"])))
        if pub.get("revue"):
            nom = pub["revue"].split(" : ")[0].strip()
            if nom not in revue_uri:
                revue_uri[nom] = D["revue/" + slug(nom)]
                g.add((revue_uri[nom], RDF.type, FABIO.Journal))
                g.add((revue_uri[nom], DCTERMS.title, Literal(nom)))
            g.add((u, DCTERMS.isPartOf, revue_uri[nom]))
        if pub.get("discipline"):
            dn = pub["discipline"]
            if dn not in disc_uri:
                disc_uri[dn] = D["discipline/" + slug(dn)]
                g.add((disc_uri[dn], RDF.type, SKOS.Concept))
                g.add((disc_uri[dn], SKOS.inScheme, sch_disc))
                g.add((disc_uri[dn], SKOS.prefLabel, Literal(dn, lang="fr")))
            g.add((u, FABIO.hasDiscipline, disc_uri[dn]))
        for aid in [x.strip() for x in pub.get("id_auteurs", "").split(";") if x.strip()]:
            au = D["auteur/" + aid]
            g.add((au, RDF.type, FOAF.Person))
            g.add((au, DCTERMS.identifier, Literal(aid)))
            g.add((u, DCTERMS.creator, au))
        mots = mc_par_pub.get(pid, [])
        for mc in mots:
            if langue_mc.get(mc) == "toponyme":
                if mc not in lieu_uri:
                    lieu_uri[mc] = D["lieu/" + slug(mc)]
                    g.add((lieu_uri[mc], RDF.type, DCTERMS.Location))
                    g.add((lieu_uri[mc], RDFS.label, Literal(mc)))
                g.add((u, DCTERMS.spatial, lieu_uri[mc]))
            elif mc in mc_uri:
                g.add((u, DCTERMS.subject, mc_uri[mc]))
        texte = " ".join(mots + [pub.get("titre", "")]).lower()
        for num, _, motif in regles:
            if re.search(motif, texte):
                g.add((u, DCTERMS.subject, SDG[num]))

    Path(args.sortie).parent.mkdir(parents=True, exist_ok=True)
    g.serialize(args.sortie, format="turtle")
    print(f"Graphe écrit : {args.sortie}")
    print(f"  {len(g)} triplets ; {len(corpus)} publications ; {len(deja)} mots-clés distincts ;")
    print(f"  {n_corr} correction(s) manuelle(s) appliquée(s) ({args.corrections}) ;")
    print(f"  {n_fusion} variantes de ponctuation fusionnées (skos:altLabel) ;")
    print(f"  {n_align} alignements automatiques ; {n_voc} liens vers le thésaurus G2 ; "
          f"{len(disc_uri)} disciplines ; {len(revue_uri)} revues ; {len(lieu_uri)} lieux")


if __name__ == "__main__":
    main()
