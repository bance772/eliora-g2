# Étape 5 - Accord inter-annotateurs et précision de l'alignement automatique

*200 propositions jugées indépendamment par deux annotateurs. Généré par `scripts/etape5_kappa.py`.*

## Accord inter-annotateurs (kappa de Cohen)

| Décision | Accord observé | Kappa | Interprétation (Landis et Koch) |
|---|---|---|---|
| 5 catégories | 77.5 % | 0.30 | faible |
| Acceptable / faux | 97.5 % | 0.69 | substantiel |

## Matrice de confusion (lignes : A, colonnes : B)

| A \ B | exact | proche | plus_large | plus_etroit | faux |
|---|---|---|---|---|---|
| exact | 145 | 14 | 6 | 1 | 1 |
| proche | 2 | 2 | 0 | 3 | 1 |
| plus_large | 6 | 0 | 1 | 0 | 0 |
| plus_etroit | 7 | 1 | 0 | 1 | 1 |
| faux | 1 | 1 | 0 | 0 | 6 |

## Précision de l'approche automatique (cas d'accord)

- Globale : 96.1 % (n=155)
- AGROVOC : 99.1 % (n=117)
- NALT : 82.8 % (n=29)
- NCBITaxon : 100.0 % (n=9)
- niveau « exact » : 100.0 % (n=143)
- niveau « partiel » : 44.4 % (n=9)
- niveau « variante » : 66.7 % (n=3)

## Type de correspondance SKOS retenu (cas d'accord)

- skos:exactMatch (exact) : 145
- rejeté (faux) : 6
- skos:closeMatch (proche) : 2
- skos:narrowMatch (plus_etroit) : 1
- skos:broadMatch (plus_large) : 1

## Désaccords : 45

À trancher ensemble (`desaccords.csv`) ; la décision finale est saisie dans VocBench.