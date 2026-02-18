"""
Page routes for serving HTML templates.

Handles the main webpage and any other static page routes.
"""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.config import get_settings


router = APIRouter(tags=["pages"])

# Initialize Jinja2 templates
templates = Jinja2Templates(directory="templates")


@router.get("/", response_class=HTMLResponse)
async def get_home_page(request: Request):
    """
    Serve the main medical centre homepage.
    
    This page includes:
    - Medical centre information and welcome message
    - List of departments (loaded dynamically)
    - Live chat widget for patient communication
    
    Args:
        request: The incoming HTTP request
        
    Returns:
        HTMLResponse: Rendered homepage template
    """
    settings = get_settings()
    
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "app_name": settings.app_name,
            "app_description": settings.app_description
        }
    )
