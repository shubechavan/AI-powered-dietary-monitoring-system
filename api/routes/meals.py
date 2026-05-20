import shutil
import uuid
from pathlib import Path
from datetime import date, datetime, timedelta
from typing import List

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from api.db.database import get_db
from api.db.models import MealLog
from api.schemas.schemas import MealLogCreate, MealLogOut, FoodPrediction, DailySummary

router = APIRouter(prefix="/meals", tags=["meals"])

UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def get_pipeline():
    from src.inference.pipeline import DietaryPipeline
    return DietaryPipeline()


@router.post("/predict-image", response_model=FoodPrediction)
async def predict_from_image(file: UploadFile = File(...)):
    """Upload a food image → get food name + nutrition estimate from trained models."""
    ext = Path(file.filename).suffix
    filename = f"{uuid.uuid4()}{ext}"
    save_path = UPLOAD_DIR / filename
    with open(save_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    pipeline = get_pipeline()
    result = pipeline.predict_food(str(save_path))
    return FoodPrediction(**result)


@router.post("/log", response_model=MealLogOut)
def log_meal(meal: MealLogCreate, user_id: int, db: Session = Depends(get_db)):
    """Manually log a meal with nutrition info."""
    log = MealLog(user_id=user_id, **meal.model_dump())
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


@router.post("/log-from-image", response_model=MealLogOut)
async def log_from_image(user_id: int, meal_type: str,
                          file: UploadFile = File(...),
                          db: Session = Depends(get_db)):
    """Upload image → auto-detect food → save to meal log."""
    ext = Path(file.filename).suffix
    filename = f"{uuid.uuid4()}{ext}"
    save_path = UPLOAD_DIR / filename
    with open(save_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    pipeline = get_pipeline()
    result = pipeline.predict_food(str(save_path))

    log = MealLog(
        user_id=user_id,
        food_name=result["predicted_food"],
        meal_type=meal_type,
        confidence=result["confidence"],
        image_path=str(save_path),
        **result["nutrition"],
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


@router.get("/history/{user_id}", response_model=List[MealLogOut])
def get_history(user_id: int, days: int = 7, db: Session = Depends(get_db)):
    since = datetime.utcnow() - timedelta(days=days)
    logs = db.query(MealLog).filter(
        MealLog.user_id == user_id,
        MealLog.logged_at >= since
    ).order_by(MealLog.logged_at.desc()).all()
    return logs


@router.get("/daily-summary/{user_id}", response_model=DailySummary)
def daily_summary(user_id: int, target_date: str = None, db: Session = Depends(get_db)):
    if target_date is None:
        target_date = str(date.today())
    day = datetime.strptime(target_date, "%Y-%m-%d")
    next_day = day + timedelta(days=1)

    logs = db.query(MealLog).filter(
        MealLog.user_id == user_id,
        MealLog.logged_at >= day,
        MealLog.logged_at < next_day,
    ).all()

    return DailySummary(
        date=target_date,
        total_calories=sum(m.calories for m in logs),
        total_protein_g=sum(m.protein_g for m in logs),
        total_carbs_g=sum(m.carbs_g for m in logs),
        total_fat_g=sum(m.fat_g for m in logs),
        total_fiber_g=sum(m.fiber_g for m in logs),
        meal_count=len(logs),
    )
