from fastapi import FastAPI

from app.db.database import Base, engine
from app.models import claim  # noqa: F401  (register models)
from app.routes import auth, claims

Base.metadata.create_all(bind=engine)

app = FastAPI(title="FBS Claims API")
app.include_router(auth.router, tags=["auth"])
app.include_router(claims.router, tags=["claims"])


@app.get("/health")
def health():
    return {"status": "ok"}
