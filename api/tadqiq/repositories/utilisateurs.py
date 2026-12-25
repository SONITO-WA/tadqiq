import oracledb

from ..db import executer, lire_tout, lire_un

DUREE_SESSION_HEURES = 8


def par_courriel(cx: oracledb.Connection, courriel: str) -> dict | None:
    return lire_un(
        cx,
        "select id, nom, courriel, role, mot_de_passe_hash from utilisateur "
        "where courriel = :courriel and actif = 1",
        courriel=courriel,
    )


def ouvrir_session(cx: oracledb.Connection, jeton_hash: str, utilisateur_id: int) -> None:
    executer(
        cx,
        "delete from session_utilisateur where utilisateur_id = :id and expire_le < sys_extract_utc(systimestamp)",
        id=utilisateur_id,
    )
    executer(
        cx,
        "insert into session_utilisateur (jeton_hash, utilisateur_id, expire_le) "
        "values (:jeton, :id, sys_extract_utc(systimestamp) + numtodsinterval(:heures, 'HOUR'))",
        jeton=jeton_hash,
        id=utilisateur_id,
        heures=DUREE_SESSION_HEURES,
    )


def fermer_session(cx: oracledb.Connection, jeton_hash: str) -> None:
    executer(cx, "delete from session_utilisateur where jeton_hash = :jeton", jeton=jeton_hash)


def par_session(cx: oracledb.Connection, jeton_hash: str) -> dict | None:
    return lire_un(
        cx,
        "select u.id, u.nom, u.courriel, u.role from session_utilisateur s "
        "join utilisateur u on u.id = s.utilisateur_id "
        "where s.jeton_hash = :jeton and s.expire_le > sys_extract_utc(systimestamp) and u.actif = 1",
        jeton=jeton_hash,
    )


def par_role(cx: oracledb.Connection, role: str) -> list[dict]:
    return lire_tout(
        cx, "select id, nom, role from utilisateur where role = :role and actif = 1 order by nom", role=role
    )


def a_le_role(cx: oracledb.Connection, utilisateur_id: int, role: str) -> bool:
    return (
        lire_un(
            cx,
            "select id from utilisateur where id = :id and role = :role and actif = 1",
            id=utilisateur_id,
            role=role,
        )
        is not None
    )
