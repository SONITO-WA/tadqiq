"""Applique les migrations numérotées qui ne l'ont pas encore été.

Chaque instruction SQL ou PL/SQL se termine par une ligne « / », comme sous SQL*Plus,
ce qui permet de lancer les mêmes fichiers avec SQL*Plus ou avec ce script.
"""

import re

import oracledb

from .config import RACINE, Configuration, charger

DOSSIER = RACINE / "db" / "migrations"


def instructions(texte: str) -> list[str]:
    blocs = re.split(r"^/\s*$", texte, flags=re.MULTILINE)
    return [bloc.strip() for bloc in blocs if _contient_du_code(bloc)]


def _contient_du_code(bloc: str) -> bool:
    return any(ligne.strip() and not ligne.strip().startswith("--") for ligne in bloc.splitlines())


def migrer(configuration: Configuration) -> list[str]:
    with oracledb.connect(
        user=configuration.proprietaire,
        password=configuration.proprietaire_mdp,
        dsn=configuration.dsn,
    ) as connexion:
        curseur = connexion.cursor()
        _creer_le_suivi(curseur)
        curseur.execute("select fichier from migration")
        deja = {fichier for (fichier,) in curseur}
        appliquees = []
        for chemin in sorted(DOSSIER.glob("V*.sql")):
            if chemin.name in deja:
                continue
            texte = chemin.read_text(encoding="utf-8").replace("&app_user", configuration.app)
            for instruction in instructions(texte):
                curseur.execute(instruction)
            _verifier_la_compilation(curseur, chemin.name)
            curseur.execute("insert into migration (fichier) values (:1)", [chemin.name])
            connexion.commit()
            appliquees.append(chemin.name)
        return appliquees


def _creer_le_suivi(curseur: oracledb.Cursor) -> None:
    curseur.execute("select count(*) from user_tables where table_name = 'MIGRATION'")
    if curseur.fetchone()[0] == 0:
        curseur.execute(
            "create table migration (fichier varchar2(100) primary key, "
            "appliquee_le timestamp default sys_extract_utc(systimestamp) not null)"
        )


def _verifier_la_compilation(curseur: oracledb.Cursor, fichier: str) -> None:
    # Oracle accepte la création d'un objet invalide sans lever d'erreur.
    curseur.execute("select name, line, text from user_errors order by name, sequence")
    erreurs = [f"{nom} ligne {ligne} : {texte.strip()}" for nom, ligne, texte in curseur]
    if erreurs:
        raise RuntimeError(f"Erreurs de compilation dans {fichier} :\n" + "\n".join(erreurs))


if __name__ == "__main__":
    appliquees = migrer(charger())
    print("Migrations appliquées : " + (", ".join(appliquees) or "aucune, la base est à jour"))
