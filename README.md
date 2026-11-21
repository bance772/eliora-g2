# ÉLIORA - Groupe G2 : Agriculture et environnement

Mini-projet du Master 2 ILSII (S3), Université Joseph KI-ZERBO, encadré par le
Dr Wend-Panga Régis Cédric.

**ÉLIORA** (Élicitation et Liaison Intelligentes par les Ontologies pour la Recherche et ses
Applications) vise à rendre FAIR les données de **ProGRES**, la plateforme de gestion de la
recherche de l'UJKZ. Le groupe G2 traite les publications des disciplines Sciences biologiques,
Agriculture, Entomologie, Phytopathologie et Environnement.

**Question de recherche commune :** dans quelle mesure les vocabulaires et ontologies
internationaux couvrent-ils la production scientifique d'une université sahélienne, et comment
cette couverture varie-t-elle selon le domaine et la langue ?

## Avancement

| Étape | Livrable | Emplacement | État |
|---|---|---|---|
| 1. Analyser le corpus | corpus nettoyé, statistiques, questions de compétence | `data/clean/`, `ontology/doc/questions_competence.md` | script prêt, corpus attendu |
| 2. Choisir les ressources | tableau comparatif et justification | `thesaurus/ressources/` | fiches prêtes, test de couverture à lancer |
| 3. Ontologie d'application | OWL, schéma, réutilisations et ajouts | `ontology/` | version 0.1 |
| 4. Thésaurus SKOS (VocBench) | export Turtle | `thesaurus/` | à faire |
| 5. Alignements | alignements, couverture, kappa | `thesaurus/alignements/` | à faire |
| 6. Graphe RDF et SPARQL | graphe, requêtes, résultats | `graph/` | à faire |
| 7. Validation et qualité | SHACL, qSKOS, FOOPS! | `graph/shacl/` | à faire |
| 8. Publication | Skosmos, WIDOCO, JSON-LD | `ontology/doc/` | à faire |
| 9. Article et soutenance | article LNCS/CEUR, support | `paper/` | à faire |

## Organisation du dépôt

```
data/
  raw/             extrait CSV fourni par l'enseignant (anonymisé)
  clean/           corpus nettoyé, table publication - mot-clé, statistiques
  correspondances/ tables de correspondance (types ProGRES -> COAR, disciplines...)
ontology/
  eliora-g2.ttl    ontologie d'application
  modules/         modules extraits d'ENVO et de NCBI Taxonomy (ROBOT)
  exemples/        exemple fictif pour tester l'ontologie dans Protégé
  doc/             questions de compétence, modèle conceptuel, documentation WIDOCO
thesaurus/
  ressources/      inventaire des ressources et test de couverture
  alignements/     correspondances SKOS validées
graph/
  sparql/          une requête par question de compétence
  resultats/       résultats des requêtes
  shacl/           formes SHACL et rapports de validation
paper/             article et support de soutenance
scripts/           scripts Python et PowerShell reproduisant chaque étape
```

## Mode d'emploi

Prérequis : Python 3.10 ou plus, Protégé 5.6, Java 11 ou plus et ROBOT (étape 3),
Docker (VocBench, Skosmos, Fuseki).

```powershell
pip install -r scripts/requirements.txt

# Étape 1 : analyse du corpus
python scripts/etape1_analyse_corpus.py data/raw/corpus_G2.csv

# Étape 2 : test de couverture sur 30 mots-clés du top 100
python scripts/etape2_test_couverture.py data/clean/stats/top100_motcles.csv

# Étape 3 : extraction des modules ENVO et NCBI Taxonomy
powershell -ExecutionPolicy Bypass -File scripts\etape3_extraire_modules.ps1
```

## Règles suivies

- Aucune donnée personnelle : les auteurs sont désignés par les identifiants anonymes fournis.
- Une classe ou une propriété n'est créée (espace `progres:`) que si aucune ressource reconnue
  ne la fournit ; chaque ajout est justifié dans `ontology/doc/modele_conceptuel.md`.
- Les licences des ressources réutilisées sont respectées et citées ci-dessous.

## Ressources réutilisées et licences

| Ressource | Usage | Licence |
|---|---|---|
| AGROVOC (FAO) | thésaurus pivot, alignements | CC BY 4.0 |
| GEMET (AEE) | alignements, versant environnement | conditions de réutilisation de l'AEE (à confirmer) |
| ENVO | module des milieux | CC0 1.0 |
| NCBI Taxonomy | module des organismes | CC0 1.0 |
| FaBiO (SPAR) | publications et types | CC BY 4.0 |
| Dublin Core Terms | métadonnées générales | CC BY 4.0 |
| FOAF | auteurs anonymisés | CC BY 1.0 |
| W3C ORG, SKOS, PROV-O | organisations, thésaurus, provenance | W3C Document License |
| GeoNames | terrains d'étude | CC BY 4.0 |
| Lexvo | langues | CC BY-SA 3.0 |

## Licence

Productions du groupe (ontologie, thésaurus, scripts, documentation) : CC BY 4.0.
