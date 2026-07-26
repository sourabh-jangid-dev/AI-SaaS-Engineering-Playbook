from fastapi import FastAPI
import time
from datetime import datetime

app = FastAPI(
    title="AI SaaS Starter Application",
    version="0.1.0",
    description="Production-ready API skeleton"
)

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "0.1.0"
    }

@app.get("/")
async def root():
    return {"message": "AI SaaS Starter API is running"}
