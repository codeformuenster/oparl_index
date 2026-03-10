from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.agenda_item_router import router as agenda_item_router
from backend.consultation_router import router as consultation_router
from backend.file_router import router as file_router
from backend.meeting_router import router as meeting_router
from backend.membership_router import router as membership_router
from backend.organization_router import router as organization_router
from backend.paper_router import router as paper_router
from backend.person_router import router as person_router

app = FastAPI(
    title="OParl Index API",
    description="API for indexing OParl data",
    version="0.1.0",
    docs_url="/docs",
)

STATIC_DIR = Path(__file__).parent / "static"

app.include_router(organization_router)
app.include_router(person_router)
app.include_router(membership_router)
app.include_router(meeting_router)
app.include_router(agenda_item_router)
app.include_router(paper_router)
app.include_router(consultation_router)
app.include_router(file_router)


@app.get("/", include_in_schema=False)
def frontend():
    return FileResponse(STATIC_DIR / "index.html")
