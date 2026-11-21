#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ÉLIORA - Groupe G2 (Agriculture et environnement)
Étape 1 : analyse du corpus ProGRES

Ce script reproduit, de façon traçable, les opérations demandées à l'étape 1
(normalement faites dans OpenRefine) et produit les statistiques du livrable 1 :

  1. normalisation : casse, espaces, séparateurs de mots-clés ;
  2. éclatement des mots-clés : une ligne par couple publication - mot-clé ;
  3. détection de la langue de chaque mot-clé (fr / en / autre) ;
  4. statistiques : nombre de mots-clés distincts, fréquences,
     part français / anglais, top 100.

Utilisation (depuis la racine du dépôt) :
    pip install -r scripts/requirements.txt
    python scripts/etape1_analyse_corpus.py data/raw/corpus_G2.csv

Sorties :
    data/clean/corpus_G2_propre.csv          corpus normalisé (1 ligne = 1 publication)
    data/clean/publication_motcle.csv        1 ligne = 1 couple publication - mot-clé
    data/clean/stats/resume.md               tableau statistique (livrable 1)
    data/clean/stats/frequences_motcles.csv  fréquence de chaque mot-clé distinct
    data/clean/stats/top100_motcles.csv      top 100 (base de l'étape 2 et de l'étape 5)
    data/clean/stats/repartition_langues.csv part fr / en / autre
    data/clean/stats/repartition_disciplines.csv, repartition_annees.csv, repartition_types.csv
"""

import argparse
import re
import sys
import unicodedata
from pathlib import Path

import pandas as pd

# Colonnes attendues, d'après l'énoncé : titre, résumé, mots-clés, discipline,
# année, revue, DOI, type. On accepte plusieurs graphies d'en-tête.
ALIAS_COLONNES = {
    "id_publication": ["id_publication", "id", "identifiant", "id_pub"],
    "titre": ["titre", "title"],
    "resume": ["resume", "résumé", "abstract"],
    "mots_cles": ["mots_cles", "mots-clés", "mots_clés", "mots cles", "keywords", "motscles"],
    "discipline": ["discipline", "disciplines"],
    "annee": ["annee", "année", "year", "annee_publication"],
    "revue": ["revue", "journal", "source"],
    "doi": ["doi"],
    "type": ["type", "type_publication"],
}

SEPARATEURS = r"\s*[;,|]\s*|\n"

# Mots fréquents servant à départager fr / en quand aucune bibliothèque n'est installée.
MOTS_FR = set("""de des du la le les et en au aux sur sous par pour dans une un d l
sol sols eau culture cultures plante plantes maladie maladies ravageur ravageurs
lutte biologique rendement variété variétés élevage forêt forestier forestière
climat climatique changement savane zone sahélienne burkina faso production
gestion fertilité semences agriculture environnement écologie insecte insectes sorgho mil niébé maïs riz coton arachide sésame
ravageurs pluviométrie jachère parc agroforestier""".split())
MOTS_EN = set("""of the and in on for with by to from soil soils water crop crops plant
plants disease diseases pest pests control biological yield variety varieties livestock
forest climate change savanna zone sahelian production management fertility seeds
agriculture environment ecology insect insects land use cover
millet cowpea maize rice cotton groundnut sesame rainfall fallow""".split())
SUFFIXES_FR = ("tion", "ment", "ique", "eur", "eux", "euse", "ité", "ée", "age", "ère", "ier", "ienne")
SUFFIXES_EN = ("ing", "ness", "ity", "ics", "ical", "ed", "ship", "ward")


def sans_accents(texte):
    return "".join(c for c in unicodedata.normalize("NFKD", texte) if not unicodedata.combining(c))


def cle_colonne(nom):
    return sans_accents(str(nom)).strip().lower().replace(" ", "_").replace("-", "_")


def renommer_colonnes(df):
    correspondance = {}
    existantes = {cle_colonne(c): c for c in df.columns}
    for cible, alias in ALIAS_COLONNES.items():
        for a in alias:
            if cle_colonne(a) in existantes:
                correspondance[existantes[cle_colonne(a)]] = cible
                break
    df = df.rename(columns=correspondance)
    manquantes = [c for c in ("titre", "mots_cles") if c not in df.columns]
    if manquantes:
        sys.exit(f"Colonnes obligatoires absentes : {manquantes}. Colonnes lues : {list(df.columns)}")
    if "id_publication" not in df.columns:
        df.insert(0, "id_publication", [f"G2-{i:03d}" for i in range(1, len(df) + 1)])
    return df


def lire_csv(chemin):
    """Lit le CSV quel que soit le séparateur (; ou ,) et l'encodage."""
    for encodage in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            with open(chemin, encoding=encodage) as f:
                entete = f.readline()
        except UnicodeDecodeError:
            continue
        sep = max((";", ",", "\t"), key=entete.count)
        try:
            return pd.read_csv(chemin, sep=sep, dtype=str, encoding=encodage)
        except pd.errors.ParserError as e:
            sys.exit(f"CSV mal formé ({e}). Un champ contient sans doute le séparateur « {sep} » "
                     "sans être entre guillemets : réenregistrez le fichier depuis Excel / OpenRefine.")
    sys.exit("Impossible de lire le fichier : encodage inconnu.")


def normaliser_texte(valeur):
    if pd.isna(valeur):
        return ""
    valeur = unicodedata.normalize("NFC", str(valeur))
    valeur = valeur.replace(" ", " ").replace("’", "'")
    return re.sub(r"\s+", " ", valeur).strip()


def normaliser_motcle(mc):
    """Casse et espaces normalisés ; on garde les accents (utiles pour la langue)."""
    mc = normaliser_texte(mc).strip(" .;:-\"'«»()[]")
    return mc.lower()


# ---------- Détection de langue ----------
def construire_detecteur():
    """Utilise lingua si elle est installée (fiable sur des textes courts), sinon une heuristique."""
    try:
        from lingua import Language, LanguageDetectorBuilder

        detecteur = (
            LanguageDetectorBuilder.from_languages(Language.FRENCH, Language.ENGLISH)
            .with_minimum_relative_distance(0.1)
            .build()
        )

        def detecter(mot):
            langue = detecteur.detect_language_of(mot)
            if langue is None:
                return heuristique(mot)
            return "fr" if langue == Language.FRENCH else "en"

        return detecter, "lingua"
    except ImportError:
        return heuristique, "heuristique"


def heuristique(mot):
    if re.search(r"[éèêàâçôûîùœëïü]", mot):
        return "fr"
    jetons = re.findall(r"[a-zà-ÿ]+", mot)
    score_fr = sum(j in MOTS_FR for j in jetons) + sum(j.endswith(SUFFIXES_FR) for j in jetons) * 0.5
    score_en = sum(j in MOTS_EN for j in jetons) + sum(j.endswith(SUFFIXES_EN) for j in jetons) * 0.5
    if score_fr > score_en:
        return "fr"
    if score_en > score_fr:
        return "en"
    return "indetermine"


def langue_motcle(mot, original, detecter):
    # Toponymes, noms scientifiques latins et sigles : catégories à part,
    # car ils ne relèvent ni du français ni de l'anglais.
    if mot in TOPONYMES:
        return "toponyme"
    if mot.split()[0] in NOMS_GENRES:
        return "latin"
    if re.fullmatch(r"[A-Z0-9]{2,8}", original.strip()):
        return "sigle"
    return detecter(mot)


# Textes d'interface de ProGRES récupérés à tort comme mots-clés (fiches sans mots-clés).
TEXTES_PARASITES = re.compile(
    r"aucun\s+mot[- ]cl[ée]s?\s+renseign[ée]s?|retour\s+[àa]\s+la\s+liste", re.IGNORECASE)

TOPONYMES = set(l.strip() for l in """burkina faso
ouagadougou
bobo-dioulasso
koudougou
ouahigouya
fada n'gourma
dori
kaya
banfora
dédougou
tenkodogo
gaoua
sahel
sahel burkinabè
west africa
afrique de l'ouest
africa
afrique
sub-saharan africa
afrique subsaharienne
niger
mali
ghana
côte d'ivoire
benin
bénin
togo
senegal
sénégal""".splitlines())

NOMS_GENRES = set("""sorghum pennisetum cenchrus zea oryza vigna arachis gossypium sesamum striga
helicoverpa spodoptera bemisia tuta aspergillus fusarium parkia vitellaria adansonia
acacia senegalia faidherbia moringa anopheles aedes culex glossina plasmodium bactrocera
maruca callosobruchus cercospora xanthomonas meloidogyne salmonella escherichia
staphylococcus pseudomonas bacillus sus bos capra ovis gallus mangifera tamarindus
hibiscus ocimum lippia cymbopogon eucalyptus jatropha khaya ziziphus balanites combretum
guiera piliostigma detarium saba annona carica cajanus manihot ipomoea solanum
lycopersicon capsicum allium abelmoschus cucumis citrullus macrophomina colletotrichum
alternaria pythium phytophthora rhizoctonia sclerotium tribolium sitophilus prostephanus
clavigralla aphis megalurothrips amsacta dysdercus earias""".split())


def main():
    p = argparse.ArgumentParser(description="ÉLIORA G2 - Étape 1 : analyse du corpus")
    p.add_argument("corpus", help="CSV brut fourni par l'enseignant (data/raw/...)")
    p.add_argument("--sortie", default="data/clean", help="dossier de sortie (défaut : data/clean)")
    args = p.parse_args()

    sortie = Path(args.sortie)
    stats = sortie / "stats"
    stats.mkdir(parents=True, exist_ok=True)

    # 1. Lecture et normalisation
    df = renommer_colonnes(lire_csv(args.corpus))
    for col in df.columns:
        df[col] = df[col].map(normaliser_texte)
    if "doi" in df.columns:
        df["doi"] = (df["doi"].str.lower()
                     .str.replace(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", regex=True))
    if "annee" in df.columns:
        df["annee"] = df["annee"].str.extract(r"((?:19|20)\d{2})", expand=False)
    if "discipline" in df.columns:
        df["discipline"] = df["discipline"].str.strip().str.capitalize()
    if "type" in df.columns:
        df["type"] = df["type"].str.strip().str.lower()

    # Retrait des textes d'interface ProGRES pris pour des mots-clés
    parasites = df["mots_cles"].str.contains(TEXTES_PARASITES, na=False).sum()
    df["mots_cles"] = (df["mots_cles"].str.replace(TEXTES_PARASITES, "", regex=True)
                       .str.strip(" ;,"))

    nb_brut = len(df)
    cle_titre = df["titre"].str.lower().str.replace(r"\W+", " ", regex=True).str.strip()
    df = df[~cle_titre.duplicated(keep="first")]
    doublons = nb_brut - len(df)

    # 2. Éclatement des mots-clés
    detecter, methode = construire_detecteur()
    lignes = []
    for _, pub in df.iterrows():
        vus = set()
        for brut in re.split(SEPARATEURS, pub["mots_cles"] or ""):
            mc = normaliser_motcle(brut)
            if len(mc) < 2 or mc in vus:
                continue
            vus.add(mc)
            lignes.append({
                "id_publication": pub["id_publication"],
                "mot_cle": mc,
                "mot_cle_original": normaliser_texte(brut),
                "langue": None,
            })
    pm = pd.DataFrame(lignes, columns=["id_publication", "mot_cle", "mot_cle_original", "langue"])

    # 3. Langue de chaque mot-clé (calculée une fois par mot-clé distinct)
    originaux = pm.drop_duplicates("mot_cle").set_index("mot_cle")["mot_cle_original"]
    langues = {mc: langue_motcle(mc, originaux[mc], detecter) for mc in originaux.index}
    pm["langue"] = pm["mot_cle"].map(langues)

    # 4. Statistiques
    freq = (pm.groupby("mot_cle")
              .agg(frequence=("id_publication", "nunique"))
              .reset_index())
    freq["langue"] = freq["mot_cle"].map(langues)
    freq = freq.sort_values(["frequence", "mot_cle"], ascending=[False, True])
    top100 = freq.head(100).reset_index(drop=True)
    top100.index += 1
    top100.index.name = "rang"

    rep_langue_distincts = freq["langue"].value_counts()
    rep_langue_occ = pm["langue"].value_counts()
    rep_langue = pd.DataFrame({
        "mots_cles_distincts": rep_langue_distincts,
        "part_distincts_%": (rep_langue_distincts / rep_langue_distincts.sum() * 100).round(1),
        "occurrences": rep_langue_occ,
        "part_occurrences_%": (rep_langue_occ / rep_langue_occ.sum() * 100).round(1),
    }).fillna(0)
    rep_langue.index.name = "langue"

    mc_par_pub = pm.groupby("id_publication").size().reindex(df["id_publication"], fill_value=0)
    pub_sans_mc = int((mc_par_pub == 0).sum())
    hapax = int((freq["frequence"] == 1).sum())

    # Écriture
    df.to_csv(sortie / "corpus_G2_propre.csv", index=False, encoding="utf-8")
    pm.to_csv(sortie / "publication_motcle.csv", index=False, encoding="utf-8")
    freq.to_csv(stats / "frequences_motcles.csv", index=False, encoding="utf-8")
    top100.to_csv(stats / "top100_motcles.csv", encoding="utf-8")
    rep_langue.to_csv(stats / "repartition_langues.csv", encoding="utf-8")
    for col, nom in (("discipline", "disciplines"), ("annee", "annees"), ("type", "types")):
        if col in df.columns:
            (df[col].replace("", "non renseigné").value_counts().rename_axis(col)
               .reset_index(name="publications")
               .to_csv(stats / f"repartition_{nom}.csv", index=False, encoding="utf-8"))

    def tableau_md(frame, index=True):
        frame = frame.reset_index() if index else frame
        entete = "| " + " | ".join(map(str, frame.columns)) + " |"
        sep = "|" + "|".join(["---"] * len(frame.columns)) + "|"
        corps = ["| " + " | ".join(map(str, r)) + " |" for r in frame.itertuples(index=False)]
        return "\n".join([entete, sep, *corps])

    resume = [
        "# Livrable 1 - Statistiques du corpus G2 (Agriculture et environnement)",
        "",
        f"*Généré par `scripts/etape1_analyse_corpus.py` à partir de `{Path(args.corpus).name}`. "
        f"Détection de langue : {methode}.*",
        "",
        "## Indicateurs généraux",
        "",
        "| Indicateur | Valeur |",
        "|---|---|",
        f"| Publications lues | {nb_brut} |",
        f"| Doublons supprimés (titre identique) | {doublons} |",
        f"| Publications retenues | {len(df)} |",
        f"| Publications sans mot-clé | {pub_sans_mc} |",
        f"| dont fiches ProGRES affichant « Aucun mot-clé renseigné » | {parasites} |",
        f"| Couples publication - mot-clé | {len(pm)} |",
        f"| Mots-clés distincts | {len(freq)} |",
        f"| Mots-clés n'apparaissant qu'une fois (hapax) | {hapax} ({hapax / max(len(freq), 1) * 100:.1f} %) |",
        f"| Moyenne de mots-clés par publication | {mc_par_pub.mean():.2f} |",
        "",
        "## Répartition par langue",
        "",
        tableau_md(rep_langue),
        "",
        "## Top 100 des mots-clés",
        "",
        tableau_md(top100),
        "",
        "## Remarques à compléter par le groupe",
        "",
        "- Vérifier à la main les mots-clés classés `indetermine`, `latin`, `sigle` et `toponyme`.",
        "- Repérer les variantes d'un même concept (singulier / pluriel, fr / en) : "
        "elles seront regroupées lors des alignements (étape 5).",
    ]
    (stats / "resume.md").write_text("\n".join(resume), encoding="utf-8")

    print(f"Publications retenues : {len(df)} (doublons supprimés : {doublons})")
    print(f"Couples publication - mot-clé : {len(pm)} ; mots-clés distincts : {len(freq)}")
    print(rep_langue.to_string())
    print(f"Résultats écrits dans {sortie.resolve()}")


if __name__ == "__main__":
    main()
