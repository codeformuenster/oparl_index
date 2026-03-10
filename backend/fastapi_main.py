from fastapi import FastAPI

from backend.organization_router import router as organization_router

app = FastAPI(
    title="OParl Index API",
    description="API for indexing OParl data",
    version="0.1.0",
    docs_url="/",
)

app.include_router(organization_router)
