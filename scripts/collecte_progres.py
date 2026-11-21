#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ÉLIORA - Groupe G2 (Agriculture et environnement)
Étape 1a : collecte automatique du corpus sur ProGRES (portail public de l'UJKZ)

Ce que fait le script, en 4 temps :
  1. INVENTAIRE : parcourt les pages de liste des 5 disciplines du G2 et relève
     l'identifiant de chaque publication (lien .../publications/<id>/details).
  2. ÉCHANTILLONNAGE : tire au hasard, avec une graine fixe (donc reproductible),
     un quota de publications par discipline (300 au total par défaut).
  3. FICHES : ouvre la page de détail de chaque publication retenue et en extrait
     titre, type, année, revue, DOI, discipline, mots-clés et résumé.
  4. ANONYMISATION : les auteurs sont remplacés par des identifiants AUT-xxxx.
     La table nom -> identifiant reste sur le PC (data/prive/, jamais poussée).

Utilisation (depuis la racine du dépôt) :
    pip install -r scripts/requirements.txt
    python scripts/collecte_progres.py --test       # essai : 1 page de liste + 2 fiches
    python scripts/collecte_progres.py              # collecte complète (environ 20 minutes)

Sorties :
    data/raw/corpus_G2.csv                   corpus anonymisé (entrée de l'étape 1)
    data/raw/inventaire_G2.csv               toutes les publications des 5 disciplines (id, discipline)
    data/raw/journal_collecte.md             date, paramètres, effectifs : à citer dans l'article
    data/prive/table_auteurs.csv             correspondance nom -> AUT-xxxx (NE PAS POUSSER)
    debug/                                   pages HTML brutes en mode --test

Respect du serveur : une pause (1 s par défaut) sépare deux requêtes.
"""

import argparse
import csv
import random
import re
import sys
import time
import unicodedata
from datetime import datetime
from pathlib import Path

import requests
from bs4 import BeautifulSoup

BASE = "https://www.progres.ujkz.gov.bf"
LISTE = BASE + "/publications/liste"
DETAIL = BASE + "/publications/{id}/details"

# Disciplines ProGRES du G2 : identifiant du filtre « rechercheDisc » -> libellé.
# Relevés sur la page /publications/liste le 21/11/2026 (effectifs à cette date).
DISCIPLINES_G2 = {
    6: "Sciences biologiques",                   # 2314 publications
    12: "Agriculture, sylviculture et pêche",    # 184
    27: "Entomologie",                           # 114
    28: "Phytopathologie",                       # 59
    39: "Environnement",                         # 104
}

# Quotas par défaut : échantillon équilibré de 300 fiches.
# Phytopathologie n'a que 59 publications : on les prend toutes, et le reste
# est réparti sur Sciences biologiques. Modifiable avec --quotas.
QUOTAS_DEFAUT = {6: 61, 12: 60, 27: 60, 28: 59, 39: 60}

LIBELLES = ["Titre", "Type", "Année", "Revue", "Auteur(s)", "Auteur(s) tagués",
            "Lien de l'article", "Discipline", "Mots-clés", "Résumé"]
ARRETS = ["Retour à la liste", "Renseignée par", "Renseignee par", "Consulter l'article", "Publications similaires",
          "Liens utiles", "Contact", "Copyright", "©"]

SESSION = requests.Session()
SESSION.headers["User-Agent"] = "ELIORA-G2 (projet pedagogique Master 2 ILSII, UJKZ)"


def cle(texte):
    t = unicodedata.normalize("NFKD", texte)
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[\s:]+", " ", t).strip().lower()


CLES_LIBELLES = {cle(l): l for l in LIBELLES}
CLES_ARRETS = [cle(a) for a in ARRETS]


def telecharger(url, params=None, pause=1.0, essais=3):
    for n in range(essais):
        try:
            r = SESSION.get(url, params=params, timeout=30)
            r.raise_for_status()
            time.sleep(pause)
            return r.text
        except requests.RequestException as e:
            attente = 5 * (n + 1)
            print(f"   ! {e} - nouvel essai dans {attente} s")
            time.sleep(attente)
    return None


# ---------- 1. Inventaire ----------
def ids_de_la_page(html):
    return list(dict.fromkeys(int(i) for i in re.findall(r"/publications/(\d+)/details", html)))


def inventaire(id_disc, pause, max_pages=None, debug=None):
    ids, page = [], 1
    while True:
        html = telecharger(LISTE, {"recherche": "", "rechercheDisc": id_disc, "page": page}, pause)
        if html is None:
            print(f"   ! page {page} inaccessible, inventaire arrêté")
            break
        if debug is not None and page == 1:
            (debug / f"liste_disc{id_disc}_p1.html").write_text(html, encoding="utf-8")
        nouveaux = [i for i in ids_de_la_page(html) if i not in ids]
        if not nouveaux:
            break
        ids += nouveaux
        print(f"   page {page:>3} : +{len(nouveaux)} (total {len(ids)})")
        page += 1
        if max_pages and page > max_pages:
            break
    return ids


# ---------- 3. Fiche détaillée ----------
def texte(el):
    """Texte d'un élément, sans espace parasite (gère « <b>B</b>ackground »)."""
    if el is None:
        return ""
    return re.sub(r"\s+", " ", el.get_text()).strip()


def extraire_fiche(html):
    """
    Les pages de détail de ProGRES sont balisées en microdonnées schema.org
    (<article itemtype="https://schema.org/ScholarlyArticle">). On lit donc
    directement les propriétés itemprop ; si elles sont absentes, on se rabat
    sur la lecture des libellés (« Discipline : », « Mots-clés »...).
    """
    soup = BeautifulSoup(html, "html.parser")
    art = soup.find(attrs={"itemtype": re.compile(r"schema\.org/ScholarlyArticle")})
    if art is None:
        return extraire_par_libelles(html)

    def prop(nom, racine=art):
        return racine.find(attrs={"itemprop": nom})

    # Année : attribut datetime de <time itemprop="datePublished">, sinon le texte
    date = prop("datePublished")
    annee = ""
    if date is not None:
        m = re.search(r"(?:19|20)\d{2}", date.get("datetime", "") + " " + texte(date))
        annee = m.group(0) if m else ""

    # Revue : <span itemprop="isPartOf"><span itemprop="name">…</span></span> + pagination
    partof = prop("isPartOf")
    revue = texte(prop("name", partof)) if partof is not None else ""
    pagination = texte(prop("pagination"))
    if revue and pagination:
        revue = f"{revue} : {pagination}"

    # DOI : tout lien ou texte contenant 10.xxxx/...
    candidats = " ".join(a["href"] for a in art.find_all("a", href=True)) + " " + texte(art)
    doi = re.search(r"10\.\d{4,9}/[^\s\"'<>]+", candidats)

    # Auteurs tagués : badges <a href=".../enseignants/709/details">NOM Prénom</a>
    tagues = []
    for a in art.find_all("a", href=re.compile(r"/enseignants/\d+/details")):
        id_ens = re.search(r"/enseignants/(\d+)/", a["href"]).group(1)
        tagues.append((id_ens, texte(a)))

    fiche = {
        "titre": texte(prop("headline")),
        "type": texte(prop("genre")).lower(),
        "annee": annee,
        "revue": revue,
        "doi": doi.group(0).rstrip(".,;") if doi else "",
        "discipline": texte(prop("about")),
        "mots_cles": texte(prop("keywords")),
        "resume": texte(prop("abstract")),
        "_auteurs_tagues": tagues,
        "_auteurs_texte": texte(prop("author")),
    }
    # ProGRES affiche « Aucun mot-clé renseigné » quand la fiche n'en a pas : champ vide.
    if re.search(r"aucun\s+mot[- ]cl", fiche["mots_cles"], re.IGNORECASE):
        fiche["mots_cles"] = ""
    # Complément par les libellés pour le titre ou la discipline restés vides
    # (jamais pour les mots-clés : on récupérerait le bouton « Retour à la liste »).
    if not (fiche["titre"] and fiche["discipline"]):
        secours = extraire_par_libelles(html)
        for k in ("titre", "discipline"):
            if not fiche[k]:
                fiche[k] = secours[k]
    return fiche


def extraire_par_libelles(html):
    soup = BeautifulSoup(html, "html.parser")
    for t in soup(["script", "style", "nav", "header", "footer"]):
        t.decompose()
    lignes = [l.strip() for l in soup.get_text("\n").splitlines() if l.strip()]

    champs, courant = {}, None
    for ligne in lignes:
        k = cle(ligne)
        trouve = None
        for kl, libelle in CLES_LIBELLES.items():
            if k == kl or k.startswith(kl + " "):
                # « Auteur(s) » ne doit pas avaler « Auteur(s) tagués »
                if libelle == "Auteur(s)" and k.startswith(cle("Auteur(s) tagués")):
                    continue
                trouve = libelle
                break
        if trouve:
            courant = trouve
            reste = ligne.split(":", 1)[1].strip() if ":" in ligne else ""
            champs.setdefault(courant, [])
            if reste:
                champs[courant].append(reste)
            continue
        if any(k.startswith(a) for a in CLES_ARRETS):
            courant = None
            continue
        if courant:
            champs[courant].append(ligne)

    def val(nom, sep=" "):
        return sep.join(champs.get(nom, [])).strip()

    titre = val("Titre")
    if not titre:
        h = soup.find(["h1", "h2"])
        titre = h.get_text(" ", strip=True) if h else ""

    lien = " ".join(champs.get("Lien de l'article", []))
    for a in soup.find_all("a", href=True):
        if "doi.org" in a["href"]:
            lien += " " + a["href"]
    doi = re.search(r"10\.\d{4,9}/[^\s\"'<>]+", lien)

    mots = val("Mots-clés", "; ")
    tagues = [("", a.strip()) for a in re.split(r"[;\n]", val("Auteur(s) tagués", ";")) if a.strip()]
    annee = re.search(r"(?:19|20)\d{2}", val("Année"))

    return {
        "titre": titre,
        "type": val("Type").lower(),
        "annee": annee.group(0) if annee else "",
        "revue": val("Revue"),
        "doi": doi.group(0).rstrip(".,;") if doi else "",
        "discipline": val("Discipline"),
        "mots_cles": mots,
        "resume": val("Résumé"),
        "_auteurs_tagues": tagues,
        "_auteurs_texte": val("Auteur(s)"),
    }


# ---------- 4. Anonymisation ----------
class Anonymiseur:
    """
    Attribue un identifiant AUT-xxxx stable à chaque auteur tagué.
    La clé est l'identifiant de l'enseignant dans ProGRES (/enseignants/<id>/),
    plus sûre que le nom (orthographes variables) ; à défaut, le nom.
    """

    def __init__(self, chemin):
        self.chemin = chemin
        self.table = {}   # cle -> (nom, id_auteur)
        if chemin.exists():
            with open(chemin, encoding="utf-8") as f:
                for r in csv.DictReader(f):
                    self.table[r["cle"]] = (r["nom"], r["id_auteur"])

    def id(self, id_ens, nom):
        cle_auteur = f"ENS-{id_ens}" if id_ens else "NOM-" + " ".join(nom.upper().split())
        if cle_auteur not in self.table:
            self.table[cle_auteur] = (nom, f"AUT-{len(self.table) + 1:04d}")
        return self.table[cle_auteur][1]

    def enregistrer(self):
        self.chemin.parent.mkdir(parents=True, exist_ok=True)
        with open(self.chemin, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["cle", "nom", "id_auteur"])
            for c, (nom, ida) in sorted(self.table.items(), key=lambda x: x[1][1]):
                w.writerow([c, nom, ida])


def main():
    p = argparse.ArgumentParser(description="ÉLIORA G2 - collecte du corpus sur ProGRES")
    p.add_argument("--test", action="store_true", help="essai rapide : 1 page de liste et 2 fiches, HTML sauvegardé dans debug/")
    p.add_argument("--graine", type=int, default=2026, help="graine du tirage aléatoire (défaut : 2026)")
    p.add_argument("--quotas", help='ex. "6:61,12:60,27:60,28:59,39:60"')
    p.add_argument("--pause", type=float, default=1.0, help="secondes entre deux requêtes (défaut : 1)")
    p.add_argument("--sortie", default="data/raw")
    args = p.parse_args()

    quotas = QUOTAS_DEFAUT
    if args.quotas:
        quotas = {int(k): int(v) for k, v in (x.split(":") for x in args.quotas.split(","))}

    sortie = Path(args.sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    debug = Path("debug") if args.test else None
    if debug:
        debug.mkdir(exist_ok=True)
    debut = datetime.now()

    # 1. Inventaire
    print("1. Inventaire des publications par discipline")
    inv = {}
    for id_disc, nom in DISCIPLINES_G2.items():
        print(f" - {nom} (rechercheDisc={id_disc})")
        inv[id_disc] = inventaire(id_disc, args.pause, max_pages=1 if args.test else None, debug=debug)
    with open(sortie / "inventaire_G2.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id_progres", "id_discipline", "discipline"])
        for id_disc, ids in inv.items():
            w.writerows([i, id_disc, DISCIPLINES_G2[id_disc]] for i in ids)

    # 2. Échantillonnage reproductible
    print("2. Tirage de l'échantillon")
    rnd = random.Random(args.graine)
    retenus = []
    for id_disc, ids in inv.items():
        n = 1 if args.test else min(quotas.get(id_disc, 0), len(ids))
        tirage = sorted(rnd.sample(ids, n)) if n else []
        retenus += [(i, id_disc) for i in tirage]
        print(f" - {DISCIPLINES_G2[id_disc]} : {n} sur {len(ids)}")
    if args.test:
        retenus = retenus[:2]

    # 3. Fiches + 4. anonymisation
    print(f"3. Lecture de {len(retenus)} fiches")
    anon = Anonymiseur(Path("data/prive/table_auteurs.csv"))
    lignes, echecs = [], []
    for n, (id_pub, id_disc) in enumerate(retenus, 1):
        html = telecharger(DETAIL.format(id=id_pub), pause=args.pause)
        if html is None:
            echecs.append(id_pub)
            continue
        if debug:
            (debug / f"fiche_{id_pub}.html").write_text(html, encoding="utf-8")
        f = extraire_fiche(html)
        lignes.append({
            "id_publication": f"G2-{n:03d}",
            "id_progres": id_pub,
            "url": DETAIL.format(id=id_pub),
            "titre": f["titre"],
            "resume": f["resume"],
            "mots_cles": f["mots_cles"],
            "discipline": f["discipline"] or DISCIPLINES_G2[id_disc],
            "annee": f["annee"],
            "revue": f["revue"],
            "doi": f["doi"],
            "type": f["type"],
            "id_auteurs": "; ".join(anon.id(ie, nom) for ie, nom in f["_auteurs_tagues"]),
            "nb_auteurs_tagues": len(f["_auteurs_tagues"]),
        })
        print(f"   [{n:>3}/{len(retenus)}] {id_pub} - {f['titre'][:60]}")
        if args.test:
            print("      champs extraits :", {k: (v[:50] + "…" if isinstance(v, str) and len(v) > 50 else v)
                                             for k, v in f.items() if not k.startswith("_auteurs_texte")})

    nom_corpus = "corpus_G2_test.csv" if args.test else "corpus_G2.csv"
    colonnes = ["id_publication", "id_progres", "url", "titre", "resume", "mots_cles", "discipline",
                "annee", "revue", "doi", "type", "id_auteurs", "nb_auteurs_tagues"]
    with open(sortie / nom_corpus, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=colonnes, delimiter=";")
        w.writeheader()
        w.writerows(lignes)
    anon.enregistrer()

    # Journal de collecte (traçabilité, pour la partie « méthode » de l'article)
    sans_mc = sum(1 for l in lignes if not l["mots_cles"])
    journal = [
        "# Journal de collecte du corpus G2",
        "",
        f"- Date : {debut:%d/%m/%Y %H:%M} ; durée : {(datetime.now() - debut).seconds // 60} min",
        f"- Source : {LISTE} (portail public ProGRES, UJKZ)",
        f"- Méthode : script `scripts/collecte_progres.py`, tirage aléatoire stratifié par discipline, graine {args.graine}",
        f"- Mode : {'TEST' if args.test else 'collecte complète'}",
        "",
        "| Discipline (rechercheDisc) | Publications inventoriées | Retenues |",
        "|---|---|---|",
    ]
    for id_disc, ids in inv.items():
        nb = sum(1 for _, d in retenus if d == id_disc)
        journal.append(f"| {DISCIPLINES_G2[id_disc]} ({id_disc}) | {len(ids)} | {nb} |")
    journal += [
        "",
        f"- Fiches collectées : {len(lignes)} ; échecs de téléchargement : {len(echecs)} {echecs if echecs else ''}",
        f"- Fiches sans mot-clé : {sans_mc}",
        f"- Auteurs anonymisés : {len(anon.table)} identifiants AUT-xxxx (table conservée hors dépôt)",
    ]
    (sortie / ("journal_collecte_test.md" if args.test else "journal_collecte.md")).write_text(
        "\n".join(journal), encoding="utf-8")

    print(f"\nTerminé : {len(lignes)} fiches dans {sortie / nom_corpus}")
    if args.test:
        print("Mode test : vérifiez que les champs ci-dessus sont bien remplis.")
        print("Si un champ est vide, envoyez le fichier debug/fiche_*.html pour ajuster le script.")


if __name__ == "__main__":
    main()
