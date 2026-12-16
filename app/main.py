from fastapi import FastAPI

from .routes import router

app = FastAPI(
    title="Employee Management API",
    description="CRUD REST API for managing employees.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)
app.include_router(router)
