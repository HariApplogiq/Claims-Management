from fastapi import FastAPI
from app.routes import auth,claims
app=FastAPI(); app.include_router(auth.router); app.include_router(claims.router)
