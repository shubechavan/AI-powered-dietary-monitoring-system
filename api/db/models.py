from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from api.db.database import Base


class User(Base):
    __tablename__ = "users"
    id            = Column(Integer, primary_key=True, index=True)
    username      = Column(String, unique=True, index=True, nullable=False)
    email         = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    age           = Column(Integer)
    weight_kg     = Column(Float)
    height_cm     = Column(Float)
    created_at    = Column(DateTime, default=datetime.utcnow)
    meal_logs     = relationship("MealLog", back_populates="user")


class MealLog(Base):
    __tablename__ = "meal_logs"
    id            = Column(Integer, primary_key=True, index=True)
    user_id       = Column(Integer, ForeignKey("users.id"), nullable=False)
    food_name     = Column(String, nullable=False)
    meal_type     = Column(String, nullable=False)   # breakfast/lunch/dinner/snack
    logged_at     = Column(DateTime, default=datetime.utcnow)
    image_path    = Column(String, nullable=True)
    confidence    = Column(Float, nullable=True)
    # Macros
    calories      = Column(Float, default=0.0)
    protein_g     = Column(Float, default=0.0)
    carbs_g       = Column(Float, default=0.0)
    fat_g         = Column(Float, default=0.0)
    fiber_g       = Column(Float, default=0.0)
    # Extended nutrients
    sugar_g       = Column(Float, default=0.0)
    sodium_mg     = Column(Float, default=0.0)
    iron_mg       = Column(Float, default=0.0)
    calcium_mg    = Column(Float, default=0.0)
    vitamin_c_mg  = Column(Float, default=0.0)

    user = relationship("User", back_populates="meal_logs")
