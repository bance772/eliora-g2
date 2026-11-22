# Questions de compétence - Groupe G2 (Agriculture et environnement)

*Livrable 1 (partie 3) - ÉLIORA, Master 2 ILSII.*

Les questions de compétence fixent ce que le graphe final doit savoir répondre.
Elles guident la conception de l'ontologie (étape 3) et chacune donnera
une requête SPARQL à l'étape 6 (`graph/sparql/QCxx.rq`).

Disciplines ProGRES couvertes : Sciences biologiques, Agriculture, Entomologie,
Phytopathologie, Environnement.

| N° | Question de compétence | Concepts mobilisés | Ressource externe sollicitée |
|---|---|---|---|
| QC1 | Combien de publications du domaine ont été produites par année et par discipline ProGRES ? | Publication, Année, Discipline | Schéma des disciplines (OECD FORD, groupe transversal) |
| QC2 | Quelles publications traitent d'une **culture céréalière** (sorgho, mil, maïs, riz…) **ou de l'une de ses variétés**, par année ? | Publication, Sujet | **Hiérarchie AGROVOC** (`skos:broader` transitif depuis « céréale ») |
| QC3 | Quelles publications portent sur un **ravageur** ou un **agent pathogène** d'une culture, et sur quelle culture ? | Publication, Sujet (organisme) | **NCBI Taxonomy** (rang taxonomique : Insecta, Fungi…) et AGROVOC |
| QC4 | Quelles publications étudient des **pratiques de conservation des eaux et des sols** (zaï, demi-lune, cordons pierreux…) ? | Publication, Sujet local | Thésaurus G2 (concepts burkinabè absents des référentiels) |
| QC5 | Quelles publications portent sur un **insecte vecteur ou ravageur** (moustiques *Aedes*, *Anopheles*, aleurode *Bemisia*…) **ou l'un de ses sous-taxons**, et sur quel thème (résistance aux insecticides, lutte biologique) ? | Publication, Sujet (organisme), Sujet (thème) | **Hiérarchie NCBI Taxonomy** (Culicidae, Insecta) et AGROVOC |
| QC6 | Quels **terrains d'étude** (régions, provinces, communes du Burkina Faso) apparaissent dans les publications, et combien de fois ? | Publication, Lieu | GeoNames |
| QC7 | Quels auteurs (anonymisés) publient le plus sur un sujet donné, par exemple les sols ? | Publication, Auteur (anonymisé) | FOAF |
| QC8 | Quelle **part des mots-clés** du domaine est alignée sur AGROVOC, NALT ou NCBI Taxonomy, par langue du mot-clé (français / anglais) ? | Mot-clé, Alignement, Langue | AGROVOC, NALT, NCBI Taxonomy, Lexvo |
| QC9 | Quels mots-clés **ne sont couverts par aucun référentiel international**, et quels concepts du thésaurus G2 les représentent ? | Mot-clé, Concept local | Thésaurus G2, AGROVOC |
| QC10 | À quels **Objectifs de développement durable** (ODD 2, 13, 15…) se rattachent les publications du domaine ? | Publication, ODD | Vocabulaire ODD des Nations unies |

## Correspondance avec la question de recherche commune

Les questions **QC8** et **QC9** répondent directement à la question de recherche du projet :
*« Dans quelle mesure les vocabulaires et ontologies internationaux couvrent-ils la production
scientifique d'une université sahélienne, et comment cette couverture varie-t-elle selon le
domaine et la langue ? »*

## Questions exploitant la hiérarchie d'un référentiel externe

L'énoncé demande au moins deux requêtes de ce type (étape 6) : **QC2** (AGROVOC),
**QC3** et **QC5** (NCBI Taxonomy).

## Révision après l'analyse du corpus (itération 2)

La QC5 portait d'abord sur les types de milieux (hiérarchie ENVO). Le corpus contient très
peu de mots-clés de milieux et ENVO n'a pas été retenue à l'étape 2 ; la QC5 porte donc
désormais sur les insectes vecteurs et ravageurs, thème dominant du corpus (*Aedes aegypti*,
*Anopheles gambiae*, *Bemisia tabaci*, résistance aux insecticides).

La QC7 portait d'abord sur les laboratoires. Les fiches ProGRES collectées n'indiquent pas le
laboratoire des auteurs : la question porte donc sur les auteurs anonymisés (identifiants AUT-xxxx).
La QC10 rattache les publications aux ODD par des règles lexicales sur les mots-clés et le titre
(`data/correspondances/odd_regles.csv`), faute d'indexation ODD dans ProGRES.
