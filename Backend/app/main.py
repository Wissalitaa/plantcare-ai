"""FastAPI application entrypoint for PlantCare AI."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import Base, engine
from app.routers import auth, chat, diagnosis, diseases
from app.services import ai_bridge


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables if migrations have not been run (dev convenience).
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="API locale de diagnostic des maladies des plantes (CNN + ML + NLP).",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix=settings.api_v1_prefix)
app.include_router(diagnosis.router, prefix=settings.api_v1_prefix)
app.include_router(diseases.router, prefix=settings.api_v1_prefix)
app.include_router(chat.router, prefix=settings.api_v1_prefix)

# Serve uploaded images so the frontend / PDF can reference them.
app.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")


@app.get("/api/health", tags=["Système"])
def health() -> dict:
    return {
        "status": "ok",
        "app": settings.app_name,
        "cnn_model": ai_bridge.cnn_available(),
        "ml_model": ai_bridge.symptom_available(),
    }


@app.get("/", tags=["Système"])
def root() -> dict:
    return {"message": "PlantCare AI API. Voir /docs pour la documentation."}
