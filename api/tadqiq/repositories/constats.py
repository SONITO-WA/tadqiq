import oracledb

from ..db import executer, inserer, lire_tout, lire_un

CHAMPS = ("titre", "fait", "critere", "cause", "risque", "probabilite", "impact", "mission_controle_id")


def verrouiller(cx: oracledb.Connection, constat_id: int) -> dict | None:
    return lire_un(
        cx,
        "select id, mission_id, mission_controle_id, statut, titre, fait, critere, cause, risque, "
        "probabilite, impact, auteur_id from constat where id = :id for update",
        id=constat_id,
    )


def par_id(cx: oracledb.Connection, constat_id: int) -> dict | None:
    return lire_un(
        cx,
        "select v.*, to_char(v.valide_le, 'YYYY-MM-DD\"T\"HH24:MI:SS\"Z\"') as valide_le_iso "
        "from v_constat v where v.id = :id",
        id=constat_id,
    )


def de_la_mission(cx: oracledb.Connection, mission_id: int) -> list[dict]:
    return lire_tout(
        cx,
        "select id, reference, statut, titre, score, niveau, auteur, mission_controle_id, "
        "controle_reference, nb_preuves from v_constat where mission_id = :id order by numero",
        id=mission_id,
    )


def creer(cx: oracledb.Connection, *, mission_id: int, numero: int, auteur_id: int, champs: dict) -> int:
    return inserer(
        cx,
        "insert into constat (mission_id, mission_controle_id, numero, statut, titre, fait, critere, cause, "
        "risque, probabilite, impact, auteur_id) values (:mission, :mission_controle_id, :numero, 'BROUILLON', "
        ":titre, :fait, :critere, :cause, :risque, :probabilite, :impact, :auteur) returning id into :retour",
        mission=mission_id,
        numero=numero,
        auteur=auteur_id,
        **{champ: champs[champ] for champ in CHAMPS},
    )


def modifier(cx: oracledb.Connection, constat_id: int, champs: dict) -> None:
    affectations = ", ".join(f"{champ} = :{champ}" for champ in CHAMPS)
    executer(
        cx,
        f"update constat set {affectations} where id = :id",
        id=constat_id,
        **{champ: champs[champ] for champ in CHAMPS},
    )


def accepter(cx: oracledb.Connection, constat_id: int, auteur_id: int) -> None:
    executer(cx, "update constat set statut = 'BROUILLON', auteur_id = :auteur where id = :id",
             auteur=auteur_id, id=constat_id)


def rejeter(cx: oracledb.Connection, constat_id: int, auteur_id: int, motif: str) -> None:
    executer(cx, "update constat set statut = 'REJETE', auteur_id = :auteur, motif_rejet = :motif where id = :id",
             auteur=auteur_id, motif=motif, id=constat_id)


def changer_statut(cx: oracledb.Connection, constat_id: int, statut: str) -> None:
    executer(cx, "update constat set statut = :statut where id = :id", statut=statut, id=constat_id)


def valider(cx: oracledb.Connection, constat_id: int, valideur_id: int) -> None:
    executer(
        cx,
        "update constat set statut = 'VALIDE', valideur_id = :valideur, "
        "valide_le = sys_extract_utc(systimestamp) where id = :id",
        valideur=valideur_id,
        id=constat_id,
    )


def lier_preuve(cx: oracledb.Connection, mission_id: int, constat_id: int, preuve_id: int) -> None:
    executer(cx, "insert into constat_preuve (mission_id, constat_id, preuve_id) values (:m, :c, :p)",
             m=mission_id, c=constat_id, p=preuve_id)


def delier_preuve(cx: oracledb.Connection, constat_id: int, preuve_id: int) -> None:
    executer(cx, "delete from constat_preuve where constat_id = :c and preuve_id = :p", c=constat_id, p=preuve_id)


def preuve_ids(cx: oracledb.Connection, constat_id: int) -> set[int]:
    lignes = lire_tout(cx, "select preuve_id from constat_preuve where constat_id = :id", id=constat_id)
    return {ligne["preuve_id"] for ligne in lignes}


def conflits(cx: oracledb.Connection, constat_id: int) -> list[dict]:
    return lire_tout(
        cx,
        "select k.identifiant, k.nom, k.ligne_a, k.ligne_b, r.reference as regle, r.permission_a, r.permission_b, "
        "a.role as role_a, b.role as role_b from conflit k "
        "join regle_conflit r on r.id = k.regle_id "
        "join droit_erp a on a.import_id = k.import_id and a.ligne = k.ligne_a "
        "join droit_erp b on b.import_id = k.import_id and b.ligne = k.ligne_b "
        "where k.constat_id = :id order by k.identifiant",
        id=constat_id,
    )


def remarques(cx: oracledb.Connection, constat_id: int) -> list[dict]:
    return lire_tout(
        cx,
        "select r.id, r.texte, u.nom as auteur, to_char(r.creee_le, 'YYYY-MM-DD\"T\"HH24:MI:SS\"Z\"') as creee_le "
        "from remarque r join utilisateur u on u.id = r.auteur_id where r.constat_id = :id order by r.creee_le",
        id=constat_id,
    )


def ajouter_remarque(cx: oracledb.Connection, constat_id: int, auteur_id: int, texte: str) -> None:
    executer(cx, "insert into remarque (constat_id, auteur_id, texte) values (:c, :a, :t)",
             c=constat_id, a=auteur_id, t=texte)
