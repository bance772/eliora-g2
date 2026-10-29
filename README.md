# ÉLIORA – Groupe G2 : Agriculture et environnement

Mini-projet du Master 2 ILSII (Université Joseph KI-ZERBO) : vocabulaires et ontologies FAIR sur la base de ProGRES.
Encadrant : Dr Wend-Panga Régis Cédric.

## Question de recherche

Dans quelle mesure les vocabulaires et ontologies internationaux couvrent-ils la production scientifique d'une université sahélienne, et comment cette couverture varie-t-elle selon le domaine et la langue ?

**Déclinaison G2 :** quelle part des mots-clés des publications en agriculture et environnement de l'UJKZ est couverte par AGROVOC, GEMET, ENVO et NCBI Taxonomy, et cette couverture diffère-t-elle entre les mots-clés en français et en anglais ?

## Organisation du dépôt

| Dossier | Contenu |
|---|---|
| `data/raw/` | Extrait CSV fourni par l'enseignant (**non versionné** : contient des données personnelles) |
| `data/clean/` | Corpus nettoyé et anonymisé, mots-clés éclatés |
| `data/correspondances/` | Tables de correspondance (disciplines, mots-clés) |
| `ontology/` | Ontologie OWL, modules extraits (`modules/`), documentation WIDOCO (`doc/`) |
| `thesaurus/` | Export SKOS, alignements (`alignements/`), rapport qSKOS |
| `graph/` | Données RDF, requêtes SPARQL (`sparql/`) et résultats (`resultats/`), formes SHACL (`shacl/`) |
| `paper/` | Article et support de soutenance |
| `scripts/` | Scripts Python et historique OpenRefine |

## Avancement

| Étape | Livrable | Statut |
|---|---|---|
| 1. Analyser le corpus | Corpus nettoyé, statistiques, questions de compétence | En cours |
| 2. Choisir les ressources | Tableau comparatif et justification | À faire |
| 3. Ontologie d'application | Ontologie OWL, schéma, réutilisations | À faire |
| 4. Thésaurus SKOS | Export SKOS (Turtle) | À faire |
| 5. Alignements | Alignements, taux de couverture | À faire |
| 6. Graphe RDF et SPARQL | Graphe, requêtes, résultats | À faire |
| 7. Validation et qualité | SHACL, qSKOS, score FAIR | À faire |
| 8. Publication | Skosmos, WIDOCO, JSON-LD | À faire |
| 9. Article et soutenance | Article, diapositives | À faire |

## Règles

- Aucune donnée personnelle n'est publiée : le graphe n'utilise que les identifiants anonymes des auteurs.
- Une classe ou un concept `progres:` n'est créé que si aucune ressource reconnue ne le fournit ; chaque ajout est justifié.
- Les licences des ressources réutilisées sont listées ci-dessous.

## Ressources réutilisées et licences

À compléter à l'étape 2 (nom, URI, version, licence, date d'accès).

| Ressource | URI | Licence | Usage |
|---|---|---|---|
| | | | |

## Licence du dépôt

À définir avec l'encadrant (proposition : CC BY 4.0 pour les vocabulaires et données, MIT pour les scripts).

## Membres du groupe

À compléter.
