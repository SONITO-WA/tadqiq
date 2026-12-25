"""Charge la démonstration : comptes et une mission d'une coopérative fictive du Souss-Massa.

    python -m tadqiq.demo

Les données sont créées par les mêmes services que l'application, donc avec les mêmes règles.
"""

import datetime as dt
import io

import oracledb
from reportlab.pdfgen import canvas

from .acces import AUDITE, AUDITEUR, CHEF, Utilisateur
from .config import charger
from .db import inserer, lire_un, reserve
from .repositories import missions as missions_repo
from .securite import hacher
from .services import constats, evaluations, missions, preuves

COMPTES = (
    ("chef@demo.test", "Nadia Ouhssain", CHEF),
    ("auditeur@demo.test", "Yassine Amrani", AUDITEUR),
    ("auditrice@demo.test", "Salma Idrissi", AUDITEUR),
    ("audite@demo.test", "Hassan Aït Baha", AUDITE),
    ("audite2@demo.test", "Khadija Bouzid", AUDITE),
)
MISSION = "Audit du système d'information de la coopérative Tifawin"


def creer_comptes(mot_de_passe: str) -> dict[str, Utilisateur]:
    # Le compte applicatif n'a pas le droit de créer des utilisateurs : on passe par le propriétaire.
    configuration = charger()
    comptes = {}
    with oracledb.connect(user=configuration.proprietaire, password=configuration.proprietaire_mdp,
                          dsn=configuration.dsn) as cx:
        for courriel, nom, role in COMPTES:
            existant = lire_un(cx, "select id from utilisateur where courriel = :c", c=courriel)
            identifiant = existant["id"] if existant else inserer(
                cx,
                "insert into utilisateur (courriel, nom, mot_de_passe_hash, role) "
                "values (:courriel, :nom, :hash, :role) returning id into :retour",
                courriel=courriel, nom=nom, hash=hacher(mot_de_passe), role=role,
            )
            comptes[courriel] = Utilisateur(identifiant, nom, courriel, role)
        cx.commit()
    return comptes


def creer_mission(cx: oracledb.Connection, comptes: dict[str, Utilisateur]) -> int:
    existante = lire_un(cx, "select id from mission where intitule = :i", i=MISSION)
    if existante:
        return existante["id"]
    chef = comptes["chef@demo.test"]
    mission_id = missions_repo.creer(
        cx,
        intitule=MISSION,
        perimetre="Données fictives. Habilitations, sauvegardes et changements de l'ERP de la coopérative "
                  "agricole Tifawin (Souss-Massa) : achats, magasin, comptabilité, ventes et paie.",
        date_debut=dt.date.today(),
        date_fin=dt.date.today() + dt.timedelta(days=30),
        chef_id=chef.id,
        donnees_fictives=True,
    )
    for courriel in ("chef@demo.test", "auditeur@demo.test", "auditrice@demo.test"):
        missions_repo.ajouter_membre(cx, mission_id, comptes[courriel].id)
    retenus = {"C-02", "C-04", "C-05", "C-07", "C-08"}
    for controle in missions_repo.catalogue(cx):
        if controle["reference"] in retenus:
            missions_repo.retenir_controle(cx, mission_id, controle["id"])
    cx.commit()
    _ajouter_un_constat_a_relire(cx, comptes, mission_id)
    return mission_id


def _note_d_entretien() -> bytes:
    tampon = io.BytesIO()
    page = canvas.Canvas(tampon)
    for rang, ligne in enumerate((
        "Note d'entretien - Données fictives",
        "Responsable informatique de la coopérative Tifawin.",
        "Les sauvegardes sont faites chaque soir sur un disque du local serveur.",
        "Aucun essai de restauration n'a été fait depuis la mise en service de l'ERP.",
    )):
        page.drawString(60, 780 - 20 * rang, ligne)
    page.save()
    return tampon.getvalue()


def _ajouter_un_constat_a_relire(cx: oracledb.Connection, comptes: dict[str, Utilisateur], mission_id: int) -> None:
    auditeur = comptes["auditrice@demo.test"]
    evaluation = next(e for e in missions_repo.evaluations(cx, mission_id) if e["reference"] == "C-05")
    preuve = preuves.deposer(cx, mission_id, auditeur, "note-entretien-sauvegardes.pdf", _note_d_entretien())
    evaluations.evaluer(cx, evaluation["id"], auditeur, "NON_CONFORME", "Aucun essai de restauration documenté.")
    evaluations.joindre_preuve(cx, evaluation["id"], auditeur, preuve["id"])
    constat_id = constats.creer(cx, mission_id, auditeur, {
        "mission_controle_id": evaluation["id"],
        "titre": "La restauration des sauvegardes n'a jamais été essayée",
        "preuve_ids": [preuve["id"]],
        "fait": "Aucun essai de restauration depuis la mise en service de l'ERP.",
        "critere": evaluation["critere_attendu"],
        "cause": "Aucune personne n'est chargée de l'essai et aucune date n'est prévue.",
        "risque": "Après une panne, les données de gestion peuvent être irrécupérables.",
        "probabilite": 2,
        "impact": 4,
        "recommandations": [{
            "texte": "Essayer une restauration complète, noter le résultat, puis recommencer chaque année.",
            "responsable_id": comptes["audite@demo.test"].id,
            "echeance": dt.date.today() + dt.timedelta(days=60),
        }],
    })
    constats.soumettre(cx, constat_id, auditeur)


def main() -> None:
    mot_de_passe = charger().demo_mdp
    if len(mot_de_passe) < 10:
        raise SystemExit("Définissez DEMO_MDP (10 caractères au moins) dans le fichier .env.")
    comptes = creer_comptes(mot_de_passe)
    with reserve().acquire() as cx:
        mission_id = creer_mission(cx, comptes)
        mission = missions.dossier(cx, mission_id, comptes["chef@demo.test"])
    print(f"Démonstration prête : mission {mission['reference']}.")
    print("Comptes (mot de passe : valeur de DEMO_MDP dans .env) :")
    for courriel, nom, role in COMPTES:
        print(f"  {courriel:22} {nom:18} {role}")


if __name__ == "__main__":
    main()
