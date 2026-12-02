
import logging

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.database import engine
from app.api.v1.router import api_router


logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "Intelligent Faculty Navigation "
        "and Facility Discovery Platform"
    )
)

app.include_router(api_router)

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


@app.get("/api/v1/ready")
def readiness_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "UP",
            "database": "Connected"
        }

    except SQLAlchemyError:
        logger.exception("Database connectivity check failed")

        return JSONResponse(
            status_code=503,
            content={
                "status": "DOWN",
                "database": "Unavailable"
            }
        )
