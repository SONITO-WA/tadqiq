import oracledb

from ..acces import AUDITE, AUDITEUR, CHEF, Utilisateur, exiger_membre
from ..erreurs import conflit, interdit, introuvable, invalide
from ..repositories import constats as repo
from ..repositories import missions as missions_repo
from ..repositories import preuves as preuves_repo
from ..repositories import recommandations as recommandations_repo
from ..repositories import utilisateurs as utilisateurs_repo

MODIFIABLE = ("BROUILLON", "RENVOYE")
OBLIGATOIRES = {
    "fait": "fait",
    "critere": "critère",
    "cause": "cause",
    "risque": "risque",
    "probabilite": "probabilité",
    "impact": "impact",
}


def actions_possibles(constat: dict, utilisateur: Utilisateur) -> list[str]:
    """Seule source des boutons affichés : l'interface ne rejoue pas les règles."""
    statut, est_auteur = constat["statut"], constat["auteur_id"] == utilisateur.id
    if utilisateur.role == AUDITEUR:
        if statut == "PROPOSE":
            return ["accepter", "rejeter"]
        if statut in MODIFIABLE and est_auteur:
            return ["modifier", "soumettre"]
    if utilisateur.role == CHEF and statut == "EN_RELECTURE" and not est_auteur:
        return ["valider", "renvoyer"]
    return []


def lire(cx: oracledb.Connection, constat_id: int, utilisateur: Utilisateur) -> dict:
    constat = repo.par_id(cx, constat_id)
    if constat is None:
        raise introuvable("Constat")
    exiger_membre(cx, utilisateur, constat["mission_id"])
    constat["valide_le"] = constat.pop("valide_le_iso")
    evaluation_preuves = [
        lien["preuve_id"]
        for lien in preuves_repo.liens_evaluations(cx, constat["mission_id"])
        if lien["evaluation_id"] == constat["mission_controle_id"]
    ]
    recommandations = recommandations_repo.du_constat(cx, constat_id)
    liens = recommandations_repo.liens_preuves(cx, [r["id"] for r in recommandations])
    for recommandation in recommandations:
        recommandation["preuves"] = [p for p in liens if p["recommandation_id"] == recommandation["id"]]
    return {
        **constat,
        "preuves": preuves_repo.du_constat(cx, constat_id),
        "controle_preuve_ids": evaluation_preuves,
        "conflits": repo.conflits(cx, constat_id),
        "remarques": repo.remarques(cx, constat_id),
        "recommandations": recommandations,
        "actions": actions_possibles(constat, utilisateur),
    }


def creer(cx: oracledb.Connection, mission_id: int, auditeur: Utilisateur, donnees: dict) -> int:
    exiger_membre(cx, auditeur, mission_id)
    _verifier_les_liens(cx, mission_id, donnees)
    constat_id = repo.creer(
        cx,
        mission_id=mission_id,
        numero=missions_repo.numero_suivant(cx, mission_id, "constat"),
        auteur_id=auditeur.id,
        champs=donnees,
    )
    for preuve_id in set(donnees["preuve_ids"]):
        repo.lier_preuve(cx, mission_id, constat_id, preuve_id)
    _synchroniser_recommandations(cx, mission_id, constat_id, donnees["recommandations"])
    cx.commit()
    return constat_id


def modifier(cx: oracledb.Connection, constat_id: int, auditeur: Utilisateur, donnees: dict) -> None:
    constat = _verrouiller(cx, constat_id, auditeur, "modifier")
    mission_id = constat["mission_id"]
    _verifier_les_liens(cx, mission_id, donnees)
    repo.modifier(cx, constat_id, donnees)
    avant, apres = repo.preuve_ids(cx, constat_id), set(donnees["preuve_ids"])
    for preuve_id in apres - avant:
        repo.lier_preuve(cx, mission_id, constat_id, preuve_id)
    for preuve_id in avant - apres:
        repo.delier_preuve(cx, constat_id, preuve_id)
    _synchroniser_recommandations(cx, mission_id, constat_id, donnees["recommandations"])
    cx.commit()


def accepter(cx: oracledb.Connection, constat_id: int, auditeur: Utilisateur) -> None:
    _verrouiller(cx, constat_id, auditeur, "accepter")
    repo.accepter(cx, constat_id, auditeur.id)
    cx.commit()


def rejeter(cx: oracledb.Connection, constat_id: int, auditeur: Utilisateur, motif: str) -> None:
    _verrouiller(cx, constat_id, auditeur, "rejeter")
    repo.rejeter(cx, constat_id, auditeur.id, motif)
    cx.commit()


def soumettre(cx: oracledb.Connection, constat_id: int, auditeur: Utilisateur) -> None:
    constat = _verrouiller(cx, constat_id, auditeur, "soumettre")
    manquants = [
        {"champ": champ, "message": f"Remplissez le champ « {libelle} »."}
        for champ, libelle in OBLIGATOIRES.items()
        if constat[champ] is None
    ]
    if not recommandations_repo.du_constat(cx, constat_id):
        manquants.append({"champ": "recommandations", "message": "Ajoutez au moins une recommandation."})
    if missions_repo.evaluation(cx, constat["mission_controle_id"])["resultat"] not in ("PARTIEL", "NON_CONFORME"):
        manquants.append({"champ": "mission_controle_id",
                          "message": "Évaluez d'abord le contrôle « partiel » ou « non conforme »."})
    if manquants:
        raise invalide("Le constat est incomplet.", manquants)
    repo.changer_statut(cx, constat_id, "EN_RELECTURE")
    cx.commit()


def valider(cx: oracledb.Connection, constat_id: int, chef: Utilisateur) -> None:
    _verrouiller(cx, constat_id, chef, "valider")
    incompletes = [
        {"champ": "recommandations",
         "message": f"{r['reference']} : il manque le responsable ou l'échéance. Renvoyez le constat."}
        for r in recommandations_repo.du_constat(cx, constat_id)
        if r["responsable_id"] is None or r["echeance"] is None
    ]
    if incompletes:
        raise invalide(incompletes[0]["message"], incompletes)
    repo.valider(cx, constat_id, chef.id)
    cx.commit()


def renvoyer(cx: oracledb.Connection, constat_id: int, chef: Utilisateur, remarque: str) -> None:
    _verrouiller(cx, constat_id, chef, "renvoyer")
    repo.ajouter_remarque(cx, constat_id, chef.id, remarque)
    repo.changer_statut(cx, constat_id, "RENVOYE")
    cx.commit()


def _verrouiller(cx: oracledb.Connection, constat_id: int, utilisateur: Utilisateur, action: str) -> dict:
    constat = repo.verrouiller(cx, constat_id)
    if constat is None:
        raise introuvable("Constat")
    exiger_membre(cx, utilisateur, constat["mission_id"])
    if action in ("valider", "renvoyer") and constat["auteur_id"] == utilisateur.id:
        raise interdit("L'auteur d'un constat ne peut pas le relire lui-même.")
    if action in ("modifier", "soumettre") and constat["statut"] in MODIFIABLE \
            and constat["auteur_id"] != utilisateur.id:
        raise interdit("Seul l'auteur du constat peut le modifier ou le soumettre.")
    if action not in actions_possibles(constat, utilisateur):
        raise conflit("L'état actuel du constat ne permet pas cette action. Rechargez la page.")
    return constat


def _verifier_les_liens(cx: oracledb.Connection, mission_id: int, donnees: dict) -> None:
    evaluation = missions_repo.evaluation(cx, donnees["mission_controle_id"])
    if evaluation is None or evaluation["mission_id"] != mission_id:
        raise invalide("Ce contrôle n'appartient pas à la mission.")
    if not donnees["preuve_ids"]:
        raise invalide("Un constat doit avoir au moins une preuve.",
                       [{"champ": "preuve_ids", "message": "Choisissez au moins une preuve."}])
    de_la_mission = {preuve["id"] for preuve in preuves_repo.de_la_mission(cx, mission_id)}
    if not set(donnees["preuve_ids"]) <= de_la_mission:
        raise invalide("Une des preuves n'appartient pas à la mission.")
    for recommandation in donnees["recommandations"]:
        responsable = recommandation["responsable_id"]
        if responsable is not None and not utilisateurs_repo.a_le_role(cx, responsable, AUDITE):
            raise invalide("Le responsable d'une recommandation doit avoir le rôle audité.")


def _synchroniser_recommandations(cx: oracledb.Connection, mission_id: int, constat_id: int,
                                  saisies: list[dict]) -> None:
    existantes = {r["id"] for r in recommandations_repo.du_constat(cx, constat_id)}
    conservees = {s["id"] for s in saisies if s.get("id") is not None}
    if not conservees <= existantes:
        raise invalide("Une recommandation n'appartient pas à ce constat.")
    for recommandation_id in existantes - conservees:
        recommandations_repo.supprimer(cx, recommandation_id)
    for saisie in saisies:
        valeurs = {cle: saisie[cle] for cle in ("texte", "responsable_id", "echeance")}
        if saisie.get("id") is None:
            numero = missions_repo.numero_suivant(cx, mission_id, "recommandation")
            recommandations_repo.creer(cx, mission_id=mission_id, constat_id=constat_id, numero=numero, **valeurs)
        else:
            recommandations_repo.modifier(cx, saisie["id"], **valeurs)
