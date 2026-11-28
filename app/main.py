from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.v1 import analysis

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Backend for QuoteScanner AI Negotiation Agent"
)

# CORS Configuration (Critical for Angular communication)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Router
app.include_router(analysis.router, prefix=settings.API_V1_STR + "/analysis", tags=["Analysis"])

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "QuoteScanner AI Engine"}
