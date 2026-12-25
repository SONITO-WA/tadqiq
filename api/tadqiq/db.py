"""Connexions Oracle de l'application et petites fonctions de lecture et d'écriture."""

from collections.abc import Iterator
from functools import cache
from typing import Any

import oracledb

from .config import charger

# Les preuves et les rapports tiennent en mémoire : inutile de manipuler des objets LOB.
oracledb.defaults.fetch_lobs = False


@cache
def reserve() -> oracledb.ConnectionPool:
    configuration = charger()

    def preparer(connexion: oracledb.Connection, _etiquette: str) -> None:
        connexion.current_schema = configuration.proprietaire

    return oracledb.create_pool(
        user=configuration.app,
        password=configuration.app_mdp,
        dsn=configuration.dsn,
        min=1,
        max=8,
        increment=1,
        session_callback=preparer,
    )


def connexion() -> Iterator[oracledb.Connection]:
    with reserve().acquire() as cx:
        try:
            yield cx
        finally:
            cx.rollback()
            # La connexion resservira : l'identité ne doit pas rester dessus. Affecter une chaîne
            # vide à client_identifier coupe la connexion avec Oracle 21c XE (ORA-03137).
            with cx.cursor() as curseur:
                curseur.callproc("dbms_session.clear_identifier")


def lire_tout(cx: oracledb.Connection, sql: str, **valeurs: Any) -> list[dict[str, Any]]:
    with cx.cursor() as curseur:
        curseur.execute(sql, valeurs)
        colonnes = [colonne.name.lower() for colonne in curseur.description]
        return [dict(zip(colonnes, ligne, strict=True)) for ligne in curseur]


def lire_un(cx: oracledb.Connection, sql: str, **valeurs: Any) -> dict[str, Any] | None:
    lignes = lire_tout(cx, sql, **valeurs)
    return lignes[0] if lignes else None


def executer(cx: oracledb.Connection, sql: str, **valeurs: Any) -> int:
    with cx.cursor() as curseur:
        curseur.execute(sql, valeurs)
        return curseur.rowcount


def inserer(cx: oracledb.Connection, sql: str, **valeurs: Any) -> int:
    """Exécute un INSERT ou un UPDATE terminé par « returning <colonne> into :retour »."""
    with cx.cursor() as curseur:
        retour = curseur.var(int)
        curseur.execute(sql, {**valeurs, "retour": retour})
        return retour.getvalue()[0]
