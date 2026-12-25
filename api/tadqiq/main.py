from fastapi import FastAPI

from . import erreurs
from .routes import constats, missions, preuves, session, suivi

application = FastAPI(title="Tadqiq", docs_url="/api/docs", openapi_url="/api/openapi.json", redoc_url=None)
erreurs.brancher(application)
for module in (session, missions, preuves, constats, suivi):
    application.include_router(module.routeur, prefix="/api")
