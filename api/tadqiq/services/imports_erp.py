import csv
import io

import oracledb

from ..acces import Utilisateur, exiger_membre
from ..erreurs import ErreurMetier, invalide
from ..repositories import imports_erp as repo
from ..repositories import missions as missions_repo
from ..repositories import preuves as preuves_repo
from . import preuves

COLONNES = ("identifiant", "nom", "service", "role", "permission")
LONGUEURS = {"identifiant": 60, "nom": 120, "service": 120, "role": 60, "permission": 60}
LIGNES_MAX = 20_000
ERREURS_MAX = 100


def analyser(contenu: bytes) -> list[dict]:
    """Lit le CSV des droits. Une seule erreur annule tout : un import partiel fausserait la détection."""
    try:
        texte = contenu.decode("utf-8-sig")
    except UnicodeDecodeError as erreur:
        ligne = contenu[: erreur.start].count(b"\n") + 1
        raise _refus([(ligne, None, "le texte n'est pas en UTF-8. Enregistrez le fichier en « CSV UTF-8 »")]) from None

    premiere = texte.split("\n", 1)[0]
    lecteur = csv.reader(io.StringIO(texte, newline=""), delimiter=";" if ";" in premiere else ",")
    entete = [cellule.strip().lower() for cellule in next(lecteur, [])]
    absentes = [c for c in COLONNES if c not in entete]
    if absentes:
        raise _refus([(1, c, f"la colonne `{c}` est absente") for c in absentes])
    position = {colonne: entete.index(colonne) for colonne in COLONNES}

    droits, erreurs = [], []
    try:
        for cellules in lecteur:
            if not any(cellule.strip() for cellule in cellules):
                continue
            droit, defauts = _lire_ligne(cellules, len(entete), position, lecteur.line_num)
            erreurs.extend(defauts)
            droits.append(droit)
            if len(droits) > LIGNES_MAX:
                raise invalide(f"Le fichier dépasse {LIGNES_MAX} lignes.")
    except csv.Error:
        erreurs.append((lecteur.line_num, None, "la ligne est mal formée (guillemet non fermé ?)"))
    if erreurs:
        raise _refus(erreurs)
    if not droits:
        raise invalide("Le fichier ne contient que l'en-tête : aucun droit à analyser.")
    return droits


def _lire_ligne(cellules: list[str], attendu: int, position: dict[str, int], numero: int) -> tuple[dict, list]:
    if len(cellules) != attendu:
        return {}, [(numero, None, f"{len(cellules)} valeurs au lieu de {attendu}")]
    droit = {colonne: cellules[index].strip() for colonne, index in position.items()}
    defauts = []
    for colonne, valeur in droit.items():
        if not valeur:
            defauts.append((numero, colonne, f"la colonne `{colonne}` est vide"))
        elif len(valeur) > LONGUEURS[colonne]:
            defauts.append((numero, colonne, f"la colonne `{colonne}` dépasse {LONGUEURS[colonne]} caractères"))
    # La comparaison des droits ne doit pas dépendre de la casse de l'export.
    droit["identifiant"] = droit["identifiant"].lower()
    droit["permission"] = droit["permission"].upper()
    droit["ligne"] = numero
    return droit, defauts


def _refus(erreurs: list[tuple]) -> Exception:
    details = [
        {"ligne": ligne, "champ": colonne, "message": f"Ligne {ligne} : {message}."}
        for ligne, colonne, message in erreurs[:ERREURS_MAX]
    ]
    return invalide(f"Rien n'a été importé : {len(erreurs)} erreur(s) dans le fichier.", details)


def importer(cx: oracledb.Connection, mission_id: int, evaluation_id: int, auditeur: Utilisateur,
             nom: str, contenu: bytes) -> dict:
    exiger_membre(cx, auditeur, mission_id)
    evaluation = missions_repo.evaluation(cx, evaluation_id)
    if evaluation is None or evaluation["mission_id"] != mission_id or not evaluation["separation_taches"]:
        raise invalide("Choisissez un contrôle de séparation des tâches retenu dans cette mission.")
    if len(contenu) > preuves.TAILLE_MAX:
        raise ErreurMetier(413, "Le fichier dépasse 10 Mo.")
    if not nom.lower().endswith(".csv") or contenu.startswith(tuple(preuves.SIGNATURES)):
        raise invalide("L'export des droits doit être un fichier CSV.")

    # Analysé avant le contrôle de type : un mauvais encodage doit être signalé avec sa ligne.
    droits = analyser(contenu)
    preuve = preuves.enregistrer(cx, mission_id, auditeur, nom, contenu)
    import_id = repo.creer(cx, mission_id=mission_id, preuve_id=preuve["id"], nb_lignes=len(droits),
                           auteur_id=auditeur.id)
    repo.ajouter_droits(cx, import_id, droits)
    # L'export justifie l'évaluation du contrôle autant que les constats.
    preuves_repo.joindre_a_evaluation(cx, mission_id, evaluation_id, preuve["id"])
    nb_conflits, nb_constats = repo.detecter(cx, import_id, evaluation_id)
    cx.commit()
    return {
        "import_id": import_id,
        "preuve_reference": preuve["reference"],
        "nb_lignes": len(droits),
        "nb_utilisateurs": len({d["identifiant"] for d in droits}),
        "nb_conflits": nb_conflits,
        "nb_constats": nb_constats,
    }
