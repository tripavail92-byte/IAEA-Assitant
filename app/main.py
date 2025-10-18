"""
Main FastAPI application for IAEA Engineering Assistant
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

from app.api import equipment, standards, validation
from app.core.config import settings
from app.core.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    load_dotenv()
    init_db()
    yield
    # Shutdown
    pass


app = FastAPI(
    title="IAEA Engineering Assistant",
    description="Intelligent Engineering Assistant for Nuclear Engineering & Compliance",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(equipment.router, prefix="/api/v1/equipment", tags=["equipment"])
app.include_router(standards.router, prefix="/api/v1/standards", tags=["standards"])
app.include_router(validation.router, prefix="/api/v1/validation", tags=["validation"])


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "IAEA Engineering Assistant API",
        "version": "1.0.0",
        "status": "operational"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
