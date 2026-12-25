import oracledb

from .. import securite
from ..erreurs import ErreurMetier
from ..repositories import utilisateurs as repo


def connecter(cx: oracledb.Connection, courriel: str, mot_de_passe: str) -> tuple[str, dict]:
    compte = repo.par_courriel(cx, courriel.strip().lower())
    empreinte = compte["mot_de_passe_hash"] if compte else None
    if not securite.verifier(empreinte, mot_de_passe):
        raise ErreurMetier(401, "Courriel ou mot de passe incorrect.")
    jeton = securite.nouveau_jeton()
    repo.ouvrir_session(cx, securite.empreinte_jeton(jeton), compte["id"])
    cx.commit()
    return jeton, {cle: compte[cle] for cle in ("id", "nom", "courriel", "role")}


def deconnecter(cx: oracledb.Connection, jeton: str) -> None:
    repo.fermer_session(cx, securite.empreinte_jeton(jeton))
    cx.commit()
