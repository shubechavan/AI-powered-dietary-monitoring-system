import numpy as np
from datetime import datetime, timedelta
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from api.db.database import get_db
from api.db.models import MealLog
from api.schemas.schemas import HealthReport
from src.models.health_analytics import NUTRIENT_COLS

router = APIRouter(prefix="/analytics", tags=["analytics"])

NUTRIENT_COLS_DB = [
    "calories", "protein_g", "carbs_g", "fat_g",
    "fiber_g", "sugar_g", "sodium_mg", "iron_mg", "calcium_mg", "vitamin_c_mg"
]


def _get_daily_records(user_id: int, days: int, db: Session) -> np.ndarray:
    """Aggregate meal logs into daily nutrient totals — shape (N_days, 10)."""
    since = datetime.utcnow() - timedelta(days=days)
    logs = db.query(MealLog).filter(
        MealLog.user_id == user_id,
        MealLog.logged_at >= since,
    ).all()

    if not logs:
        raise HTTPException(status_code=404, detail="No meal logs found for this user")

    # Group by day
    daily = {}
    for log in logs:
        day_key = log.logged_at.date()
        if day_key not in daily:
            daily[day_key] = np.zeros(len(NUTRIENT_COLS_DB))
        for i, col in enumerate(NUTRIENT_COLS_DB):
            daily[day_key][i] += getattr(log, col, 0.0) or 0.0

    return np.array(list(daily.values()))


@router.get("/health-report/{user_id}", response_model=HealthReport)
def health_report(user_id: int, days: int = 14, db: Session = Depends(get_db)):
    """Run all health analytics models on the user's recent intake history."""
    daily_records = _get_daily_records(user_id, days, db)

    from src.inference.pipeline import DietaryPipeline
    pipeline = DietaryPipeline()

    health = pipeline.analyze_health(daily_records)

    # Build consumed_today for the recommender
    consumed_today = dict(zip(NUTRIENT_COLS_DB, daily_records[-1]))
    recommendations = pipeline.get_recommendations(
        deficient_nutrients=health["deficient_nutrients"],
        consumed_today=consumed_today,
    )

    return HealthReport(
        deficient_nutrients=health["deficient_nutrients"],
        is_anomaly=health["is_anomaly"],
        predicted_tomorrow=health["predicted_tomorrow"],
        recommendations=recommendations,
    )


@router.get("/nutrient-trend/{user_id}")
def nutrient_trend(user_id: int, nutrient: str = "calories",
                   days: int = 30, db: Session = Depends(get_db)):
    """Return time-series data for a specific nutrient."""
    if nutrient not in NUTRIENT_COLS_DB:
        raise HTTPException(status_code=400, detail=f"Unknown nutrient: {nutrient}")

    since = datetime.utcnow() - timedelta(days=days)
    logs = db.query(MealLog).filter(
        MealLog.user_id == user_id,
        MealLog.logged_at >= since,
    ).all()

    daily = {}
    for log in logs:
        day = str(log.logged_at.date())
        daily[day] = daily.get(day, 0.0) + (getattr(log, nutrient) or 0.0)

    return {"nutrient": nutrient, "trend": [{"date": k, "value": v} for k, v in sorted(daily.items())]}


@router.get("/deficiency-check/{user_id}")
def deficiency_check(user_id: int, days: int = 7, db: Session = Depends(get_db)):
    """Quick deficiency check using RandomForest model."""
    daily_records = _get_daily_records(user_id, days, db)
    from src.models.health_analytics import DeficiencyDetector
    from configs import config
    import yaml
    with open("configs/config.yaml") as f:
        cfg = yaml.safe_load(f)
    detector = DeficiencyDetector.load(cfg["health_model"]["deficiency_rf"]["save_path"])
    deficient = detector.get_deficient_nutrients(daily_records)
    return {"deficient_nutrients": deficient, "days_analyzed": days}
