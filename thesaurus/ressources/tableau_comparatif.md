# Livrable 2 - Inventaire et choix des ressources à réutiliser

*ÉLIORA, groupe G2 (Agriculture et environnement), Master 2 ILSII.*

## 1. Démarche

Conformément à l'énoncé, les candidats ont été recherchés dans les catalogues généraux
(LOV, BARTOC, FAIRsharing) et dans les portails du domaine (AgroPortal, EcoPortal, OLS).
Chaque candidat est décrit par une fiche (couverture, langues, licence, format,
mise à jour, points d'accès), puis soumis à un test de couverture sur 30 mots-clés
du top 100 du corpus (`scripts/etape2_test_couverture.py`).

## 2. Fiches des candidats

| Critère | AGROVOC | NAL Thesaurus (NALT) | GEMET | ENVO | NCBI Taxonomy | Crop Ontology | Plant Ontology (PO) |
|---|---|---|---|---|---|---|---|
| **Éditeur** | FAO | USDA, National Agricultural Library | Agence européenne pour l'environnement (AEE) | Communauté OBO Foundry | NCBI (via OBO Foundry) | CGIAR, Alliance Bioversity-CIAT | Planteome (OBO Foundry) |
| **Couverture** | Agriculture, alimentation, pêche, forêt, environnement | Agriculture et sciences connexes, 17 catégories | Environnement (politiques, milieux, pollution, ressources) | Milieux et habitats (biomes, écosystèmes, matériaux environnementaux) | Organismes (taxons) | Caractères agronomiques et méthodes de mesure, par culture | Anatomie et développement des plantes |
| **Taille** | Plus de 42 000 concepts (mars 2024) | Plus de 135 000 termes | Plusieurs milliers de concepts (effectif actuel à relever) | À relever sur OLS | Très volumineuse (plusieurs millions de taxons) | 38 ontologies propres à des cultures | À relever sur OLS |
| **Langues** | Plus de 42, **dont le français** | Anglais, espagnol (**pas de français**) | Multilingue, **dont le français** | Anglais | Noms scientifiques latins, noms courants anglais | Anglais principalement (à vérifier par culture) | Anglais (traductions partielles à vérifier) |
| **Licence** | CC BY 4.0 (contenus en, fr, es, ru, ar, zh) | CC BY 4.0 | Conditions de réutilisation de l'AEE (**à vérifier**) | CC0 1.0 | CC0 1.0 | CC BY 4.0 | CC BY 4.0 |
| **Format** | SKOS / SKOS-XL | SKOS | SKOS / RDF | OWL | OWL | OWL, dictionnaires de caractères | OWL |
| **Mise à jour** | Mensuelle (dernière modification : 15 mai 2026) | Annuelle, chaque mois de janvier | Version 4.2 (2021), mise à jour à vérifier | Active (dépôt GitHub) | À la demande, sans calendrier fixe | Active | Active |
| **Points d'accès** | Skosmos et API REST : agrovoc.fao.org/browse ; point SPARQL | Skosmos et API REST : lod.nal.usda.gov | API web GEMET : eionet.europa.eu/gemet | PURL : purl.obolibrary.org/obo/envo.owl ; OLS ; AgroPortal | PURL : purl.obolibrary.org/obo/ncbitaxon.owl ; OLS | cropontology.org ; AgroPortal | PURL : purl.obolibrary.org/obo/po.owl ; OLS |
| **Alignements existants** | Vers NALT, GEMET, EuroVoc, Wikidata et d'autres | Vers AGROVOC | Vers AGROVOC, EuroVoc | Vers d'autres ontologies OBO | Référence des taxons pour les ontologies OBO | Vers PO et TO (Trait Ontology) | Vers les ontologies OBO |

*Les cellules marquées « à vérifier » ou « à relever » doivent être complétées par le groupe
au moment de la rédaction finale : l'énoncé exige de vérifier la licence, la langue disponible
et la date de dernière mise à jour avant de retenir une ressource.*

## 3. Test de couverture (30 mots-clés du top 100)

*À remplir avec `thesaurus/ressources/test_couverture_resume.md`, produit par
`scripts/etape2_test_couverture.py`.*

| Ressource | Couverture exacte | Exacte + partielle | Mots-clés fr couverts | Mots-clés en couverts |
|---|---|---|---|---|
| AGROVOC | … | … | … | … |
| NALT | … | … | … | … |
| GEMET | … | … | … | … |
| ENVO | … | … | … | … |
| NCBI Taxonomy | … | … | … | … |
| Crop Ontology | … | … | … | … |
| Plant Ontology | … | … | … | … |

## 4. Choix provisoire et justification

L'énoncé demande d'en retenir 2 à 4. Le choix ci-dessous repose sur les fiches ;
il devra être **confirmé, ou corrigé, par le test de couverture**.

| Ressource | Décision | Justification |
|---|---|---|
| **AGROVOC** | Retenue (ressource pivot) | Seul thésaurus agricole de référence disponible en français et en anglais ; licence ouverte ; mises à jour mensuelles ; déjà aligné sur NALT et GEMET, ce qui donne des correspondances indirectes. Sa hiérarchie `skos:broader` sert la QC2. |
| **GEMET** | Retenue | Couvre le versant environnement (désertification, dégradation des terres, changement climatique) moins détaillé dans AGROVOC ; disponible en français. |
| **ENVO** | Retenue (module extrait) | Décrit les milieux (savane, zone humide, forêt galerie) avec une hiérarchie de classes exploitable par la QC5. Licence CC0. Module à extraire avec ROBOT (méthode SLME), comme le demande l'énoncé pour les grosses ontologies. |
| **NCBI Taxonomy** | Retenue (module extrait) | Identifie sans ambiguïté les cultures, ravageurs et pathogènes (Sorghum bicolor, Striga hermonthica, Helicoverpa armigera…) ; sa hiérarchie taxonomique sert la QC3. Licence CC0. Module MIREOT limité aux taxons cités dans le corpus. |
| NALT | Non retenu, utilisé indirectement | Pas de version française : faible couverture attendue d'un corpus en partie francophone. Il reste accessible via les alignements AGROVOC → NALT. |
| Crop Ontology | Non retenue (à réexaminer) | Décrit surtout des caractères phénotypiques et des méthodes de mesure, peu présents dans des mots-clés bibliographiques. À réexaminer si le test révèle de nombreux caractères (rendement, précocité…). |
| Plant Ontology | Non retenue | Décrit l'anatomie et le développement de la plante, un niveau de détail rarement atteint par les mots-clés du corpus. |

## 5. Ressources du socle commun

Les ressources du socle commun (FaBiO, BIBO, Dublin Core, schema.org, FOAF, ORG, VIVO, DCAT,
SKOS, PROV-O, COAR, OECD FORD, GeoNames, Lexvo, vocabulaire ODD, Wikidata) sont réutilisées
dans l'ontologie d'application (étape 3), sans test de couverture puisqu'elles décrivent la
structure des publications et non leur sujet.

## 6. Sources

- AGROVOC : https://agrovoc.fao.org/browse/agrovoc/en/ ; https://en.wikipedia.org/wiki/AGROVOC
- NALT : https://catalog.data.gov/dataset/nal-agricultural-thesaurus-and-glossary ; https://lod.nal.usda.gov/nalt/en
- GEMET : https://www.eionet.europa.eu/gemet/ (pages « À propos » et « Services web »)
- ENVO : https://obofoundry.org/ontology/envo
- NCBI Taxonomy : https://obofoundry.org/ontology/ncbitaxon
- Plant Ontology : https://obofoundry.org/ontology/po
- Crop Ontology : https://alliancebioversityciat.org/tools-innovations/crop-ontology ; https://www.cropontology.org
