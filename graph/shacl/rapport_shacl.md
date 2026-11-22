# Étape 7 - Rapport de validation SHACL

*Formes : `graph/shacl/formes_g2.ttl` · données : `graph/donnees_g2.ttl`, `thesaurus\thesaurus_g2_v0.1.ttl` (19938 triplets) · outil : pySHACL. Généré par `scripts/etape7_shacl.py`.*

**Conforme : non** — 1 violation(s), 70 avertissement(s), 0 information(s).

| Sévérité | Règle | Nombre | Exemples |
|---|---|---|---|
| Violation | Une publication doit avoir exactement une année de publication (xsd:gYear). | 1 | :pub/G2-016 « Assessment of heterocyclic aromatic amines contents in flame » |
| Warning | La publication n'a aucun mot-clé aligné sur un référentiel (AGROVOC, NALT, NCBI Taxonomy ou thésaurus G2). | 45 | :pub/G2-287 « Two decades of land cover change and anthropogenic pressure  »<br>:pub/G2-203 « Quantification of diversity sampling bias resulting from ric »<br>:pub/G2-096 « Caractéristiques morpho-pédologiques et potentialités agrico »<br>:pub/G2-088 « Amendment with Burkina Faso phosphate rock‑enriched composts »<br>:pub/G2-199 « EVALUATION OF THE EFFICACY OF TWO AROMATIC PLANT EXTRACTS AG » |
| Warning | La publication n'a aucun mot-clé. | 25 | :pub/G2-203 « Quantification of diversity sampling bias resulting from ric »<br>:pub/G2-096 « Caractéristiques morpho-pédologiques et potentialités agrico »<br>:pub/G2-088 « Amendment with Burkina Faso phosphate rock‑enriched composts »<br>:pub/G2-105 « Conservation Agriculture in West and Central Africa »<br>:pub/G2-081 « Sorghum [Sorghum bicolor (L.) Moench] and cowpea [Vigna ungu » |

## Corrections apportées

*À compléter après analyse : pour chaque violation, la cause et la correction (dans le corpus, le script de construction ou les formes).*