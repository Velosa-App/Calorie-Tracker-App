from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.nutritionix import search_food
import re

router = APIRouter(prefix="/nutrition", tags=["nutrition"])


class FoodQuery(BaseModel):
    query: str
    restaurant: str = None


class NutritionSummary(BaseModel):
    food_name: str
    brand: str
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float
    serving_size: str


def _clean(val) -> float:
    try:
        return round(float(val), 1)
    except (TypeError, ValueError):
        return 0.0


def _parse_calorie_ninjas(items: list) -> list[NutritionSummary]:
    results = []
    for item in items:
        results.append(NutritionSummary(
            food_name=item.get("name", ""),
            brand="",
            calories=_clean(item.get("calories")),
            protein_g=_clean(item.get("protein_g")),
            carbs_g=_clean(item.get("carbohydrates_total_g")),
            fat_g=_clean(item.get("fat_total_g")),
            serving_size=f"{item.get('serving_size_g', '')}g",
        ))
    return results


def _parse_open_food_facts(products: list) -> list[NutritionSummary]:
    results = []
    for product in products:
        n = product.get("nutriments", {})
        brand = re.sub(r"[\[\]]", "", product.get("brands", "")).strip()
        results.append(NutritionSummary(
            food_name=product.get("product_name", "Unknown"),
            brand=brand,
            calories=_clean(n.get("energy-kcal_serving", n.get("energy-kcal_100g", 0))),
            protein_g=_clean(n.get("proteins_serving", n.get("proteins_100g", 0))),
            carbs_g=_clean(n.get("carbohydrates_serving", n.get("carbohydrates_100g", 0))),
            fat_g=_clean(n.get("fat_serving", n.get("fat_100g", 0))),
            serving_size=product.get("serving_size", ""),
        ))
    return results


@router.post("/search", response_model=list[NutritionSummary])
async def search_nutrition(body: FoodQuery):
    try:
        data = await search_food(body.query, body.restaurant)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Food search error: {str(e)}")

    if data["source"] == "calorieninjas":
        return _parse_calorie_ninjas(data["items"])
    return _parse_open_food_facts(data["items"])
