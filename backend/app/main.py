from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.db.database import engine
from app.models.models import Base
from app.api import hcps, interactions, chat

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="HCP CRM API",
    version="1.0.0",
    description="AI-First CRM for Healthcare Professional interactions"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(hcps.router, prefix="/api", tags=["HCPs"])
app.include_router(interactions.router, prefix="/api", tags=["Interactions"])
app.include_router(chat.router, prefix="/api", tags=["Chat"])


@app.get("/")
def root():
    return {"message": "HCP CRM API is running", "version": "1.0.0"}


@app.get("/health")
def health():
    return {"status": "healthy"}
