"""FastAPI application entry point."""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.routes.auth import router as auth_router
from app.routes.workorders import router as wo_router
from app.routes.providers import router as provider_router
from app.routes.admin import router as admin_router
from app.routes.sla_rules import router as sla_router
from app.routes.notifications import router as notif_router
from app.database import engine, Base, async_session
from app.models.user import User, UserRole
from app.models.sla_rule import SLARule
from app.models.workorder import Priority, WorkOrder, WorkOrderStatus
from app.auth import hash_password
from app.services.sla_checker import check_sla_overdue

scheduler = AsyncIOScheduler()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Insert demo data if missing
    async with async_session() as session:
        admin_exists = await session.execute(select(User).where(User.username == "admin"))
        if not admin_exists.scalar_one_or_none():
            session.add(
                User(
                    username="admin",
                    password_hash=hash_password("admin123"),
                    role=UserRole.ADMIN,
                    phone="13800000000",
                    email="admin@example.com",
                )
            )
        # Demo engineer
        eng_exists = await session.execute(select(User).where(User.username == "engineer1"))
        if not eng_exists.scalar_one_or_none():
            session.add(
                User(
                    username="engineer1",
                    password_hash=hash_password("pass123"),
                    role=UserRole.ENGINEER,
                    phone="13800000001",
                    email="engineer@example.com",
                )
            )
        # Demo customer
        cust_exists = await session.execute(select(User).where(User.username == "customer1"))
        if not cust_exists.scalar_one_or_none():
            session.add(
                User(
                    username="customer1",
                    password_hash=hash_password("pass123"),
                    role=UserRole.CUSTOMER,
                    phone="13800000002",
                    email="customer@example.com",
                )
            )

        sla_exists = await session.execute(select(SLARule))
        if sla_exists.scalar_one_or_none() is None:
            session.add(
                SLARule(category=None, priority=Priority.NORMAL, response_minutes=30, resolution_minutes=240)
            )
            session.add(
                SLARule(category=None, priority=Priority.URGENT, response_minutes=15, resolution_minutes=120)
            )
            session.add(
                SLARule(category=None, priority=Priority.HIGH, response_minutes=20, resolution_minutes=180)
            )
            session.add(
                SLARule(category=None, priority=Priority.LOW, response_minutes=60, resolution_minutes=480)
            )
        await session.commit()

    # Start SLA scheduler (check every 5 minutes)
    scheduler.add_job(check_sla_overdue, "interval", minutes=5)
    scheduler.start()

    yield

    # Shutdown
    scheduler.shutdown()


app = FastAPI(
    title="智联售后工单管理系统",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(auth_router, prefix="/api/v1")
app.include_router(wo_router, prefix="/api/v1")
app.include_router(provider_router, prefix="/api/v1")
app.include_router(admin_router, prefix="/api/v1")
app.include_router(sla_router, prefix="/api/v1")
app.include_router(notif_router, prefix="/api/v1")


@app.get("/api/v1/health")
async def health_check():
    return {"status": "ok", "version": "1.0.0"}