from fastapi import FastAPI, Depends
from database import create_db_and_tables
from organization_router import router as organization_router

app = FastAPI(
    title="OParl Index API",
    description="API for indexing OParl data",
    version="0.1.0",
    docs_url="/",
)

# @app.on_event("startup")
# def on_startup():
#     """Initialize database tables on startup"""
#     create_db_and_tables()

app.include_router(organization_router)
