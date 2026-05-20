"""
FastAPI backend — AI-Powered Dietary Monitoring and Health Analytics System.

Start:
  uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

Docs:
  http://localhost:8000/docs
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.db.database import engine, Base
from api.routes import meals, analytics

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Dietary Monitoring & Health Analytics",
    description="ML-powered food recognition, nutrition tracking, and health analytics — no external AI APIs",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(meals.router)
app.include_router(analytics.router)


@app.get("/")
def root():
    return {"message": "Dietary Monitoring API is running", "docs": "/docs"}


@app.get("/health")
def health_check():
    return {"status": "ok"}
