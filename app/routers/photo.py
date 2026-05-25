from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from app.services.vision import identify_food
from app.services.nutritionix import search_food
from app.routers.nutrition import _parse_calorie_ninjas, _parse_open_food_facts, NutritionSummary

router = APIRouter(prefix="/photo", tags=["photo"])


class PhotoResult(BaseModel):
    identified_food: str
    restaurant: str | None
    confidence: str
    nutrition: list[NutritionSummary]


@router.post("/analyze", response_model=PhotoResult)
async def analyze_photo(file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    image_bytes = await file.read()

    try:
        identified = await identify_food(image_bytes)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Vision error: {str(e)}")

    food_name = identified.get("food")
    if not food_name or food_name.lower() == "none":
        raise HTTPException(status_code=422, detail="No food detected in image")

    restaurant = identified.get("restaurant")

    try:
        data = await search_food(food_name, restaurant)
        if data["source"] == "calorieninjas":
            nutrition = _parse_calorie_ninjas(data["items"])
        else:
            nutrition = _parse_open_food_facts(data["items"])
    except Exception:
        nutrition = []

    return PhotoResult(
        identified_food=food_name,
        restaurant=restaurant,
        confidence=identified.get("confidence", "unknown"),
        nutrition=nutrition,
    )
