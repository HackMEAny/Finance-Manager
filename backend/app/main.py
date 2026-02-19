from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
import os

from app.database import init_db, async_session
from app.seed_categories import seed_categories
from app.routers import upload, transactions, categories, dashboard


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create tables and seed categories
    await init_db()
    async with async_session() as db:
        await seed_categories(db)
    yield


app = FastAPI(
    title="Harmonic Horizon — Expense Tracker",
    description="Self-hosted expense tracker with bank statement parsing",
    version="1.0.0",
    lifespan=lifespan,
)

# Register API routers
app.include_router(upload.router)
app.include_router(transactions.router)
app.include_router(categories.router)
app.include_router(dashboard.router)

# Serve frontend static files
static_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

    @app.get("/")
    async def serve_index():
        return FileResponse(os.path.join(static_dir, "index.html"))
else:
    # Dev mode: serve from frontend folder
    frontend_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "frontend")
    if os.path.exists(frontend_dir):
        app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

        @app.get("/")
        async def serve_index():
            return FileResponse(os.path.join(frontend_dir, "index.html"))


@app.get("/health")
async def health():
    return {"status": "ok"}
