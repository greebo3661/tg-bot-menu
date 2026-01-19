"""
FastAPI Backend для Sales Manager Web App
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncpg
import os
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database pool
db_pool = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Управление жизненным циклом приложения"""
    global db_pool
    
    # Startup
    db_url = os.getenv("DATABASE_URL", "postgresql://sales_bot:sales_bot_pass@postgres:5432/sales_bot_db")
    
    try:
        db_pool = await asyncpg.create_pool(
            db_url,
            min_size=5,
            max_size=20
        )
        logger.info("✅ Database pool created")
    except Exception as e:
        logger.error(f"❌ Failed to create DB pool: {e}")
        raise
    
    yield
    
    # Shutdown
    if db_pool:
        await db_pool.close()
        logger.info("🛑 Database pool closed")

app = FastAPI(
    title="Sales Manager API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency
async def get_db_pool():
    return db_pool

# Импорт роутов после определения get_db_pool
from routes import tasks, deals, stats

app.include_router(tasks.router, prefix="/api/tasks", tags=["tasks"])
app.include_router(deals.router, prefix="/api/deals", tags=["deals"])
app.include_router(stats.router, prefix="/api/stats", tags=["stats"])

@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "sales-api"}

@app.get("/")
async def root():
    return {
        "message": "Sales Manager API v1.0",
        "docs": "/docs",
        "health": "/api/health"
    }
