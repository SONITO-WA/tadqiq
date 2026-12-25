import datetime as dt

import oracledb

from ..db import executer, inserer, lire_tout, lire_un

COMPTEURS = {
    "preuve": "dernier_numero_preuve",
    "constat": "dernier_numero_constat",
    "recommandation": "dernier_numero_recommandation",
}

COLONNES = """m.id, m.reference, m.intitule, m.perimetre, m.donnees_fictives, m.chef_id,
    to_char(m.date_debut, 'YYYY-MM-DD') as date_debut, to_char(m.date_fin, 'YYYY-MM-DD') as date_fin"""


def numero_suivant(cx: oracledb.Connection, mission_id: int, objet: str) -> int:
    # L'UPDATE verrouille la mission : deux dépôts simultanés n'ont pas le même numéro.
    colonne = COMPTEURS[objet]
    return inserer(
        cx,
        f"update mission set {colonne} = {colonne} + 1 where id = :id returning {colonne} into :retour",
        id=mission_id,
    )


def est_membre(cx: oracledb.Connection, mission_id: int, utilisateur_id: int) -> bool:
    return (
        lire_un(
            cx,
            "select mission_id from mission_membre where mission_id = :mission and utilisateur_id = :utilisateur",
            mission=mission_id,
            utilisateur=utilisateur_id,
        )
        is not None
    )


def creer(cx: oracledb.Connection, *, intitule: str, perimetre: str, date_debut: dt.date,
          date_fin: dt.date, chef_id: int, donnees_fictives: bool) -> int:
    return inserer(
        cx,
        "insert into mission (intitule, perimetre, date_debut, date_fin, chef_id, donnees_fictives) "
        "values (:intitule, :perimetre, :date_debut, :date_fin, :chef_id, :fictives) returning id into :retour",
        intitule=intitule,
        perimetre=perimetre,
        date_debut=date_debut,
        date_fin=date_fin,
        chef_id=chef_id,
        fictives=int(donnees_fictives),
    )


def ajouter_membre(cx: oracledb.Connection, mission_id: int, utilisateur_id: int) -> None:
    executer(
        cx,
        "insert into mission_membre (mission_id, utilisateur_id) values (:mission, :utilisateur)",
        mission=mission_id,
        utilisateur=utilisateur_id,
    )


def retenir_controle(cx: oracledb.Connection, mission_id: int, controle_id: int) -> None:
    executer(
        cx,
        "insert into mission_controle (mission_id, controle_id) values (:mission, :controle)",
        mission=mission_id,
        controle=controle_id,
    )


def catalogue(cx: oracledb.Connection) -> list[dict]:
    return lire_tout(
        cx,
        "select id, reference, domaine, intitule, critere_attendu, separation_taches "
        "from controle order by reference",
    )


def liste_pour(cx: oracledb.Connection, utilisateur_id: int) -> list[dict]:
    return lire_tout(
        cx,
        f"""select {COLONNES},
              (select count(*) from mission_controle e where e.mission_id = m.id) as nb_controles,
              (select count(*) from mission_controle e
                where e.mission_id = m.id and e.resultat <> 'NON_EVALUE') as nb_evalues,
              (select count(*) from constat k where k.mission_id = m.id and k.statut <> 'REJETE') as nb_constats
            from mission m
            join mission_membre mm on mm.mission_id = m.id and mm.utilisateur_id = :utilisateur
            order by m.date_debut desc, m.id desc""",
        utilisateur=utilisateur_id,
    )


def par_id(cx: oracledb.Connection, mission_id: int) -> dict | None:
    return lire_un(cx, f"select {COLONNES} from mission m where m.id = :id", id=mission_id)


def equipe(cx: oracledb.Connection, mission_id: int) -> list[dict]:
    return lire_tout(
        cx,
        "select u.id, u.nom, u.role from mission_membre mm join utilisateur u on u.id = mm.utilisateur_id "
        "where mm.mission_id = :id order by u.role desc, u.nom",
        id=mission_id,
    )


def evaluations(cx: oracledb.Connection, mission_id: int) -> list[dict]:
    return lire_tout(
        cx,
        "select e.id, c.reference, c.domaine, c.intitule, c.critere_attendu, c.separation_taches, "
        "e.resultat, e.commentaire, u.nom as evalue_par from mission_controle e "
        "join controle c on c.id = e.controle_id left join utilisateur u on u.id = e.evalue_par "
        "where e.mission_id = :id order by c.reference",
        id=mission_id,
    )


def evaluation(cx: oracledb.Connection, evaluation_id: int) -> dict | None:
    return lire_un(
        cx,
        "select e.id, e.mission_id, e.resultat, c.separation_taches from mission_controle e "
        "join controle c on c.id = e.controle_id where e.id = :id",
        id=evaluation_id,
    )


def evaluer(cx: oracledb.Connection, evaluation_id: int, resultat: str, commentaire: str | None,
            utilisateur_id: int) -> None:
    executer(
        cx,
        "update mission_controle set resultat = :resultat, commentaire = :commentaire, "
        "evalue_par = :utilisateur, evalue_le = sys_extract_utc(systimestamp) where id = :id",
        resultat=resultat,
        commentaire=commentaire,
        utilisateur=utilisateur_id,
        id=evaluation_id,
    )


def a_traiter(cx: oracledb.Connection, utilisateur_id: int) -> list[dict]:
    return lire_tout(
        cx,
        "select nature, objet_id, mission_id, mission_reference, reference, titre, "
        "to_char(echeance, 'YYYY-MM-DD') as echeance from v_a_traiter "
        "where utilisateur_id = :id order by nature, v_a_traiter.echeance, mission_id, reference",
        id=utilisateur_id,
    )
