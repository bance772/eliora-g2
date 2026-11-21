# Collecte manuelle d'une fiche ProGRES (méthode de secours)

À utiliser si le script `scripts/collecte_progres.py` ne fonctionne pas, ou pour compléter
une fiche mal extraite. Le modèle à remplir est `data/raw/modele_saisie_manuelle.csv`
(mêmes colonnes que le corpus produit par le script).

## 1. Trouver les publications d'une discipline

1. Ouvrir https://www.progres.ujkz.gov.bf/publications/liste
2. Dans la colonne « Thématiques », cliquer sur la discipline. Adresses directes :

| Discipline | Adresse | Publications (21/11/2026) |
|---|---|---|
| Sciences biologiques | https://www.progres.ujkz.gov.bf/publications/liste?rechercheDisc=6 | 2314 |
| Agriculture, sylviculture et pêche | https://www.progres.ujkz.gov.bf/publications/liste?rechercheDisc=12 | 184 |
| Entomologie | https://www.progres.ujkz.gov.bf/publications/liste?rechercheDisc=27 | 114 |
| Phytopathologie | https://www.progres.ujkz.gov.bf/publications/liste?rechercheDisc=28 | 59 |
| Environnement | https://www.progres.ujkz.gov.bf/publications/liste?rechercheDisc=39 | 104 |

## 2. Remplir une ligne par publication

Cliquer sur le titre pour ouvrir la page de détail, puis recopier :

| Colonne | Où la trouver sur la page | Règle |
|---|---|---|
| `id_publication` | - | G2-001, G2-002… dans l'ordre de saisie |
| `id_progres` | le nombre dans l'adresse : `/publications/15476/details` → 15476 | évite les doublons |
| `url` | l'adresse de la page | copier-coller |
| `titre` | Titre | tel quel |
| `resume` | Résumé | texte complet, sans retour à la ligne |
| `mots_cles` | Mots-clés | tels quels, séparés par des virgules |
| `discipline` | Discipline | libellé exact de ProGRES |
| `annee` | Année | 4 chiffres |
| `revue` | Revue | tel quel |
| `doi` | Lien de l'article, s'il commence par `https://doi.org/` | seulement la partie `10.xxxx/...` |
| `type` | Type | article, communication, thèse, prépublication, autre |
| `id_auteurs` | Auteur(s) tagués | **jamais les noms** : AUT-0001, AUT-0002… (voir ci-dessous) |
| `nb_auteurs_tagues` | Auteur(s) tagués | nombre de personnes |

## 3. Anonymiser les auteurs

Tenir **sur son propre PC uniquement** un petit tableau « nom → identifiant » :
la première personne rencontrée devient AUT-0001, la suivante AUT-0002, et ainsi de suite.
Le même chercheur garde toujours le même identifiant. Ce tableau ne va **jamais** dans le dépôt
Git (règle de l'énoncé : aucune donnée personnelle).

## 4. Se répartir le travail (groupe de 4)

| Membre | Discipline(s) | Fiches |
|---|---|---|
| Membre 1 | Sciences biologiques | 61 |
| Membre 2 | Agriculture, sylviculture et pêche | 60 |
| Membre 3 | Entomologie | 60 |
| Membre 4 | Phytopathologie (toutes) + Environnement | 59 + 60 |

Pour choisir les fiches sans biais, prendre une page sur deux de la liste plutôt que les
premières pages seulement, et noter les pages parcourues dans le journal de collecte.

## 5. Enregistrer correctement le fichier

Dans Excel : *Fichier > Enregistrer sous > CSV UTF-8 (délimité par des virgules)*.
Le script de l'étape 1 accepte les séparateurs « ; » et « , ».
