
from fastapi import FastAPI

app = FastAPI(
    title="Navig8 EFac API",
    description="Intelligent Faculty Navigation and Facility Discovery Platform",
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "project": "Navig8 EFac",
        "team": "FirstTeam",
        "message": "Welcome to Navig8 EFac API"
    }

@app.get("/api/v1/health")
def health_check():
    return {
        "status": "UP",
        "service": "Navig8 EFac Backend"
    }