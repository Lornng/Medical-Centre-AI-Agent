"""
Configuration module for the Medical Centre AI Agent application.

Loads environment variables and provides application settings.
"""

from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # n8n Webhook URL for AI agent communication
    n8n_webhook_url: str = "https://your-n8n-instance.com/webhook/medical-chat"
    
    # Environment mode
    environment: str = "development"
    
    # Application settings
    app_name: str = "Sunrise Medical Centre"
    app_description: str = "Your trusted healthcare partner"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached application settings.
    
    Returns:
        Settings: Application configuration object
    """
    return Settings()
