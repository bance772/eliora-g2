# Étape 6 - Résultats des requêtes SPARQL (questions de compétence)

*Graphe interrogé : graph/donnees_g2.ttl, graph/referentiels_extraits.ttl, thesaurus\thesaurus_g2_v0.1.ttl (25026 triplets). Généré par `scripts/etape6_requetes.py`.*

## QC01_publications_annee_discipline

**QC1 - Combien de publications du domaine par année et par discipline ProGRES ?**

Requête : `graph/sparql/QC01_publications_annee_discipline.rq` · 72 lignes · résultat complet : `graph/resultats/QC01_publications_annee_discipline.csv`

| annee | discipline | publications |
|---|---|---|
| 2026 | Agriculture, sylviculture et pêche | 4 |
| 2026 | Entomologie | 4 |
| 2026 | Environnement | 3 |
| 2026 | Phytopathologie | 3 |
| 2026 | Sciences biologiques | 5 |
| 2025 | Agriculture, sylviculture et pêche | 8 |
| 2025 | Entomologie | 14 |
| 2025 | Environnement | 8 |
| 2025 | Phytopathologie | 6 |
| 2025 | Sciences biologiques | 8 |

## QC02_cereales_hierarchie_agrovoc

**QC2 - Quelles publications traitent d'une céréale (ou graminée cultivée) ou de l'une de ses**

Requête : `graph/sparql/QC02_cereales_hierarchie_agrovoc.rq` · 10 lignes · résultat complet : `graph/resultats/QC02_cereales_hierarchie_agrovoc.csv`

| annee | titre | motcle | racine |
|---|---|---|---|
| 2026 | The STICS intercrop model accurately reproduces interspecific interact | millet | cereals |
| 2026 | The STICS intercrop model accurately reproduces interspecific interact | sorghum | Poaceae |
| 2025 | Combined effect of Millet-Cowpea intercropping and biopesticide applic | pearl millet | cereals |
| 2025 | Combined effect of Millet-Cowpea intercropping and biopesticide applic | pearl millet | Poaceae |
| 2025 | Effects of Fertilizer and Soil Type on the Agro-Morphological Paramete | sorghum | Poaceae |
| 2023 | Chemical Composition of Essential Oil of Cymbopogon schoenanthus (L.)  | cymbopogon schoenanthus | Poaceae |
| 2022 | Evaluation of the Productivity of Hybrid Varieties of Maize (Zea Mays  | zea mays | Poaceae |
| 2021 | Genetic Diversity of Local Rice Accessions Cultivated in Guinea Based  | oryza | Poaceae |
| 2020 | Chemical composition, antioxidant, anti-inflammatory and antiprolifera | cymbopogon nardus | Poaceae |
| 2019 | Physicochemical and Microbiological Qualities of Traditional Cereal-Ba | cereal | cereals |

## QC03_ravageurs_pathogenes_ncbi

**QC3 - Quelles publications portent sur un ravageur ou un agent pathogène (insecte, champignon,**

Requête : `graph/sparql/QC03_ravageurs_pathogenes_ncbi.rq` · 68 lignes · résultat complet : `graph/resultats/QC03_ravageurs_pathogenes_ncbi.csv`

| titre | organisme | groupe | cultures |
|---|---|---|---|
| Population dynamics and infestation level of Tetranychus evansi Baker  | tetranychus evansi | Arachnida | tomato |
| THE INFLUENCE OF FOUR PLANTS ON THE BIOLOGICAL PARAMETERS OF THE TOMAT | tetranychus evansi | Arachnida |  |
| Evaluation of cowpea varietal response to bacterial blight in Burkina  | xanthomonas citri pv. vignicola | Bacteria | cowpea |
| Lutte biologique contre les cercosporioses de l'arachide à l'aide de f | akanthomyces lecanii | Fungi |  |
| Akanthomyces lecanii, un hyperparasite dans le bio-contrôle de la cerc | akanthomyces lecanii | Fungi |  |
| PROPRIETES INSECTICIDES DE L'HUILE FIXE ET DES EXTRAITS TERPENIQUES DE | drosophila sp | Fungi |  |
| Morphological and Molecular Identification of Fungi Associated with Se | fungi | Fungi |  |
| Taxonomical study of the genus Amanita from Western Burkina Faso. | fungi | Fungi |  |
| Biocontrol of rust and leaf spots diseases of peanut using culture fil | rust | Fungi | peanut |
| Assessment of Incidence, Severity and Farmers' Perceptions of Peanut R | puccinia arachidis | Fungi |  |

## QC04_pratiques_ces_thesaurus

**QC4 - Quelles publications étudient des pratiques de conservation des eaux et des sols**

Requête : `graph/sparql/QC04_pratiques_ces_thesaurus.rq` · 8 lignes · résultat complet : `graph/resultats/QC04_pratiques_ces_thesaurus.csv`

| pratique | titre |
|---|---|
| bois raméal fragmenté | Effet des amendements à base de résidus de Piliostigma reticulatum enr |
| bois raméal fragmenté | Jachère et amendement ligneux: quelles potentialités dans la réhabilit |
| cordon pierreux | Assessment of the Influence of zaï, Stone Rows, and Organo-mineral Fer |
| cordon pierreux | Effects of Spacing Between Stone Rows on the Chemical and Biological F |
| haie morte | Problématique des haies mortes dans paysage agraire de la province du  |
| régénération naturelle assistée | Does the social status of farmers determine the sustainable management |
| régénération naturelle assistée | Study of floristic diversity and structural dynamics of some species p |
| zaï | Assessment of the Influence of zaï, Stone Rows, and Organo-mineral Fer |

## QC05_vecteurs_ravageurs_insectes

**QC5 - Quelles publications portent sur un insecte vecteur ou ravageur (ou un de ses sous-taxons),**

Requête : `graph/sparql/QC05_vecteurs_ravageurs_insectes.rq` · 40 lignes · résultat complet : `graph/resultats/QC05_vecteurs_ravageurs_insectes.csv`

| insecte | titre | themes |
|---|---|---|
| black soldier fly | Potential of black soldier fly larvae, Hermetia illucens (Diptera: Str |  |
| caryedon serratus | Study of Some Biodemographic Parameters of Caryedon serratus Olivier ( |  |
| insects | Farmers' Perception of Midge Impact on Sorghum Grains Production in Bu |  |
| scarabaeidae | Les effets à court terme de certaines activités de restauration sur la |  |
| spermophagus niger | Morphological identification and assessment of biodemographic paramete |  |
| spermophagus niger | Insecticidal activity of Jatropha curcas and Ocimum canum powders agai | biopesticides, pest control |
| spermophagus niger | First Assessment of the Reproductive Potential of Spermophagus niger ( |  |
| thrips | Efficacité comparée des huiles de neem (Azadirachta indica A. Juss) co |  |
| tsetse fly | Evaluation of different blood‑feeding frequencies on Glossina palpalis |  |
| age | CARACTERISTIQUES SOCIODEMOGRAPHIQUES DES MERES ET PRATIQUES D'ALIMENTA |  |

## QC06_terrains_etude

**QC6 - Quels terrains d'étude apparaissent dans les publications, et combien de fois ?**

Requête : `graph/sparql/QC06_terrains_etude.rq` · 10 lignes · résultat complet : `graph/resultats/QC06_terrains_etude.csv`

| lieu | publications |
|---|---|
| burkina faso | 79 |
| west africa | 6 |
| sahel | 5 |
| ouagadougou | 4 |
| afrique de l'ouest | 2 |
| sub-saharan africa | 2 |
| togo | 2 |
| africa | 1 |
| benin | 1 |
| fada n'gourma | 1 |

## QC07_auteurs_par_theme

**QC7 - Quels auteurs (anonymisés) publient le plus sur un thème donné, ici les sols ?**

Requête : `graph/sparql/QC07_auteurs_par_theme.rq` · 15 lignes · résultat complet : `graph/resultats/QC07_auteurs_par_theme.csv`

| auteur | publications |
|---|---|
| AUT-0071 | 8 |
| AUT-0067 | 7 |
| AUT-0069 | 3 |
| AUT-0074 | 2 |
| AUT-0100 | 2 |
| AUT-0104 | 2 |
| AUT-0110 | 2 |
| AUT-0046 | 1 |
| AUT-0061 | 1 |
| AUT-0065 | 1 |

## QC08_couverture_par_langue

**QC8 - Quelle part des mots-clés est alignée sur AGROVOC, NALT ou NCBI Taxonomy,**

Requête : `graph/sparql/QC08_couverture_par_langue.rq` · 4 lignes · résultat complet : `graph/resultats/QC08_couverture_par_langue.csv`

| langue | motscles | agrovoc | nalt | ncbi | auMoinsUne |
|---|---|---|---|---|---|
| eng | 600 | 250 | 273 | 40 | 324 |
| fra | 246 | 98 | 0 | 27 | 109 |
| autre | 61 | 24 | 19 | 9 | 30 |
| lat | 57 | 32 | 38 | 41 | 42 |

## QC09_motscles_non_couverts

**QC9 - Quels mots-clés ne sont couverts par aucun référentiel international,**

Requête : `graph/sparql/QC09_motscles_non_couverts.rq` · 409 lignes · résultat complet : `graph/resultats/QC09_motscles_non_couverts.csv`

| motcle | frequence | conceptG2 |
|---|---|---|
| biodemographic parameters | 4 |  |
| kdr mutations | 2 |  |
| agroforestry parklands | 2 |  |
| biogenic structures | 2 |  |
| cercosporidum personatum | 2 | cercosporiose tardive |
| insecticide treated nets | 2 |  |
| insecticide-treated nets | 2 |  |
| meteorological drought | 2 |  |
| molecular diagnosis | 2 |  |
| nitrogen availability | 2 |  |

## QC10_objectifs_developpement_durable

**QC10 - À quels Objectifs de développement durable se rattachent les publications du domaine ?**

Requête : `graph/sparql/QC10_objectifs_developpement_durable.rq` · 5 lignes · résultat complet : `graph/resultats/QC10_objectifs_developpement_durable.csv`

| odd | publications |
|---|---|
| ODD 2 - Faim zéro | 110 |
| ODD 15 - Vie terrestre | 80 |
| ODD 3 - Bonne santé et bien-être | 62 |
| ODD 13 - Mesures relatives à la lutte contre les changements climatiqu | 36 |
| ODD 6 - Eau propre et assainissement | 35 |
