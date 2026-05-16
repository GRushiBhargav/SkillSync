from fastapi import FastAPI
from backend.app.api import upload
from backend.app.database import engine, Base

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(upload.router)

@app.get("/")
async def root():
    return {"message": "Hello World"}
