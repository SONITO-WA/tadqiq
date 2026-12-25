import oracledb

from ..db import executer, inserer, lire_tout, lire_un


def demander(cx: oracledb.Connection, mission_id: int, demandeur_id: int) -> int:
    return inserer(
        cx,
        "insert into outbox (mission_id, demande_par) values (:mission, :demandeur) returning id into :retour",
        mission=mission_id,
        demandeur=demandeur_id,
    )


def de_la_mission(cx: oracledb.Connection, mission_id: int) -> list[dict]:
    return lire_tout(
        cx,
        "select o.id as demande_id, o.statut, o.erreur, r.id as rapport_id, r.sha256, "
        "to_char(o.demande_le, 'YYYY-MM-DD\"T\"HH24:MI:SS\"Z\"') as demande_le, "
        "to_char(r.genere_le, 'YYYY-MM-DD\"T\"HH24:MI:SS\"Z\"') as genere_le "
        "from outbox o left join rapport r on r.outbox_id = o.id "
        "where o.mission_id = :id order by o.id desc",
        id=mission_id,
    )


def par_id(cx: oracledb.Connection, rapport_id: int) -> dict | None:
    return lire_un(cx, "select mission_id, contenu from rapport where id = :id", id=rapport_id)


def suivante_a_traiter(cx: oracledb.Connection) -> dict | None:
    """Verrouille une seule demande libre ou abandonnée, en sautant celles d'un autre worker."""
    with cx.cursor() as curseur:
        # Une ligne à la fois : Oracle ne verrouille que les lignes réellement lues.
        curseur.arraysize = 1
        curseur.prefetchrows = 0
        curseur.execute(
            "select id, mission_id, tentatives from outbox "
            "where statut = 'EN_ATTENTE' "
            "or (statut = 'EN_COURS' and bail_expire_le < sys_extract_utc(systimestamp)) "
            "order by id for update skip locked"
        )
        ligne = curseur.fetchone()
    return dict(zip(("id", "mission_id", "tentatives"), ligne, strict=True)) if ligne else None


def reserver(cx: oracledb.Connection, demande_id: int, worker: str, bail_secondes: int) -> None:
    executer(
        cx,
        "update outbox set statut = 'EN_COURS', pris_par = :worker, tentatives = tentatives + 1, "
        "bail_expire_le = sys_extract_utc(systimestamp) + numtodsinterval(:bail, 'SECOND') where id = :id",
        worker=worker,
        bail=bail_secondes,
        id=demande_id,
    )


def toujours_a_moi(cx: oracledb.Connection, demande_id: int, worker: str) -> bool:
    return (
        lire_un(
            cx,
            "select id from outbox where id = :id and statut = 'EN_COURS' and pris_par = :worker for update",
            id=demande_id,
            worker=worker,
        )
        is not None
    )


def enregistrer(cx: oracledb.Connection, demande_id: int, mission_id: int, contenu: bytes, sha256: str) -> None:
    with cx.cursor() as curseur:
        curseur.setinputsizes(contenu=oracledb.DB_TYPE_BLOB)
        curseur.execute(
            "insert into rapport (outbox_id, mission_id, contenu, sha256) "
            "values (:demande, :mission, :contenu, :sha256)",
            dict(demande=demande_id, mission=mission_id, contenu=contenu, sha256=sha256),
        )


def terminer(cx: oracledb.Connection, demande_id: int) -> None:
    executer(cx, "update outbox set statut = 'TERMINE', erreur = null, bail_expire_le = null where id = :id",
             id=demande_id)


def signaler_echec(cx: oracledb.Connection, demande_id: int, statut: str, erreur: str) -> None:
    executer(
        cx,
        "update outbox set statut = :statut, erreur = :erreur, bail_expire_le = null where id = :id",
        statut=statut,
        erreur=erreur[:500],
        id=demande_id,
    )
