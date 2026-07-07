from fastapi import FastAPI, Depends
from src.interfaces.api.routes.base import base_router
from src.interfaces.api.routes.data import data_router
from contextlib import asynccontextmanager
from src.helpers.settings import get_settings
from motor.motor_asyncio import AsyncIOMotorClient

@asynccontextmanager
async def lifespan(app: FastAPI) :
    settings = get_settings()

    app.state.mongo_client = AsyncIOMotorClient( settings.MONGO_URI )
    app.state.db = app.state.mongo_client[ settings.MONGO_DB_NAME ]
    print("MongoDB connected")

    yield

    app.state.mongo_client.close()
    print("MongoDB connection closed")


app = FastAPI(lifespan=lifespan)

app.include_router(base_router)
app.include_router(data_router)