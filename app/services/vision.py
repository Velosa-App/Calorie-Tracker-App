from google import genai
from google.genai import types
from PIL import Image
import io
from app.config import GEMINI_API_KEY

client = genai.Client(api_key=GEMINI_API_KEY)

PROMPT = """Look at this food photo and identify what you see.
Respond in this exact format:
FOOD: <name of the food item>
RESTAURANT: <restaurant name if it's recognizable, otherwise leave blank>
CONFIDENCE: <high, medium, or low>

Only identify food. If there is no food in the image, respond with:
FOOD: none
RESTAURANT:
CONFIDENCE: high"""


async def identify_food(image_bytes: bytes) -> dict:
    image = Image.open(io.BytesIO(image_bytes))
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[PROMPT, image],
    )
    return _parse_response(response.text)


def _parse_response(text: str) -> dict:
    result = {"food": None, "restaurant": None, "confidence": None, "raw": text}
    for line in text.strip().splitlines():
        if line.startswith("FOOD:"):
            result["food"] = line.replace("FOOD:", "").strip()
        elif line.startswith("RESTAURANT:"):
            val = line.replace("RESTAURANT:", "").strip()
            result["restaurant"] = val if val else None
        elif line.startswith("CONFIDENCE:"):
            result["confidence"] = line.replace("CONFIDENCE:", "").strip()
    return result
