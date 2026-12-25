import oracledb

from ..db import inserer, lire_tout


def creer(cx: oracledb.Connection, *, mission_id: int, preuve_id: int, nb_lignes: int, auteur_id: int) -> int:
    return inserer(
        cx,
        "insert into import_erp (mission_id, preuve_id, nb_lignes, importe_par) "
        "values (:mission, :preuve, :nb, :auteur) returning id into :retour",
        mission=mission_id,
        preuve=preuve_id,
        nb=nb_lignes,
        auteur=auteur_id,
    )


def ajouter_droits(cx: oracledb.Connection, import_id: int, droits: list[dict]) -> None:
    with cx.cursor() as curseur:
        curseur.executemany(
            "insert into droit_erp (import_id, ligne, identifiant, nom, service, role, permission) "
            "values (:import_id, :ligne, :identifiant, :nom, :service, :role, :permission)",
            [{"import_id": import_id, **droit} for droit in droits],
        )


def detecter(cx: oracledb.Connection, import_id: int, evaluation_id: int) -> tuple[int, int]:
    with cx.cursor() as curseur:
        nb_conflits, nb_constats = curseur.var(int), curseur.var(int)
        curseur.callproc("pkg_sod.detecter", [import_id, evaluation_id, nb_conflits, nb_constats])
        return nb_conflits.getvalue(), nb_constats.getvalue()


def de_la_mission(cx: oracledb.Connection, mission_id: int) -> list[dict]:
    return lire_tout(
        cx,
        "select i.id, i.preuve_id, i.nb_lignes, "
        "(select count(distinct identifiant) from droit_erp d where d.import_id = i.id) as nb_utilisateurs, "
        "(select count(*) from conflit k where k.import_id = i.id) as nb_conflits, "
        "to_char(i.importe_le, 'YYYY-MM-DD\"T\"HH24:MI:SS\"Z\"') as importe_le "
        "from import_erp i where i.mission_id = :id order by i.id desc",
        id=mission_id,
    )
