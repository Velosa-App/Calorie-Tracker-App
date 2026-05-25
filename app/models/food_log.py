from sqlalchemy import Column, Integer, String, Float, DateTime, func
from app.models.database import Base


class FoodLog(Base):
    __tablename__ = "food_logs"

    id = Column(Integer, primary_key=True, index=True)
    food_name = Column(String, nullable=False)
    brand = Column(String, default="")
    restaurant = Column(String, default="")
    calories = Column(Float, default=0)
    protein_g = Column(Float, default=0)
    carbs_g = Column(Float, default=0)
    fat_g = Column(Float, default=0)
    serving_size = Column(String, default="")
    quantity = Column(Float, default=1.0)
    logged_at = Column(DateTime, server_default=func.now())
