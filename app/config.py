from dotenv import load_dotenv
import os

load_dotenv()

USDA_API_KEY = os.getenv("USDA_API_KEY")
CALORIE_NINJAS_API_KEY = os.getenv("CALORIE_NINJAS_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
