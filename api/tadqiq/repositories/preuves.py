import oracledb

from ..db import executer, lire_tout, lire_un

METADONNEES = """p.id, p.mission_id, reference_de('P', p.numero) as reference, p.nom_fichier, p.type_mime,
    p.taille, p.sha256, u.nom as deposee_par,
    to_char(p.deposee_le, 'YYYY-MM-DD"T"HH24:MI:SS"Z"') as deposee_le"""
SOURCE = "from preuve p join utilisateur u on u.id = p.deposee_par"


def creer(cx: oracledb.Connection, *, mission_id: int, numero: int, nom_fichier: str, type_mime: str,
          contenu: bytes, sha256: str, deposee_par: int) -> int:
    with cx.cursor() as curseur:
        retour = curseur.var(int)
        curseur.setinputsizes(contenu=oracledb.DB_TYPE_BLOB)
        curseur.execute(
            "insert into preuve (mission_id, numero, nom_fichier, type_mime, taille, sha256, contenu, deposee_par) "
            "values (:mission, :numero, :nom, :type_mime, :taille, :sha256, :contenu, :auteur) "
            "returning id into :retour",
            dict(mission=mission_id, numero=numero, nom=nom_fichier, type_mime=type_mime,
                 taille=len(contenu), sha256=sha256, contenu=contenu, auteur=deposee_par, retour=retour),
        )
        return retour.getvalue()[0]


def par_id(cx: oracledb.Connection, preuve_id: int) -> dict | None:
    return lire_un(cx, f"select {METADONNEES} {SOURCE} where p.id = :id", id=preuve_id)


def contenu(cx: oracledb.Connection, preuve_id: int) -> bytes:
    return lire_un(cx, "select contenu from preuve where id = :id", id=preuve_id)["contenu"]


def de_la_mission(cx: oracledb.Connection, mission_id: int) -> list[dict]:
    return lire_tout(cx, f"select {METADONNEES} {SOURCE} where p.mission_id = :id order by p.numero", id=mission_id)


def du_constat(cx: oracledb.Connection, constat_id: int) -> list[dict]:
    return lire_tout(
        cx,
        f"select {METADONNEES} {SOURCE} join constat_preuve l on l.preuve_id = p.id "
        "where l.constat_id = :id order by p.numero",
        id=constat_id,
    )


def liens_evaluations(cx: oracledb.Connection, mission_id: int) -> list[dict]:
    return lire_tout(
        cx,
        "select mission_controle_id as evaluation_id, preuve_id from mission_controle_preuve "
        "where mission_id = :id",
        id=mission_id,
    )


def liens_constats(cx: oracledb.Connection, mission_id: int) -> list[dict]:
    return lire_tout(cx, "select constat_id, preuve_id from constat_preuve where mission_id = :id", id=mission_id)


def joindre_a_evaluation(cx: oracledb.Connection, mission_id: int, evaluation_id: int, preuve_id: int) -> None:
    executer(
        cx,
        "insert into mission_controle_preuve (mission_id, mission_controle_id, preuve_id) "
        "select :mission, :evaluation, :preuve from dual where not exists "
        "(select 1 from mission_controle_preuve where mission_controle_id = :evaluation and preuve_id = :preuve)",
        mission=mission_id,
        evaluation=evaluation_id,
        preuve=preuve_id,
    )


def est_dans_une_recommandation_de(cx: oracledb.Connection, preuve_id: int, responsable_id: int) -> bool:
    return (
        lire_un(
            cx,
            "select l.preuve_id from recommandation_preuve l join recommandation r on r.id = l.recommandation_id "
            "where l.preuve_id = :preuve and r.responsable_id = :responsable",
            preuve=preuve_id,
            responsable=responsable_id,
        )
        is not None
    )
