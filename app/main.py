"""
Medical Centre AI Agent - FastAPI Application

This is the main entry point for the medical centre web application.
The application provides:
- A public-facing website with medical centre information
- Department listings
- Real-time chat with an AI receptionist (via n8n integration)

Author: Medical Centre AI Agent
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.routers import pages, departments, chat


# Initialize FastAPI application
settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="AI-powered medical centre receptionist system",
    version="1.0.0",
    docs_url="/docs" if settings.environment == "development" else None,
    redoc_url="/redoc" if settings.environment == "development" else None,
)


# Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")


# Include routers
app.include_router(pages.router)
app.include_router(departments.router)
app.include_router(chat.router)


# Health check endpoint
@app.get("/health", tags=["health"])
async def health_check():
    """
    Health check endpoint for monitoring.
    
    Returns:
        dict: Status information
    """
    return {
        "status": "healthy",
        "app_name": settings.app_name,
        "version": "1.0.0"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.environment == "development"
    )
