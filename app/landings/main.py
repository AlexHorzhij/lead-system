from fastapi import FastAPI
from .api.leads import router as leads_router

app = FastAPI(
    title="Lead System - Landings Service",
    description="Service for receiving leads from landings",
    version="1.0.0"
)

app.include_router(leads_router, tags=["Leads"])

@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "landings"}
