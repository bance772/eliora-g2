# Étape 5 - Précision de l'alignement automatique (annotateur A)

*200 propositions jugées à la main sur un échantillon de 200, tiré au hasard et stratifié par langue. Généré par `scripts/etape5_precision.py`. Le kappa de Cohen nécessite un second annotateur (`scripts/etape5_kappa.py`).*

## Répartition des jugements

| Jugement | Correspondance SKOS | Nombre | Part |
|---|---|---|---|
| exact | skos:exactMatch | 167 | 83.5 % |
| proche | skos:closeMatch | 8 | 4.0 % |
| plus_large | skos:broadMatch | 7 | 3.5 % |
| plus_etroit | skos:narrowMatch | 10 | 5.0 % |
| faux | rejeté | 8 | 4.0 % |

## Précision

- **Précision (propositions acceptables, tout sauf « faux ») : 96.0 %**
- Précision stricte (exact seulement) : 83.5 %
- Exact ou proche : 87.5 %

### Par ressource

| Ressource | n | Acceptable | Exact |
|---|---|---|---|
| AGROVOC | 148 | 98.0 % | 84.5 % |
| NALT | 41 | 87.8 % | 75.6 % |
| NCBITaxon | 11 | 100.0 % | 100.0 % |

### Par niveau automatique

| Niveau automatique | n | Acceptable | Exact |
|---|---|---|---|
| exact | 166 | 100.0 % | 99.4 % |
| partiel | 18 | 61.1 % | 11.1 % |
| variante | 16 | 93.8 % | 0.0 % |

### Par langue

| Langue | n | Acceptable | Exact |
|---|---|---|---|
| en | 127 | 97.6 % | 87.4 % |
| fr | 43 | 95.3 % | 69.8 % |
| indetermine | 9 | 77.8 % | 77.8 % |
| latin | 16 | 100.0 % | 93.8 % |
| sigle | 5 | 80.0 % | 80.0 % |

## Propositions jugées fausses (8)

| id | mot-clé | ressource | niveau | concept proposé |
|---|---|---|---|---|
| E061 | sensitivity | NALT | partiel | herbicide resistance |
| E064 | pyod | NALT | partiel | pyoderma |
| E134 | dolo | AGROVOC | partiel | dolomite |
| E144 | polymorphism | AGROVOC | partiel | polymorphisme |
| E180 | dna-b | NALT | partiel | DNA barcoding |
| E184 | réo | AGROVOC | partiel | infection par le réovirus |
| E193 | lamp (loop-mediated isothermal amplification | NALT | variante | lamps |
| E195 | hpv | NALT | partiel | High Plains wheat mosaic emaravirus |

## Couverture validée estimée

- Couverture automatique (exact, variante ou partiel) : 557 / 963 = 57.8 %
- Couverture corrigée par la précision observée par niveau : **≈ 55.4 %**

*Estimation : chaque niveau automatique est pondéré par la part de propositions jugées acceptables pour ce niveau dans l'échantillon.*
- Langue fr (n=247) : couverture validée estimée ≈ 46.2 %
- Langue en (n=602) : couverture validée estimée ≈ 56.6 %
- Langue latin (n=57) : couverture validée estimée ≈ 75.2 %