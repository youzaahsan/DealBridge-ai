from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError

from app.core.config import settings
from app.core.logging import setup_logging, logger
from app.core.exceptions import DealBridgeException, RateLimitException
from app.database.connection import SessionLocal, engine, Base
from app.database.models import *  # Ensure all models are registered
from app.services.product_service import seed_categories_if_empty, seed_demo_products_if_empty

# API Routers
from app.api.routes_auth import router as auth_router
from app.api.routes_users import router as users_router
from app.api.routes_products import router as products_router
from app.api.routes_requests import router as requests_router
from app.api.routes_offers import router as offers_router
from app.api.routes_deals import router as deals_router
from app.api.routes_orders import router as orders_router
from app.api.routes_payments import router as payments_router
from app.api.routes_delivery import router as delivery_router
from app.api.routes_reviews import router as reviews_router
from app.api.routes_disputes import router as disputes_router
from app.api.routes_notifications import router as notifications_router
from app.api.routes_ai import router as ai_router
from app.api.routes_admin import router as admin_router
from app.api.routes_web import router as web_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: setup logging, create tables if sqlite / migrations, seed categories
    setup_logging()
    logger.info("Initializing DealBridge AI platform...")
    # For development/testing convenience, ensure tables exist
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_categories_if_empty(db)
        logger.info("Marketplace categories checked and seeded.")
        seed_demo_products_if_empty(db)
        logger.info("Demo marketplace products checked and seeded.")
    finally:
        db.close()
    yield
    logger.info("DealBridge AI platform shutting down.")

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="AI-Powered Smart E-Commerce Product Deal Marketplace API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Static Files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Custom Exception Handlers
@app.exception_handler(RateLimitException)
async def rate_limit_handler(request: Request, exc: RateLimitException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "retry_after": exc.retry_after},
        headers={"Retry-After": str(exc.retry_after)}
    )

@app.exception_handler(DealBridgeException)
async def domain_exception_handler(request: Request, exc: DealBridgeException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
        headers=exc.headers or {}
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": "Request validation failed.", "errors": exc.errors()}
    )

@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    logger.error("Unhandled server exception: %s", str(exc), exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An internal server error occurred. Please contact support."}
    )

# Include API Routers under /api/v1
api_v1 = FastAPI(title="DealBridge API v1")
api_v1.include_router(auth_router)
api_v1.include_router(users_router)
api_v1.include_router(products_router)
api_v1.include_router(requests_router)
api_v1.include_router(offers_router)
api_v1.include_router(deals_router)
api_v1.include_router(orders_router)
api_v1.include_router(payments_router)
api_v1.include_router(delivery_router)
api_v1.include_router(reviews_router)
api_v1.include_router(disputes_router)
api_v1.include_router(notifications_router)
api_v1.include_router(ai_router)
api_v1.include_router(admin_router)

app.mount("/api/v1", api_v1)
# Also include direct routers for standard path access
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(products_router)
app.include_router(requests_router)
app.include_router(offers_router)
app.include_router(deals_router)
app.include_router(orders_router)
app.include_router(payments_router)
app.include_router(delivery_router)
app.include_router(reviews_router)
app.include_router(disputes_router)
app.include_router(notifications_router)
app.include_router(ai_router)
app.include_router(admin_router)

# Include Frontend Web SSR Routes
app.include_router(web_router)
