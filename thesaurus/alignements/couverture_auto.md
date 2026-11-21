# Étape 5 - Couverture automatique des mots-clés du corpus G2

*963 mots-clés distincts alignés (toponymes exclus : 10, traités par GeoNames). Généré par `scripts/etape5_alignement_auto.py`. Taux **avant validation manuelle** : la précision est mesurée sur l'échantillon annoté.*

## Couverture par ressource

| Ressource | Exact | Exact + variante | Exact + variante + partiel |
|---|---|---|---|
| AGROVOC | 32.4 % | 42.0 % | 46.7 % |
| NALT | 31.3 % | 34.3 % | 40.8 % |
| NCBITaxon | 10.9 % | 12.5 % | 12.8 % |
| **Combinée (au moins une)** | 46.7 % | 52.4 % | 57.8 % |

## Couverture (exact + variante) selon la langue du mot-clé

| Ressource | fr (n=247) | en (n=602) | latin (n=57) | sigle (n=17) | indetermine (n=40) |
|---|---|---|---|---|---|
| AGROVOC | 39.7 % | 41.5 % | 56.1 % | 35.3 % | 45.0 % |
| NALT | 0.0 % | 45.3 % | 66.7 % | 0.0 % | 47.5 % |
| NCBITaxon | 10.9 % | 7.1 % | 71.9 % | 11.8 % | 17.5 % |
| **Combinée** | 44.1 % | 53.8 % | 73.7 % | 41.2 % | 57.5 % |

## Couverture pondérée par la fréquence (occurrences)

- AGROVOC : 46.5 % des occurrences
- NALT : 37.1 % des occurrences
- NCBITaxon : 14.1 % des occurrences
- Combinée : 57.1 % des occurrences

## Mots-clés couverts par aucune ressource (406)

biodemographic parameters, activités larvicides, admixture, aedes mosquitoes, agroforestry parklands, biogenic structures, cercosporidum personatum, extraits organiques, kdr mutations, meteorological drought, molecular diagnosis, nitrogen availability, physicochemical quality, plants host species, population structure, rainfall variability, sahelian region, subsurface modeling, west african sahel, zio river, 100 seed weight, 16s rrna sequences, a lcohol content, abandon, activités humaines, adn circulaire, adulticidal, aedes-borne diseases, africa hackberry, agarase, agricultural reuse, agro-morphological traits, agroecological practices, agroforestry parkland, agronomic value, agropastoral pratices, agrosystème, air quality pollutants dust concentration and passive diffusion, allium cepal, alternia solani biofungicides colletotrichum sp. plant extracts tomato, amendements ligneux, anomaly detection, anopheles gambiae complex, anthropization, anthropogenic pressurebontioliconservationlandsatprotected areanature-based solutionsburkina faso, antimigratory, antiproliferative, aqueous neem seed extract, aquifer recharge, arboviruses (dengue, aridity gradient, arima model, as-pcr, associated pathologies, association céréales-légumineuses, augmentative release, aurantiomarginatinae / brunneodermatinae / mamillatinae / sous-section oleiferinae subsect. nov. / russula fissurata sp. nov. / russula oculata sp. nov. / russula sankarae sp. nov. / russula turpis sp. nov. / russula oleifera / russulaceae, available habitat, b-amylase, b-glucanase …

*Liste complète : filtrer `alignements_auto.csv` sur les trois colonnes « absent ».*