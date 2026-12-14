from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI

from app.database import Base, engine
from app.routes import router

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Document Intelligence API", lifespan=lifespan)
app.include_router(router, prefix="/api/v1")


@app.get("/health")
def health_check():
    return {"status": "ok"}
