from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete
from datetime import date, datetime
from app.models.database import get_db
from app.models.food_log import FoodLog

router = APIRouter(prefix="/log", tags=["log"])


class LogEntry(BaseModel):
    food_name: str
    brand: str = ""
    restaurant: str = ""
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float
    serving_size: str = ""
    quantity: float = 1.0


class LogEntryResponse(LogEntry):
    id: int
    logged_at: datetime

    class Config:
        from_attributes = True


class DailyTotals(BaseModel):
    date: str
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float
    entries: int


@router.post("/add", response_model=LogEntryResponse)
async def add_food_log(entry: LogEntry, db: AsyncSession = Depends(get_db)):
    log = FoodLog(
        food_name=entry.food_name,
        brand=entry.brand,
        restaurant=entry.restaurant,
        calories=round(entry.calories * entry.quantity, 1),
        protein_g=round(entry.protein_g * entry.quantity, 1),
        carbs_g=round(entry.carbs_g * entry.quantity, 1),
        fat_g=round(entry.fat_g * entry.quantity, 1),
        serving_size=entry.serving_size,
        quantity=entry.quantity,
    )
    db.add(log)
    await db.commit()
    await db.refresh(log)
    return log


@router.get("/today", response_model=list[LogEntryResponse])
async def get_today_log(db: AsyncSession = Depends(get_db)):
    today = date.today()
    result = await db.execute(
        select(FoodLog).where(func.date(FoodLog.logged_at) == today)
    )
    return result.scalars().all()


@router.get("/today/totals", response_model=DailyTotals)
async def get_today_totals(db: AsyncSession = Depends(get_db)):
    today = date.today()
    result = await db.execute(
        select(FoodLog).where(func.date(FoodLog.logged_at) == today)
    )
    logs = result.scalars().all()
    return DailyTotals(
        date=str(today),
        calories=round(sum(l.calories for l in logs), 1),
        protein_g=round(sum(l.protein_g for l in logs), 1),
        carbs_g=round(sum(l.carbs_g for l in logs), 1),
        fat_g=round(sum(l.fat_g for l in logs), 1),
        entries=len(logs),
    )


@router.delete("/{log_id}")
async def delete_log_entry(log_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(FoodLog).where(FoodLog.id == log_id))
    log = result.scalar_one_or_none()
    if not log:
        raise HTTPException(status_code=404, detail="Log entry not found")
    await db.delete(log)
    await db.commit()
    return {"message": f"Entry {log_id} deleted"}
