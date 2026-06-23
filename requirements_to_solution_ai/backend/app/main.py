from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.routes import router as api_router

app = FastAPI(
    title=settings.APP_NAME,
    description="Domain-specific multimodal RAG system recommending NI & Endaq products "
                "from customer requirements.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/")
def root():
    return {
        "app": settings.APP_NAME,
        "status": "ok",
        "snapshot_date": settings.CURRENT_SNAPSHOT_DATE,
        "mock_mode": settings.USE_MOCK_VECTOR_DB,
    }


@app.get("/health")
def health():
    return {"status": "healthy"}
