#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ÉLIORA - Groupe G2 (Agriculture et environnement)
Étape 5 : alignement automatique des mots-clés sur les référentiels retenus

Pour CHAQUE mot-clé distinct du corpus, le script cherche un concept candidat dans
les trois ressources retenues à l'étape 2 :
    AGROVOC        (Skosmos REST de la FAO, dans la langue du mot-clé)
    NALT           (Skosmos REST de l'USDA, anglais et espagnol seulement)
    NCBI Taxonomy  (OLS4, noms d'organismes)

Méthode (annotateur lexical, documentée pour l'article) :
    1. recherche du libellé tel quel                       -> niveau « exact »
    2. recherche de variantes normalisées : singulier/pluriel, suppression de
       l'autorité (« l », « l. ») et de « s.l », « sp. », « spp », parenthèses,
       tirets                                              -> niveau « variante »
    3. recherche par préfixe (« mot* »)                    -> niveau « partiel »
    4. sinon                                                -> niveau « absent »

Sorties (thesaurus/alignements/) :
    alignements_auto.csv      un mot-clé par ligne, candidat de chaque ressource
    couverture_auto.md        taux de couverture par ressource, par langue, combiné
    annotation_A.csv          échantillon de 200 propositions à juger (annotateur A)
    annotation_B.csv          même échantillon, vierge (annotateur B, sans voir A)

Utilisation (depuis la racine du dépôt) :
    python scripts/etape5_alignement_auto.py
    python scripts/etape5_alignement_auto.py --limite 20     # essai rapide
Le script garde un cache (thesaurus/alignements/cache_api.json) : s'il est
interrompu, il reprend là où il s'était arrêté.
"""

import argparse
import json
import random
import re
import time
from pathlib import Path

import pandas as pd
import requests

AGROVOC = "https://agrovoc.fao.org/browse/rest/v1/agrovoc/search"
NALT = "https://lod.nal.usda.gov/rest/v1/nalt/search"
OLS = "https://www.ebi.ac.uk/ols4/api/search"
RESSOURCES = ["AGROVOC", "NALT", "NCBITaxon"]
ORDRE_NIVEAUX = ["exact", "variante", "partiel", "absent", "erreur"]

SESSION = requests.Session()
SESSION.headers["User-Agent"] = "ELIORA-G2-etudiants-UJKZ/1.0 (projet pedagogique)"


# ---------- Cache des appels (reprise après interruption) ----------
class Cache:
    def __init__(self, chemin):
        self.chemin = chemin
        self.d = json.loads(chemin.read_text(encoding="utf-8")) if chemin.exists() else {}
        self.n = 0

    def get(self, url, params, pause):
        cle = url + "?" + "&".join(f"{k}={v}" for k, v in sorted(params.items()))
        if cle in self.d:
            return self.d[cle]
        rep = None
        for essai in range(3):
            try:
                r = SESSION.get(url, params=params, timeout=25)
                if r.status_code == 200:
                    rep = r.json()
                    break
            except (requests.RequestException, ValueError):
                pass
            time.sleep(3 * (essai + 1))
        time.sleep(pause)
        if rep is not None:
            self.d[cle] = rep
            self.n += 1
            if self.n % 50 == 0:
                self.sauver()
        return rep

    def sauver(self):
        self.chemin.write_text(json.dumps(self.d, ensure_ascii=False), encoding="utf-8")


def norm(t):
    return " ".join(str(t).lower().replace("-", " ").split())


# ---------- Variantes normalisées d'un mot-clé ----------
def variantes(mot):
    v = []
    m = mot.strip()
    m2 = re.sub(r"\s*\(.*?\)?$", "", m).strip()                                  # parenthèses
    m2 = re.sub(r"\s+(l\.?|s\.\s?l\.?|s\.l|sp\.?|spp\.?|l\. yield)$", "", m2).strip()  # autorité, s.l, sp.
    m2 = m2.replace("-", " ")
    for x in (m2,):
        if x and x != m:
            v.append(x)
    base = m2 or m
    mots = base.split()
    if mots:
        dernier = mots[-1]
        if dernier.endswith("ies") and len(dernier) > 4:
            v.append(" ".join(mots[:-1] + [dernier[:-3] + "y"]))
        elif dernier.endswith(("s", "x")) and len(dernier) > 3:
            v.append(" ".join(mots[:-1] + [dernier[:-1]]))
        else:
            v.append(" ".join(mots[:-1] + [dernier + "s"]))
    return [x for x in dict.fromkeys(v) if x and x != m]


# ---------- Recherche dans une ressource ----------
def skosmos(cache, url, mot, langue, pause, langues_dispo):
    params = {"query": mot}
    if langue in ("fr", "en", "es") and (langues_dispo is None or langue in langues_dispo):
        params["lang"] = langue
    rep = cache.get(url, params, pause)
    if rep is None:
        return None
    res = rep.get("results", [])
    for r in res:
        etiq = r.get("matchedPrefLabel") or r.get("altLabel") or r.get("prefLabel", "")
        if norm(etiq) == norm(mot) or norm(r.get("prefLabel", "")) == norm(mot):
            return r.get("uri", ""), r.get("prefLabel", "")
    if res:
        return res[0].get("uri", ""), res[0].get("prefLabel", "")
    return ("", "")


def chercher_skosmos(cache, url, mot, langue, pause, langues_dispo):
    if langues_dispo and langue in ("fr", "en", "es") and langue not in langues_dispo:
        return "absent", "", ""          # ressource sans cette langue (ex. NALT en français)
    r = skosmos(cache, url, mot, langue, pause, langues_dispo)
    if r is None:
        return "erreur", "", ""
    if r[0]:
        return "exact", r[0], r[1]
    for v in variantes(mot):
        r = skosmos(cache, url, v, langue, pause, langues_dispo)
        if r and r[0]:
            return "variante", r[0], r[1]
    r = skosmos(cache, url, mot + "*", langue, pause, langues_dispo)
    if r and r[0]:
        return "partiel", r[0], r[1]
    return "absent", "", ""


def ols_ncbi(cache, mot, pause):
    def requete(terme, exact):
        rep = cache.get(OLS, {"q": terme, "ontology": "ncbitaxon", "exact": exact,
                              "queryFields": "label,synonym", "rows": 1}, pause)
        if rep is None:
            return None
        docs = rep.get("response", {}).get("docs", [])
        return (docs[0].get("iri", ""), docs[0].get("label", "")) if docs else ("", "")

    r = requete(mot, "true")
    if r is None:
        return "erreur", "", ""
    if r[0]:
        return "exact", r[0], r[1]
    for v in variantes(mot):
        r = requete(v, "true")
        if r and r[0]:
            return "variante", r[0], r[1]
    # préfixe : on n'accepte que si le libellé trouvé commence par le mot-clé
    # (évite les faux positifs du type « burkina faso » -> nom de souche)
    r = requete(mot, "false")
    if r and r[0] and norm(r[1]).startswith(norm(mot)) and len(mot.split()) >= 2:
        return "partiel", r[0], r[1]
    return "absent", "", ""


def meilleur(ligne):
    """Meilleur candidat toutes ressources confondues (priorité au niveau, puis AGROVOC > NALT > NCBI)."""
    cands = [(ORDRE_NIVEAUX.index(ligne[f"{r}_niveau"]), i, r) for i, r in enumerate(RESSOURCES)
             if ligne[f"{r}_niveau"] in ("exact", "variante", "partiel")]
    if not cands:
        return None
    _, _, r = min(cands)
    return r


def main():
    p = argparse.ArgumentParser(description="ÉLIORA G2 - Étape 5 : alignement automatique")
    p.add_argument("--frequences", default="data/clean/stats/frequences_motcles.csv")
    p.add_argument("--sortie", default="thesaurus/alignements")
    p.add_argument("--limite", type=int, help="ne traiter que les N premiers mots-clés (essai)")
    p.add_argument("--echantillon", type=int, default=200)
    p.add_argument("--graine", type=int, default=2026)
    p.add_argument("--pause", type=float, default=0.25)
    args = p.parse_args()

    sortie = Path(args.sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    cache = Cache(sortie / "cache_api.json")

    freq = pd.read_csv(args.frequences, dtype={"mot_cle": str}).dropna(subset=["mot_cle"])
    # Écarte les parasites d'interface (nombres seuls)
    freq = freq[~freq["mot_cle"].str.fullmatch(r"[\d\s.]+")]
    if args.limite:
        freq = freq.head(args.limite)

    lignes = []
    t0 = time.time()
    for i, (_, f) in enumerate(freq.iterrows(), 1):
        mot, langue = f["mot_cle"], f["langue"]
        res = {"mot_cle": mot, "langue": langue, "frequence": f["frequence"]}
        if langue == "toponyme":
            # Les lieux relèvent de GeoNames (QC6) : non alignés ici
            for r in RESSOURCES:
                res[f"{r}_niveau"], res[f"{r}_uri"], res[f"{r}_libelle"] = "hors_champ", "", ""
        else:
            res["AGROVOC_niveau"], res["AGROVOC_uri"], res["AGROVOC_libelle"] = \
                chercher_skosmos(cache, AGROVOC, mot, langue, args.pause, None)
            res["NALT_niveau"], res["NALT_uri"], res["NALT_libelle"] = \
                chercher_skosmos(cache, NALT, mot, langue, args.pause, ("en", "es"))
            res["NCBITaxon_niveau"], res["NCBITaxon_uri"], res["NCBITaxon_libelle"] = \
                ols_ncbi(cache, mot, args.pause)
        lignes.append(res)
        if i % 25 == 0 or i == len(freq):
            ecoule = time.time() - t0
            print(f"[{i:>4}/{len(freq)}] {mot[:40]:<40} ({ecoule / 60:.1f} min)")
    cache.sauver()

    df = pd.DataFrame(lignes)
    df["meilleure_ressource"] = df.apply(meilleur, axis=1)
    df.to_csv(sortie / "alignements_auto.csv", index=False, encoding="utf-8")

    # ---------- Couverture ----------
    champ = df[df["langue"] != "toponyme"]
    def taux(sous, cond):
        return f"{cond(sous).sum() / max(len(sous), 1) * 100:.1f} %"

    def couvert(r, niveaux):
        return lambda s: s[f"{r}_niveau"].isin(niveaux)

    def combine(niveaux):
        return lambda s: s[[f"{r}_niveau" for r in RESSOURCES]].isin(niveaux).any(axis=1)

    E, EV, EVP = ["exact"], ["exact", "variante"], ["exact", "variante", "partiel"]
    md = [
        "# Étape 5 - Couverture automatique des mots-clés du corpus G2",
        "",
        f"*{len(champ)} mots-clés distincts alignés (toponymes exclus : {len(df) - len(champ)}, "
        "traités par GeoNames). Généré par `scripts/etape5_alignement_auto.py`. "
        "Taux **avant validation manuelle** : la précision est mesurée sur l'échantillon annoté.*",
        "",
        "## Couverture par ressource",
        "",
        "| Ressource | Exact | Exact + variante | Exact + variante + partiel |",
        "|---|---|---|---|",
    ]
    for r in RESSOURCES:
        md.append(f"| {r} | {taux(champ, couvert(r, E))} | {taux(champ, couvert(r, EV))} | "
                  f"{taux(champ, couvert(r, EVP))} |")
    md.append(f"| **Combinée (au moins une)** | {taux(champ, combine(E))} | {taux(champ, combine(EV))} | "
              f"{taux(champ, combine(EVP))} |")

    md += ["", "## Couverture (exact + variante) selon la langue du mot-clé", ""]
    langues = [l for l in ("fr", "en", "latin", "sigle", "indetermine") if l in set(champ["langue"])]
    md.append("| Ressource | " + " | ".join(f"{l} (n={(champ['langue'] == l).sum()})" for l in langues) + " |")
    md.append("|---|" + "---|" * len(langues))
    for r in RESSOURCES:
        md.append(f"| {r} | " + " | ".join(taux(champ[champ["langue"] == l], couvert(r, EV)) for l in langues) + " |")
    md.append("| **Combinée** | " + " | ".join(taux(champ[champ["langue"] == l], combine(EV)) for l in langues) + " |")

    md += ["", "## Couverture pondérée par la fréquence (occurrences)", ""]
    poids = champ["frequence"].astype(int)
    for r in RESSOURCES:
        c = couvert(r, EV)(champ)
        md.append(f"- {r} : {poids[c].sum() / poids.sum() * 100:.1f} % des occurrences")
    c = combine(EV)(champ)
    md.append(f"- Combinée : {poids[c].sum() / poids.sum() * 100:.1f} % des occurrences")

    non_couverts = champ[~combine(EVP)(champ)].sort_values("frequence", ascending=False)
    md += ["", f"## Mots-clés couverts par aucune ressource ({len(non_couverts)})", "",
           ", ".join(non_couverts["mot_cle"].head(60)) + (" …" if len(non_couverts) > 60 else ""),
           "", "*Liste complète : filtrer `alignements_auto.csv` sur les trois colonnes « absent ».*"]
    erreurs = (champ[[f"{r}_niveau" for r in RESSOURCES]] == "erreur").any(axis=1).sum()
    if erreurs:
        md += ["", f"⚠️ {erreurs} mots-clés ont eu une erreur réseau : relancer le script (le cache garde le reste)."]
    (sortie / "couverture_auto.md").write_text("\n".join(md), encoding="utf-8")

    # ---------- Échantillon de 200 propositions à valider (double annotation) ----------
    props = champ[champ["meilleure_ressource"].notna()].copy()
    rnd = random.Random(args.graine)
    n = min(args.echantillon, len(props))
    # tirage stratifié par langue (proportionnel)
    parts = []
    for langue, groupe in props.groupby("langue"):
        k = max(1, round(n * len(groupe) / len(props)))
        parts.append(groupe.sample(n=min(k, len(groupe)), random_state=rnd.randint(0, 10**6)))
    ech = pd.concat(parts).head(n).sample(frac=1, random_state=args.graine).reset_index(drop=True)
    annot = pd.DataFrame({
        "id": [f"E{i + 1:03d}" for i in range(len(ech))],
        "mot_cle": ech["mot_cle"],
        "langue": ech["langue"],
        "ressource": ech["meilleure_ressource"],
        "niveau_auto": [row[f"{row['meilleure_ressource']}_niveau"] for _, row in ech.iterrows()],
        "concept_propose": [row[f"{row['meilleure_ressource']}_libelle"] for _, row in ech.iterrows()],
        "uri": [row[f"{row['meilleure_ressource']}_uri"] for _, row in ech.iterrows()],
        "jugement": "",
        "commentaire": "",
    })
    entete = ("# Valeurs possibles pour « jugement » : exact | proche | plus_large | plus_etroit | faux\n"
              "# exact = même sens ; proche = sens très voisin ; plus_large = le concept proposé est plus général ;\n"
              "# plus_etroit = il est plus précis ; faux = sans rapport. Juger SEUL, sans voir l'autre fichier.\n")
    for nom in ("annotation_A.csv", "annotation_B.csv"):
        chemin = sortie / nom
        if chemin.exists():
            print(f"{nom} existe déjà : non écrasé (supprimez-le pour regénérer l'échantillon).")
            continue
        with open(chemin, "w", encoding="utf-8-sig", newline="") as fh:
            fh.write(entete)
            annot.to_csv(fh, index=False, sep=";")

    print(f"\nTerminé : {len(df)} mots-clés traités. Résultats dans {sortie.resolve()}")
    print((sortie / "couverture_auto.md").read_text(encoding="utf-8").split("## Couverture (exact")[0])


if __name__ == "__main__":
    main()
