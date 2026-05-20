from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List


class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    age: Optional[int] = None
    weight_kg: Optional[float] = None
    height_cm: Optional[float] = None


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    created_at: datetime

    class Config:
        from_attributes = True


class MealLogCreate(BaseModel):
    food_name: str
    meal_type: str
    calories: float = 0.0
    protein_g: float = 0.0
    carbs_g: float = 0.0
    fat_g: float = 0.0
    fiber_g: float = 0.0
    sugar_g: float = 0.0
    sodium_mg: float = 0.0
    iron_mg: float = 0.0
    calcium_mg: float = 0.0
    vitamin_c_mg: float = 0.0


class MealLogOut(MealLogCreate):
    id: int
    user_id: int
    logged_at: datetime
    confidence: Optional[float] = None
    image_path: Optional[str] = None

    class Config:
        from_attributes = True


class FoodPrediction(BaseModel):
    predicted_food: str
    confidence: float
    top_predictions: List[dict]
    nutrition: dict


class HealthReport(BaseModel):
    deficient_nutrients: List[str]
    is_anomaly: bool
    predicted_tomorrow: dict
    recommendations: List[dict]


class DailySummary(BaseModel):
    date: str
    total_calories: float
    total_protein_g: float
    total_carbs_g: float
    total_fat_g: float
    total_fiber_g: float
    meal_count: int
