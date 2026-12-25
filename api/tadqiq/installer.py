"""Crée les deux comptes Oracle de Tadqiq, puis applique les migrations.

    python -m tadqiq.installer          comptes TADQIQ et TADQIQ_APP
    python -m tadqiq.installer --test   comptes TADQIQ_TEST et TADQIQ_TEST_APP, pour les tests

Le script ne crée que ces comptes. Il ne supprime rien et ne touche à aucun autre schéma.
Le mot de passe SYSTEM est demandé à l'écran et n'est jamais enregistré.
"""

import argparse
import getpass
import os
import secrets
from pathlib import Path

import oracledb

from .config import FICHIER_ENV, RACINE, charger
from .migrer import migrer

DROITS_PROPRIETAIRE = "create session, create table, create view, create procedure, create trigger, create sequence"


def mot_de_passe() -> str:
    # Lettres et chiffres seulement : valable tel quel dans Oracle et dans un fichier .env.
    return "Tq" + secrets.token_hex(12)


def preparer_env(chemin: Path, test: bool) -> None:
    suffixe = "_TEST" if test else ""
    modele = {
        "ORACLE_DSN": os.environ.get("ORACLE_DSN", "localhost:1521/XEPDB1"),
        "TADQIQ_PROPRIETAIRE": f"TADQIQ{suffixe}",
        "TADQIQ_PROPRIETAIRE_MDP": mot_de_passe(),
        "TADQIQ_APP": f"TADQIQ{suffixe}_APP",
        "TADQIQ_APP_MDP": mot_de_passe(),
        "DEMO_MDP": mot_de_passe(),
    }
    if not chemin.exists():
        chemin.write_text("".join(f"{cle}={valeur}\n" for cle, valeur in modele.items()), encoding="utf-8")
        print(f"{chemin} créé avec des mots de passe tirés au hasard.")


def creer_compte(curseur: oracledb.Cursor, nom: str, secret: str, droits: str, espace: str | None) -> None:
    if not nom.replace("_", "").isalnum() or not nom.upper().startswith("TADQIQ"):
        raise SystemExit(f"Nom de compte refusé : {nom}. Il doit commencer par TADQIQ.")
    curseur.execute("select count(*) from all_users where username = upper(:1)", [nom])
    if curseur.fetchone()[0]:
        print(f"Le compte {nom} existe déjà : il est laissé tel quel.")
        return
    curseur.execute(f'create user {nom} identified by "{secret}"')
    curseur.execute(f"grant {droits} to {nom}")
    if espace:
        curseur.execute(f"alter user {nom} quota unlimited on {espace}")
    print(f"Compte {nom} créé.")


def main() -> None:
    options = argparse.ArgumentParser(description=__doc__)
    options.add_argument("--test", action="store_true", help="crée les comptes réservés aux tests")
    test = options.parse_args().test

    chemin = RACINE / ".env.test" if test else FICHIER_ENV
    preparer_env(chemin, test)
    os.environ["TADQIQ_ENV"] = str(chemin)

    from dotenv import load_dotenv

    load_dotenv(chemin, override=True)
    configuration = charger()
    secret_system = os.environ.get("ORACLE_SYSTEM_MDP") or getpass.getpass("Mot de passe SYSTEM : ")

    with oracledb.connect(user="system", password=secret_system, dsn=configuration.dsn) as connexion:
        curseur = connexion.cursor()
        curseur.execute(
            "select property_value from database_properties "
            "where property_name = 'DEFAULT_PERMANENT_TABLESPACE'"
        )
        espace = curseur.fetchone()[0]
        creer_compte(curseur, configuration.proprietaire, configuration.proprietaire_mdp,
                     DROITS_PROPRIETAIRE, espace)
        creer_compte(curseur, configuration.app, configuration.app_mdp, "create session", None)

    appliquees = migrer(configuration)
    print("Migrations appliquées : " + (", ".join(appliquees) or "aucune, la base est à jour"))


if __name__ == "__main__":
    main()
