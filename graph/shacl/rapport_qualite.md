# Livrable 7 - Rapport qualité et plan d'amélioration

*ÉLIORA, groupe G2 (Agriculture et environnement), Master 2 ILSII.*

## 1. Validation du graphe avec SHACL (pySHACL)

Formes : `graph/shacl/formes_g2.ttl` · rapport : `graph/shacl/rapport_shacl.md` et `.ttl`.

| Itération | Violations | Avertissements | Action |
|---|---|---|---|
| 1 | 4 | 52 | analyse des violations |
| 2 | 1 | 70 | 3 mots-clés ne différant que par la ponctuation (« stone rows » / « stone-rows ») fusionnés : le second devient `skos:altLabel` ; correction de la forme « aucun mot-clé », qui comptait à tort les liens vers les ODD |
| 3 | **0** | 70 | année « 0202 » saisie dans ProGRES (G2-016) corrigée en 2022 d'après le volume de la revue (PLoS ONE 17), via `data/correspondances/corrections_manuelles.csv` |

Le graphe est **conforme**. Les 70 avertissements restants sont des indicateurs de couverture, pas
des erreurs : 25 publications sans mot-clé dans ProGRES, et 45 publications dont aucun mot-clé
n'est aligné sur un référentiel.

## 2. Contrôle du thésaurus avec Skosify

Skosify 2.3.0 sur `thesaurus/thesaurus_g2_v0.1.ttl` (27 concepts) : **aucun défaut signalé**
(pas de concept orphelin, pas de libellé préféré en double, pas de cycle hiérarchique).
Sortie : `thesaurus/thesaurus_g2_skosify.ttl`, journal : `thesaurus/rapport_skosify.txt` (vide).

## 3. Conformité FAIR de l'ontologie (catalogue FOOPS!)

Le service en ligne FOOPS! (version bêta) n'a pas abouti, ni en mode fichier avec les imports, ni
sans les imports (analyse bloquée plus de 40 minutes, les 22/11/2026). L'évaluation a donc été faite
**à la main, test par test**, à partir du catalogue officiel des 24 tests de FOOPS!
(https://w3id.org/foops/catalogue). Elle devra être confirmée par l'outil une fois l'ontologie
publiée.

| Test | Dimension | Critère | Résultat | Justification |
|---|---|---|---|---|
| FIND1 | F | préfixe déclaré | ✅ | `vann:preferredNamespacePrefix "g2"` |
| FIND2 | F | préfixe dans prefix.cc ou LOV | ❌ | non enregistré |
| FIND3 | F | ontologie dans un registre communautaire | ❌ | non enregistrée (LOV, AgroPortal) |
| OM1 | F | métadonnées minimales | ✅ | titre (fr, en), description, créateur, licence, version |
| PURL1 | F | URL persistante | ❌ | `eliora.ujkz.bf` n'est pas un service de PURL |
| URI1 | F | URI résolvable | ❌ | domaine non publié |
| URI2 | F | identifiants cohérents | ✅ | IRI `…/ontology/g2`, espace de noms `…/ontology/g2#` |
| VER1 | F | IRI de version déclarée | ✅ | `owl:versionIRI …/g2/0.1` |
| VER2 | F | IRI de version résolvable | ❌ | domaine non publié |
| CN1 | A | négociation de contenu | ❌ | pas de serveur |
| FIND_3_BIS | A | métadonnées accessibles même sans l'ontologie | ❌ | pas de registre |
| HTTP1 | A | protocole ouvert | ✅ | IRI en `https` |
| RDF1 | I | disponible en RDF | ✅ | Turtle (et JSON-LD, RDF/XML, N-Triples via WIDOCO) |
| VOC1 | I | vocabulaires reconnus pour les métadonnées | ✅ | Dublin Core, VANN, SKOS |
| VOC2 | I | réutilise des vocabulaires établis | ✅ | imports FaBiO, Dublin Core, FOAF, ORG, SKOS, PROV-O |
| DOC1 | R | documentation HTML | 🟡 | générée avec WIDOCO, pas encore en ligne |
| OM2 | R | métadonnées recommandées | ✅ | dates, contributeur, langue, éditeur, mots-clés (`schema:keywords`), description fr et en *(ajoutés le 22/11, v0.1)* |
| OM3 | R | métadonnées détaillées | 🟡 | citation (`dcterms:bibliographicCitation`), éditeur, statut (`bibo:status` draft) ajoutés ; manque un logo |
| OM4.1 | R | licence disponible | ✅ | CC BY 4.0 |
| OM4.2 | R | licence résolvable | ✅ | URL Creative Commons |
| OM5.1 | R | provenance de base | ✅ | créateur, contributeur, date de création |
| OM5.2 | R | provenance détaillée | 🟡 | date de modification, éditeur ; pas de version précédente (v0.1 est la première) |
| VOC3 | R | tous les termes ont un libellé | ✅ | `rdfs:label` fr et en pour les 7 termes `progres:` |
| VOC4 | R | tous les termes ont une définition | ✅ | `skos:definition` pour les 7 termes `progres:` |

**Bilan : 14 tests satisfaits, 3 partiellement, 7 non satisfaits sur 24** (13, 3 et 8 avant l'ajout des métadonnées du 22/11). Les critères liés au
*contenu* de l'ontologie (métadonnées, licence, libellés, définitions, réutilisation) sont presque
tous remplis. Les échecs portent sur la **publication** : l'ontologie n'est pas encore en ligne à
une adresse persistante, ni enregistrée dans un registre.

## 4. Plan d'amélioration

1. **Adresse persistante** : demander un identifiant `https://w3id.org/eliora/g2` (dépôt GitHub
   `perma-id/w3id.org`) et l'utiliser comme IRI de l'ontologie et de ses versions (PURL1, URI1, VER2).
2. **Publication avec négociation de contenu** : publier la documentation WIDOCO et les
   sérialisations (Turtle, JSON-LD, RDF/XML) sur GitHub Pages, avec les règles de redirection w3id
   qui servent le HTML aux navigateurs et le RDF aux machines (CN1, DOC1, FIND_3_BIS).
3. **Enregistrement** : déclarer le préfixe sur prefix.cc et soumettre l'ontologie à LOV ou à
   AgroPortal (FIND2, FIND3).
4. **Métadonnées complémentaires** : ✅ fait le 22/11 (éditeur, mots-clés, citation recommandée,
   statut, description en anglais). Reste : un logo, et à partir de la v0.2, la version précédente
   (`owl:priorVersion`) (OM3, OM5.2).
5. **Données** : proposer à ProGRES un vocabulaire contrôlé à la saisie (autocomplétion AGROVOC) et
   des champs obligatoires, pour réduire les 25 fiches sans mot-clé et les erreurs de saisie
   repérées par SHACL.
