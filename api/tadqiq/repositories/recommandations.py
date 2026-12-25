import datetime as dt

import oracledb

from ..db import executer, lire_tout, lire_un

COLONNES = """r.id, r.mission_id, r.constat_id, reference_de('R', r.numero) as reference, r.texte,
    r.responsable_id, u.nom as responsable, to_char(r.echeance, 'YYYY-MM-DD') as echeance, r.etat,
    r.motif_renvoi"""
SOURCE = "from recommandation r left join utilisateur u on u.id = r.responsable_id"


def du_constat(cx: oracledb.Connection, constat_id: int) -> list[dict]:
    return lire_tout(cx, f"select {COLONNES} {SOURCE} where r.constat_id = :id order by r.numero", id=constat_id)


def de_la_mission(cx: oracledb.Connection, mission_id: int) -> list[dict]:
    return lire_tout(cx, f"select {COLONNES} {SOURCE} where r.mission_id = :id order by r.numero", id=mission_id)


def du_responsable(cx: oracledb.Connection, responsable_id: int) -> list[dict]:
    # La jointure sur le constat validé cache les recommandations encore en préparation.
    return lire_tout(
        cx,
        f"select {COLONNES}, m.reference as mission_reference, m.intitule as mission_intitule {SOURCE} "
        "join constat c on c.id = r.constat_id and c.statut = 'VALIDE' join mission m on m.id = r.mission_id "
        "where r.responsable_id = :id order by case when r.etat = 'CLOSE' then 1 else 0 end, r.echeance, r.id",
        id=responsable_id,
    )


def verrouiller(cx: oracledb.Connection, recommandation_id: int) -> dict | None:
    return lire_un(
        cx,
        "select r.id, r.mission_id, r.responsable_id, r.etat, c.statut as statut_constat "
        "from recommandation r join constat c on c.id = r.constat_id where r.id = :id for update of r.etat",
        id=recommandation_id,
    )


def creer(cx: oracledb.Connection, *, mission_id: int, constat_id: int, numero: int, texte: str,
          responsable_id: int | None, echeance: dt.date | None) -> None:
    executer(
        cx,
        "insert into recommandation (mission_id, constat_id, numero, texte, responsable_id, echeance) "
        "values (:mission, :constat, :numero, :texte, :responsable, :echeance)",
        mission=mission_id,
        constat=constat_id,
        numero=numero,
        texte=texte,
        responsable=responsable_id,
        echeance=echeance,
    )


def modifier(cx: oracledb.Connection, recommandation_id: int, texte: str, responsable_id: int | None,
             echeance: dt.date | None) -> None:
    executer(
        cx,
        "update recommandation set texte = :texte, responsable_id = :responsable, echeance = :echeance "
        "where id = :id",
        texte=texte,
        responsable=responsable_id,
        echeance=echeance,
        id=recommandation_id,
    )


def supprimer(cx: oracledb.Connection, recommandation_id: int) -> None:
    executer(cx, "delete from recommandation where id = :id", id=recommandation_id)


def changer_etat(cx: oracledb.Connection, recommandation_id: int, etat: str, motif: str | None = None) -> None:
    executer(cx, "update recommandation set etat = :etat, motif_renvoi = :motif where id = :id",
             etat=etat, motif=motif, id=recommandation_id)


def joindre_preuve(cx: oracledb.Connection, mission_id: int, recommandation_id: int, preuve_id: int) -> None:
    executer(
        cx,
        "insert into recommandation_preuve (mission_id, recommandation_id, preuve_id) values (:m, :r, :p)",
        m=mission_id,
        r=recommandation_id,
        p=preuve_id,
    )


def liens_preuves(cx: oracledb.Connection, recommandation_ids: list[int]) -> list[dict]:
    if not recommandation_ids:
        return []
    marques = ", ".join(f":r{i}" for i in range(len(recommandation_ids)))
    return lire_tout(
        cx,
        "select l.recommandation_id, p.id, reference_de('P', p.numero) as reference, p.nom_fichier, p.sha256 "
        "from recommandation_preuve l join preuve p on p.id = l.preuve_id "
        f"where l.recommandation_id in ({marques}) order by p.numero",
        **{f"r{i}": valeur for i, valeur in enumerate(recommandation_ids)},
    )
