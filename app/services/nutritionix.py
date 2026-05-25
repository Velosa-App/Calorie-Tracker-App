import httpx
from app.config import CALORIE_NINJAS_API_KEY

CALORIE_NINJAS_URL = "https://api.calorieninjas.com/v1/nutrition"
OPEN_FOOD_FACTS_URL = "https://world.openfoodfacts.org/cgi/search.pl"


async def _search_calorie_ninjas(query: str) -> list:
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(
            CALORIE_NINJAS_URL,
            params={"query": query},
            headers={"X-Api-Key": CALORIE_NINJAS_API_KEY},
        )
        response.raise_for_status()
        return response.json().get("items", [])


async def _search_open_food_facts(query: str) -> list:
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(
            OPEN_FOOD_FACTS_URL,
            params={
                "search_terms": query,
                "search_simple": 1,
                "action": "process",
                "json": 1,
                "page_size": 5,
                "fields": "product_name,brands,nutriments,serving_size",
            },
        )
        response.raise_for_status()
        return response.json().get("products", [])


async def search_food(query: str, restaurant: str = None) -> dict:
    """Search CalorieNinjas first, fall back to Open Food Facts if unavailable."""
    full_query = f"{restaurant} {query}" if restaurant else query

    try:
        items = await _search_calorie_ninjas(full_query)
        if items:
            return {"source": "calorieninjas", "items": items}
    except Exception:
        pass

    products = await _search_open_food_facts(full_query)
    return {"source": "openfoodfacts", "items": products}
