from fastapi import FastAPI
from .api.analytics import router as analytics_router

app = FastAPI(
    title="Lead System - Core Service",
    description="Service for lead analytics and processing",
    version="1.0.0"
)

app.include_router(analytics_router, tags=["Analytics"])

@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "core"}
