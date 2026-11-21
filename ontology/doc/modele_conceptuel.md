# Livrable 3 - Ontologie d'application du groupe G2

*ÉLIORA, Master 2 ILSII - itération 1 (version 0.1).*
Fichier OWL : `ontology/eliora-g2.ttl` · exemple de test : `ontology/exemples/eliora-g2-exemple.ttl`

## 1. Démarche

1. Point de départ : les questions de compétence (`ontology/doc/questions_competence.md`).
2. Modèle conceptuel imposé par l'énoncé : publication, auteur, laboratoire, discipline,
   sujet, lieu, langue.
3. Pour chaque notion, recherche d'une classe ou d'une propriété existante dans le socle commun.
4. Import (`owl:imports`) des ontologies légères ; extraction d'un module (ROBOT) pour la
   grosse ontologie de domaine retenue à l'étape 2 (NCBI Taxonomy).
5. Création dans l'espace `progres:` uniquement de ce qu'aucune ressource ne fournit,
   avec justification (section 4).
6. Vérification de la cohérence avec le raisonneur HermiT dans Protégé.

## 2. Schéma du modèle

```mermaid
flowchart LR
    PUB["Publication<br/>fabio:Expression"]
    AUT["Auteur anonymisé<br/>foaf:Person"]
    LAB["Laboratoire / UFR<br/>org:OrganizationalUnit"]
    UNIV["Université<br/>org:FormalOrganization"]
    DISC["Discipline<br/>skos:Concept<br/>(schéma OECD FORD)"]
    MC["Mot-clé / sujet<br/>skos:Concept<br/>(schéma des mots-clés G2)"]
    EXT["Concept externe<br/>AGROVOC · NALT<br/>NCBITaxon"]
    LIEU["Terrain d'étude<br/>dcterms:Location<br/>(GeoNames)"]
    LANG["Langue<br/>dcterms:LinguisticSystem<br/>(Lexvo)"]
    REV["Revue<br/>fabio:Journal"]
    ALI["Alignement<br/>progres:Alignement<br/>⊑ prov:Entity"]
    AG["Annotateur<br/>prov:Agent"]

    PUB -- dcterms:creator --> AUT
    AUT -- org:memberOf --> LAB
    LAB -- org:unitOf --> UNIV
    PUB -- fabio:hasDiscipline --> DISC
    PUB -- dcterms:subject --> MC
    PUB -- dcterms:spatial --> LIEU
    PUB -- dcterms:language --> LANG
    PUB -- dcterms:isPartOf --> REV
    MC -- "skos:exactMatch<br/>closeMatch…" --> EXT
    ALI -- progres:aPourMotCle --> MC
    ALI -- progres:aPourConceptCible --> EXT
    ALI -- prov:wasAttributedTo --> AG
```

*Pour l'insérer dans l'article : coller ce bloc sur https://mermaid.live et exporter en PNG,
ou redessiner le schéma avec l'onglet OntoGraf de Protégé.*

## 3. Ressources réutilisées

| Notion | Élément réutilisé | Ressource | Mode | Licence |
|---|---|---|---|---|
| Publication et ses types | `fabio:Expression`, `fabio:JournalArticle`, `fabio:DoctoralThesis`, `fabio:ConferencePaper`… | FaBiO (SPAR) | import | CC BY 4.0 |
| Année | `fabio:hasPublicationYear` | FaBiO | import | CC BY 4.0 |
| Discipline | `fabio:hasDiscipline` | FaBiO | import | CC BY 4.0 |
| Revue | `fabio:Journal`, `dcterms:isPartOf` | FaBiO, Dublin Core | import | CC BY 4.0 |
| DOI | `prism:doi` | PRISM (importé par FaBiO) | import indirect | voir FaBiO |
| Titre, résumé, identifiant | `dcterms:title`, `dcterms:abstract`, `dcterms:identifier` | Dublin Core Terms | import | CC BY 4.0 |
| Auteur, sujet, lieu, langue | `dcterms:creator`, `dcterms:subject`, `dcterms:spatial`, `dcterms:language` | Dublin Core Terms | import | CC BY 4.0 |
| Auteur anonymisé | `foaf:Person` | FOAF | import | CC BY 1.0 |
| Laboratoire, UFR, université | `org:OrganizationalUnit`, `org:FormalOrganization`, `org:unitOf`, `org:memberOf` | W3C ORG | import | W3C Document License |
| Mots-clés, thésaurus, alignements | `skos:Concept`, `skos:ConceptScheme`, `skos:exactMatch`… | SKOS | import | W3C Document License |
| Provenance | `prov:Entity`, `prov:Agent`, `prov:wasAttributedTo`, `prov:generatedAtTime` | PROV-O | import | W3C Document License |
| Organismes | taxons cités dans le corpus | NCBI Taxonomy (taxslim) | module extrait (ROBOT, MIREOT) | CC0 1.0 |
| Sujets agricoles | concepts AGROVOC et NALT | AGROVOC, NALT | référence par URI (alignements SKOS) | CC BY 4.0 |
| Lieux | entités GeoNames | GeoNames | référence par URI | CC BY 4.0 |
| Langues | `http://lexvo.org/id/iso639-3/fra`… | Lexvo | référence par URI | CC BY-SA 3.0 |

*Licences à confirmer une à une avant le rendu final, comme le demande l'énoncé.*

## 4. Ajouts dans l'espace `progres:` et justification

| Élément | Type | Justification |
|---|---|---|
| `progres:Alignement` | classe (⊑ `prov:Entity`) | Une correspondance SKOS est un simple triplet : elle ne peut porter ni son auteur, ni sa date, ni sa méthode, ni son score. Or l'étape 5 exige de mesurer la précision de l'approche automatique et l'accord inter-annotateurs. |
| `progres:aPourMotCle` | propriété d'objet | Relie l'alignement au mot-clé aligné. |
| `progres:aPourConceptCible` | propriété d'objet | Relie l'alignement au concept externe. Pas de domaine de valeurs imposé, car la cible est soit un `skos:Concept`, soit une classe OWL de NCBI Taxonomy (punning, autorisé en OWL 2 DL). |
| `progres:typeCorrespondance` | propriété de données | Valeurs : exactMatch, closeMatch, broadMatch, narrowMatch. |
| `progres:methodeAlignement` | propriété de données | Valeurs : automatique, manuelle. Sert au calcul de la précision. |
| `progres:scoreConfiance` | propriété de données | Score de l'annotateur automatique. |
| `progres:statutValidation` | propriété de données | Valeurs : propose, valide, rejete. Reprend le circuit de validation de VocBench. |

**Alternative examinée :** SSSOM (Simple Standard for Sharing Ontological Mappings) décrit
lui aussi des correspondances avec leur provenance. Il est retenu comme format d'échange
possible des alignements (export TSV), mais pas comme modèle de l'ontologie, car il n'est
pas dans le socle commun et son vocabulaire RDF est moins outillé dans Protégé.

**Choix de modélisation des mots-clés :** les mots-clés libres de ProGRES deviennent des
`skos:Concept` d'un schéma propre au G2. Ce choix ne demande aucune classe nouvelle,
conserve le libellé et sa langue (`skos:prefLabel "sorgho"@fr`) pour la mesure de couverture
par langue (QC8), et permet d'aligner chaque mot-clé avec les propriétés SKOS standard.

## 5. Vérifications à faire dans Protégé

1. Ouvrir `ontology/exemples/eliora-g2-exemple.ttl`. Il importe l'ontologie : indiquer à
   Protégé le fichier local `ontology/eliora-g2.ttl` si la résolution de l'IRI échoue.
2. Les imports (FaBiO, Dublin Core, FOAF, ORG, SKOS, PROV-O) se téléchargent depuis Internet :
   une connexion est nécessaire à la première ouverture.
3. *Reasoner > HermiT > Start reasoner* : l'ontologie doit être cohérente, sans classe
   insatisfiable.
4. Noter dans le rapport toute incohérence rencontrée et sa correction.

## 5 bis. Vérification et correction (itération 1 → 2)

- **Cohérence** : ontologie et 6 imports chargés dans Protégé (361 classes), raisonneur
  HermiT 1.4.3 : ontologie cohérente, aucune classe insatisfiable (hiérarchie inférée sans
  `owl:Nothing`). Captures : `validation_hermit_menu.png`, `validation_hermit_inferred.png`.
- **Défaut constaté sur l'exemple** : à l'ouverture de `eliora-g2-exemple.ttl`, les valeurs
  de `progres:aPourMotCle`, `progres:aPourConceptCible`, `prov:wasAttributedTo`… apparaissaient
  comme **annotations** et non comme assertions de propriétés : le raisonneur ne pouvait donc
  pas contrôler les restrictions de cardinalité de `progres:Alignement`.
- **Correction** : déclaration explicite du type de chaque propriété utilisée
  (`owl:ObjectProperty` / `owl:DatatypeProperty`) en tête du fichier d'exemple. La même règle
  s'appliquera au graphe RDF de l'étape 6.
- **Choix assumé pour Dublin Core** : les propriétés `dcterms:` (title, creator, subject…)
  restent des propriétés d'annotation, comme dans la pratique courante (ontologies OBO) ; elles
  servent aussi à annoter l'en-tête de l'ontologie, ce qui interdit d'en faire des propriétés
  d'objet en OWL 2 DL. Elles sont exploitées par SPARQL (étape 6) et contrôlées par SHACL
  (étape 7), pas par le raisonneur.

## 6. Itération 2 (prévue)

- Intégrer le module NCBITaxon extrait par `scripts/etape3_extraire_modules.ps1`
  (ENVO n'a pas été retenue à l'étape 2 : voir `thesaurus/ressources/tableau_comparatif.md`).
- Rattacher les cinq types ProGRES aux types COAR et aux sous-classes FaBiO
  (table de correspondance dans `data/correspondances/`).
- Relier les publications aux ODD et ajuster selon les questions de compétence révisées.
