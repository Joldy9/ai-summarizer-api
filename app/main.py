from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import logging
import time
from app.routes import analyze_router, history_router, health_router
from app.database import engine, Base
from app.ml_service import ml_service

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Summarizer API", version="1.0.0")

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    logger.info(f"{request.method} {request.url.path} - Status: {response.status_code} - Time: {process_time:.3f}s")
    return response

app.include_router(analyze_router, tags=["Analysis"])
app.include_router(history_router, tags=["History"])
app.include_router(health_router, tags=["Health"])

@app.on_event("startup")
async def startup_event():
    logger.info("Service started successfully")
    logger.info(f"Model: {ml_service.model_name}")

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception: {str(exc)}")
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})
