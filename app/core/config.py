"""
Application configuration settings
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    app_name: str = "IAEA Engineering Assistant"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # Database
    database_url: str = "sqlite:///./iaea_engineering_assistant.db"
    
    # OpenAI
    openai_api_key: Optional[str] = None
    
    # LangChain
    langchain_tracing_v2: bool = False
    langchain_api_key: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
