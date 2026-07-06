from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import router
from app.frontend_contract_api import frontend_router


app = FastAPI(
    title="KFP-KCI 12 Type Personal Color API",
    version="0.1.0",
    description="Backend-only API for questionnaire, CIE Lab photo analysis, combined diagnosis, and report export.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api/v1")
app.include_router(frontend_router, prefix="/api")
