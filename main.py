from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.routers import nutrition, photo, log
from app.models.database import init_db

app = FastAPI(title="Calorie Tracker API", version="0.1.0")

app.mount("/static", StaticFiles(directory="static"), name="static")
app.include_router(nutrition.router)
app.include_router(photo.router)
app.include_router(log.router)


@app.on_event("startup")
async def startup():
    await init_db()


@app.get("/")
async def root():
    return FileResponse("static/index.html")
