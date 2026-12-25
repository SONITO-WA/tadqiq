import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

RACINE = Path(__file__).resolve().parents[2]
FICHIER_ENV = Path(os.environ.get("TADQIQ_ENV", RACINE / ".env"))


@dataclass(frozen=True)
class Configuration:
    dsn: str
    proprietaire: str
    proprietaire_mdp: str
    app: str
    app_mdp: str
    demo_mdp: str


def charger() -> Configuration:
    load_dotenv(FICHIER_ENV)
    manquantes = [n for n in ("TADQIQ_PROPRIETAIRE_MDP", "TADQIQ_APP_MDP") if not os.environ.get(n)]
    if manquantes:
        raise RuntimeError(
            f"Variables absentes de {FICHIER_ENV} : {', '.join(manquantes)}. "
            "Lancez d'abord : python -m tadqiq.installer"
        )
    return Configuration(
        dsn=os.environ.get("ORACLE_DSN", "localhost:1521/XEPDB1"),
        proprietaire=os.environ.get("TADQIQ_PROPRIETAIRE", "TADQIQ"),
        proprietaire_mdp=os.environ["TADQIQ_PROPRIETAIRE_MDP"],
        app=os.environ.get("TADQIQ_APP", "TADQIQ_APP"),
        app_mdp=os.environ["TADQIQ_APP_MDP"],
        demo_mdp=os.environ.get("DEMO_MDP", ""),
    )
