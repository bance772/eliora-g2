# Étape 4 - Thésaurus SKOS du groupe G2 (version 0.1)

*ÉLIORA, Master 2 ILSII. Fichier : `thesaurus/thesaurus_g2_v0.1.ttl`.*

## 1. Rôle du thésaurus

L'énoncé demande de construire, dans VocBench, « le schéma de concepts du domaine pour les
notions propres à la recherche burkinabè absentes des référentiels », reliées par
`skos:broader`, avec des libellés en français, en anglais et, quand ils existent, en langues
nationales. Ce thésaurus complète AGROVOC, NALT et NCBI Taxonomy (étape 2) : il donne un
identifiant aux mots-clés que ces référentiels ne couvrent pas, ce qui servira à l'étape 5
(QC4, QC9).

## 2. Méthode de sélection

1. Lecture des 977 mots-clés distincts du corpus (`data/clean/stats/frequences_motcles.csv`).
2. Repérage des notions **propres au contexte burkinabè ou sahélien** : pratiques paysannes,
   produits transformés traditionnels, milieux et zones phytogéographiques, maladies
   fréquentes absentes des référentiels au test de l'étape 2, notions scientifiques nées de
   la recherche sahélienne.
3. Exclusion des notions générales déjà couvertes (jachère, agroforesterie, sécurité
   alimentaire...), qui seront simplement alignées sur AGROVOC à l'étape 5.
4. Regroupement sous 6 concepts de tête, chaque concept recevant un libellé préféré fr / en,
   une définition, des libellés alternatifs et la liste des mots-clés du corpus qu'il
   représente (`skos:scopeNote`).

## 3. Contenu de la version 0.1 (27 concepts)

| Concept de tête | Concepts | Mots-clés du corpus représentés |
|---|---|---|
| Pratique de conservation des eaux et des sols | zaï, cordon pierreux, haie morte, bois raméal fragmenté, régénération naturelle assistée | zaï, stone rows, haies mortes, bois raméaux fragmentés, assisted natural regeneration |
| Aliment ou boisson traditionnel du Burkina Faso | soumbala, bikalga, dolo, zamnè | soumbala, bikalga, dolo, local beer, zamne |
| Milieu ou zone agroécologique sahélo-soudanien | bas-fond, parc agroforestier, forêt classée, zone soudano-sahélienne, secteur sud-soudanien, savane soudanienne | bas-fonds, parcs agroforestiers, forêt classée, sudano sahelian, secteur sud-soudanien, savane soudanienne |
| Cercosporiose | cercosporiose de l'arachide, cercosporiose tardive, cercosporiose du sésame | cercosporioses, cercosporiose tardive, late leaf spot, cercosporasesami |
| Plante alimentaire locale | faux sésame | faux sésame |
| Phénomène hydroclimatique sahélien | paradoxe sahélien | sahelian paradox |

## 4. À compléter par le groupe

- **Libellés en langues nationales** (mooré `@mos`, dioula `@dyu`, fulfulde `@ff`) : plusieurs
  termes sont eux-mêmes d'origine mooré (zaï, bikalga, zamnè) ou mandingue (soumbala).
  À vérifier auprès de locuteurs ou dans Wikidata, comme le prévoit l'énoncé.
- **Circuit de validation VocBench** : chaque concept est au statut « proposé » ; un second
  étudiant doit le valider ou le corriger.
- **Notions à examiner** (sens à confirmer avant de les ajouter) : kokorowé, massili.

## 5. Mots-clés qui ne relèvent pas du thésaurus

- **Toponymes** (à traiter par GeoNames, QC6) : Ouagadougou, Fada N'Gourma, Kombissiri,
  Niangoloko, Réo, Boudtenga, Yamtenga, Nasso, réservoir de Samandéni, Sourou, Nakanbé, Kou,
  forêt de Gourga, bassin de Tougou, parc national du W.
- **Hors domaine** : une partie des publications de « Sciences biologiques » relève de la santé
  humaine (HIV, cancer du sein, méningite, COVID-19, drépanocytose...) ou de l'éducation
  (élèves, enseignants). C'est une observation à signaler dans l'article : le classement
  disciplinaire de ProGRES mélange des domaines que l'on attendrait dans le groupe G1 (Santé).
- **Défauts de saisie** (à normaliser, pas à créer) : « glycine max l », « anopheles gambiae
  s.l », « allium cepal », « sorghu m bicolor », « spermophagusniger », « a lcohol content »,
  mots-clés concaténés sans séparateur (« anthropogenic pressurebontioli... »), chiffres
  issus de l'interface ProGRES (1078, 10947, 129, 49).
