import hashlib
import secrets

from argon2 import PasswordHasher
from argon2.exceptions import VerificationError

_hacheur = PasswordHasher()
# Vérifié quand le courriel est inconnu, pour que la durée de la réponse ne le révèle pas.
_LEURRE = _hacheur.hash(secrets.token_urlsafe(16))


def hacher(mot_de_passe: str) -> str:
    return _hacheur.hash(mot_de_passe)


def verifier(empreinte: str | None, mot_de_passe: str) -> bool:
    try:
        _hacheur.verify(empreinte or _LEURRE, mot_de_passe)
    except VerificationError:
        return False
    return empreinte is not None


def nouveau_jeton() -> str:
    return secrets.token_urlsafe(32)


def empreinte_jeton(jeton: str) -> str:
    return hashlib.sha256(jeton.encode()).hexdigest()
