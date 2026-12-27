from dotenv import load_dotenv
load_dotenv()  # Load environment variables from .env file

from app.core.config import settings

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from contextlib import asynccontextmanager

from app.api.routes.documents import router as documents_router
from app.api.routes.chat import router as chat_router
from app.api.routes.conversation import router as convo_router
from app.db.database import engine, Base
from app.db import models

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    yield


app = FastAPI(lifespan = lifespan)

app.include_router(documents_router, prefix="/document") 
app.include_router(chat_router, prefix="/chat")
app.include_router(convo_router, prefix="/conversation")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    return {"status": "ok"}