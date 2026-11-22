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
| 1. Analyser le corpus | corpus, statistiques, questions de compétence | `data/`, `ontology/doc/questions_competence.md` | ✅ 291 publications collectées sur ProGRES |
| 2. Choisir les ressources | tableau comparatif, deux tests de couverture | `thesaurus/ressources/` | ✅ AGROVOC, NALT, NCBI Taxonomy |
| 3. Ontologie d'application | OWL, modèle, réutilisations et ajouts | `ontology/` | ✅ v0.1, cohérente (HermiT), documentée (WIDOCO) |
| 4. Thésaurus SKOS | 27 concepts locaux | `thesaurus/` | ✅ v0.1, contrôlé par Skosify ; validation VocBench à faire |
| 5. Alignements | alignement automatique, couverture, précision sur 200 propositions | `thesaurus/alignements/` | ✅ précision 96,0 % (annotateur A) ; 2ᵉ annotateur et kappa à faire |
| 6. Graphe RDF et SPARQL | graphe, hiérarchies extraites, 10 requêtes | `graph/` | ✅ 25 000 triplets, 10 questions résolues |
| 7. Validation et qualité | SHACL, Skosify, FOOPS! | `graph/shacl/`, `thesaurus/` | ✅ graphe conforme (0 violation) ; FOOPS! à refaire |
| 8. Publication | WIDOCO, JSON-LD, Skosmos | `ontology/doc/widoco/`, `graph/jsonld/`, `publication/skosmos/` | ✅ WIDOCO, 5 JSON-LD validés, thésaurus publié dans Skosmos (Docker) |
| 9. Article et soutenance | article LNCS, support | `paper/` | ✅ article (source et PDF) ; support de soutenance en ligne |

## Principaux résultats

| Indicateur | Valeur |
|---|---|
| Publications du corpus | 291 (5 disciplines, tirage stratifié, graine 2026) |
| Mots-clés distincts | 977, dont 87 % n'apparaissent qu'une fois |
| Couverture combinée AGROVOC + NALT + NCBI Taxonomy (exact ou variante) | **52,4 %** des mots-clés, 57,1 % des occurrences |
| Couverture des mots-clés français / anglais / latins | 44,1 % / 53,8 % / 73,7 % |
| Mots-clés couverts par aucune ressource | 406 |
| Publications sans aucun mot-clé aligné | 45 (17 % de celles qui ont des mots-clés) |
| Précision de l'alignement automatique (200 propositions) | **96,0 %** acceptables, 83,5 % exactes |
| Couverture validée estimée | **55,4 %** (français 46,2 %, anglais 56,6 %, latin 75,2 %) |
| Graphe de connaissances | 25 000 triplets, conforme SHACL après 4 corrections documentées |

## Organisation du dépôt

```
data/
  raw/             corpus collecté sur ProGRES (anonymisé), inventaire, journal de collecte
  clean/           corpus nettoyé, table publication - mot-clé, statistiques
  correspondances/ règles ODD, corrections manuelles documentées
ontology/
  eliora-g2.ttl    ontologie d'application
  modules/         module extrait de NCBI Taxonomy (ROBOT)
  exemples/        exemple fictif pour tester l'ontologie dans Protégé
  doc/             questions de compétence, modèle conceptuel, documentation WIDOCO
thesaurus/
  ressources/      inventaire des ressources et test de couverture
  alignements/     alignements automatiques, couverture, échantillons d'annotation
graph/
  sparql/          une requête par question de compétence
  resultats/       résultats des requêtes
  shacl/           formes SHACL et rapports de validation
  jsonld/          5 exemples de balisage schema.org pour les pages ProGRES
paper/             article (source LaTeX et PDF)
publication/       configuration Skosmos et captures
scripts/           scripts Python et PowerShell reproduisant chaque étape
```

## Mode d'emploi

Prérequis : Python 3.10 ou plus (`pip install -r scripts/requirements.txt`), Protégé 5.6,
Java 17 ou plus (WIDOCO), Docker (VocBench, Skosmos, Fuseki). Toutes les commandes se lancent
depuis la racine du dépôt.

```powershell
python scripts/collecte_progres.py                 # 1a. collecte sur ProGRES (≈ 25 min)
python scripts/etape1_analyse_corpus.py data/raw/corpus_G2.csv     # 1b. analyse du corpus
python scripts/etape2_test_couverture.py data/clean/stats/top100_motcles.csv   # 2. test
python scripts/etape5_alignement_auto.py           # 5. alignement des mots-clés (≈ 40 min)
python scripts/etape5_precision.py                 # 5. précision (annotateur A)
python scripts/etape5_kappa.py                     # 5. kappa (après l'annotation B)
python scripts/etape6_construire_graphe.py         # 6. graphe RDF
python scripts/etape6_hierarchies.py               # 6. hiérarchies des référentiels (≈ 15 min)
python scripts/etape6_requetes.py                  # 6. requêtes SPARQL
python scripts/etape7_shacl.py                     # 7. validation SHACL
python scripts/etape8_jsonld.py                    # 8. exemples JSON-LD
java -jar widoco.jar -ontFile ontology/eliora-g2.ttl -outFolder ontology/doc/widoco -rewriteAll -webVowl -uniteSections -lang fr-en
```

Publication du thésaurus dans Skosmos (Docker Desktop démarré) :

```powershell
git clone --depth 1 https://github.com/NatLibFi/Skosmos.git ; cd Skosmos
Copy-Item ..\eliora-g2\publication\skosmos\config-docker-compose.ttl dockerfiles\config\ -Force
docker compose up -d --build
curl.exe -X POST -H "Content-Type: text/turtle" -T ..\eliora-g2\thesaurus\thesaurus_g2_v0.1.ttl "http://localhost:9030/skosmos/data?graph=https://eliora.ujkz.bf/vocab/agriculture-environnement/"
# puis ouvrir http://localhost:9090/
```

## Règles suivies

- Aucune donnée personnelle : les auteurs sont remplacés par des identifiants anonymes (AUT-xxxx) ;
  la table de correspondance reste hors dépôt (`data/prive/`, ignoré par Git), et une forme SHACL
  interdit tout nom ou courriel dans le graphe.
- Les erreurs de la source ne sont jamais corrigées en silence : `data/correspondances/corrections_manuelles.csv`.
- Une classe ou une propriété n'est créée (espace `progres:`) que si aucune ressource reconnue
  ne la fournit ; chaque ajout est justifié dans `ontology/doc/modele_conceptuel.md`.
- Les licences des ressources réutilisées sont respectées et citées ci-dessous.

## Ressources réutilisées et licences

| Ressource | Usage | Licence |
|---|---|---|
| AGROVOC (FAO) | thésaurus pivot, alignements | CC BY 4.0 |
| NALT (USDA) | alignements, complément anglophone | CC BY 4.0 |
| NCBI Taxonomy | organismes, hiérarchie taxonomique | CC0 1.0 |
| schema.org | balisage JSON-LD des pages | CC BY-SA 3.0 |
| FaBiO (SPAR) | publications et types | CC BY 4.0 |
| Dublin Core Terms | métadonnées générales | CC BY 4.0 |
| FOAF | auteurs anonymisés | CC BY 1.0 |
| W3C ORG, SKOS, PROV-O | organisations, thésaurus, provenance | W3C Document License |
| GeoNames | terrains d'étude | CC BY 4.0 |
| Lexvo | langues | CC BY-SA 3.0 |

## Licence

Productions du groupe (ontologie, thésaurus, scripts, documentation) : CC BY 4.0.
