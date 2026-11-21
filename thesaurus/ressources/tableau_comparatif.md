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

## 3. Test de couverture

Deux échantillons de 30 mots-clés ont été testés avec `scripts/etape2_test_couverture.py`
(21/11/2026) :

- **T1** : les 30 mots-clés les plus fréquents du corpus (`test_couverture_resume_top30.md`) ;
- **T2** : 30 mots-clés tirés au hasard dans le top 100, graine 42 (`test_couverture_resume.md`).

Le second échantillon corrige le biais du premier, dominé par l'agriculture et l'entomologie.

*Exact* : un concept porte ce libellé (préféré ou alternatif). *Partiel* : seul un libellé
commençant par ce mot-clé existe, le plus souvent un pluriel (« cowpea » → « cowpeas »).

### 3.1 Taux de couverture

| Ressource | T1 exact | T1 exact + partiel | T2 exact | T2 exact + partiel |
|---|---|---|---|---|
| **AGROVOC** | **63 %** | **83 %** | **60 %** | **70 %** |
| NALT | 60 % | 73 % | 53 % | 57 % |
| NCBI Taxonomy | 20 % | 27 % | 20 % | 27 % |
| GEMET | 10 % | 17 % | 20 % | 23 % |
| ENVO | 7 % | 10 % | 7 % | 10 % |
| Plant Ontology | 0 % | 0 % | 0 % | 0 % |
| Crop Ontology | non testée (clé AgroPortal requise) | | | |

### 3.2 Couverture exacte selon la langue du mot-clé (T2)

| Ressource | français (n = 8) | anglais (n = 14) | latin (n = 2) |
|---|---|---|---|
| AGROVOC | **50 %** | 64 % | 100 % |
| NALT | **0 %** | **79 %** | 100 % |
| GEMET | 12 % | 36 % | 0 % |
| NCBI Taxonomy | 12 % | 14 % | 100 % |
| ENVO | 12 % | 7 % | 0 % |

### 3.3 Apport propre de chaque ressource (mots-clés trouvés exactement, absents d'AGROVOC en exact)

| Ressource | T1 | T2 |
|---|---|---|
| NALT | antibacterial activity, antioxidant, essential oil, cowpea | c/n ratio, antioxidant, incidence, peanut |
| NCBI Taxonomy | - | akanthomyces lecanii, heliocheilus albipunctella |
| GEMET | - | - |
| ENVO | - | - |

### 3.4 Mots-clés trouvés dans aucune ressource

- T1 : biodemographic parameters, cercosporioses, ouagadougou, anopheles gambiae s.l
- T2 : meteorological drought, glycine max l, activités larvicides, afrique de l'ouest,
  admixture, plants host species

Trois causes apparaissent : des **notions locales ou spécialisées** (cercosporioses, activités
larvicides), des **toponymes** (Ouagadougou, à traiter par GeoNames) et des **défauts de saisie**
(« glycine max **l** », « anopheles gambiae **s.l** » : l'autorité ou la mention *sensu lato*
empêche la correspondance exacte avec *Glycine max* et *Anopheles gambiae*).

## 4. Choix des ressources et justification

L'énoncé demande d'en retenir 2 à 4. Le choix repose sur les fiches (section 2) **et** sur le
test (section 3). Trois ressources sont retenues.

| Ressource | Décision | Justification |
|---|---|---|
| **AGROVOC** | **Retenue, ressource pivot** | Meilleure couverture sur les deux échantillons (60-63 % exact, jusqu'à 83 % avec les correspondances partielles) ; seule ressource qui couvre correctement les mots-clés **français** (50 %) ; licence CC BY 4.0 ; mise à jour mensuelle ; hiérarchie `skos:broader` exploitable par la QC2. |
| **NCBI Taxonomy** | **Retenue, module extrait (ROBOT, MIREOT)** | Trouve tous les noms d'organismes testés (100 % des mots-clés latins), dont certains absents d'AGROVOC (*Akanthomyces lecanii*, *Heliocheilus albipunctella*) ; hiérarchie taxonomique exploitable par la QC3 ; licence CC0. |
| **NALT** | **Retenue, complément anglophone** | Deuxième couverture globale (53-60 % exact) et meilleure couverture des mots-clés **anglais** (79 %) ; apporte des termes absents d'AGROVOC en correspondance exacte (antioxidant, essential oil, c/n ratio…) ; licence CC BY 4.0. Il ne couvre **aucun** mot-clé français : ce contraste avec AGROVOC est un résultat à exploiter pour la question de recherche (variation selon la langue). |
| GEMET | Non retenue | 10-20 % de couverture et **aucun apport propre** : tous les mots-clés qu'elle trouve sont déjà couverts par AGROVOC. |
| ENVO | Non retenue | 7 % de couverture, aucun apport propre ; les mots-clés de milieux sont rares dans le corpus. La hiérarchie des milieux sera prise dans AGROVOC. |
| Plant Ontology | Non retenue | 0 % : son niveau de détail (anatomie, développement) n'est pas celui des mots-clés. |
| Crop Ontology | Non retenue | Décrit des caractères phénotypiques et des méthodes de mesure, très peu présents dans les mots-clés ; les cultures elles-mêmes sont couvertes par AGROVOC et NCBI Taxonomy. |

**Couverture combinée des trois ressources retenues :** 77 % (T1) et 80 % (T2) de
correspondances exactes, 87 % et 80 % en comptant les correspondances partielles.

**Limites du test :** recherche automatique par libellé exact, donc sous-estimation (pluriels,
variantes) ; échantillons de 30 mots-clés. L'étape 5 mesurera la couverture sur l'ensemble des
mots-clés avec validation manuelle.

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
