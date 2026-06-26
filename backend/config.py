"""
Configuration Management for Multi-Specialist Customer Service System
"""

import os
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Application
    app_name: str = Field(default="Multi-Specialist Customer Service System")
    app_version: str = Field(default="1.0.0")
    debug: bool = Field(default=False)
    log_level: str = Field(default="INFO")
    api_v1_prefix: str = Field(default="/api/v1")
    cors_origins: List[str] = Field(default=["http://localhost:3000", "http://localhost:3001", "http://localhost:5173"])
    
    # AWS Configuration
    aws_access_key_id: str = Field(default="")
    aws_secret_access_key: str = Field(default="")
    aws_region: str = Field(default="us-east-1")
    aws_default_region: str = Field(default="us-east-1")
    bedrock_model_id: str = Field(default="amazon.nova-pro-v1:0")
    
    # Database
    postgres_host: str = Field(default="localhost")
    postgres_port: int = Field(default=5432)
    postgres_user: str = Field(default="customer_service_user")
    postgres_password: str = Field(default="password")
    postgres_db: str = Field(default="customer_service_db")
    database_url: Optional[str] = Field(default=None)
    
    # Redis
    redis_host: str = Field(default="localhost")
    redis_port: int = Field(default=6379)
    redis_password: str = Field(default="")
    redis_db: int = Field(default=0)
    redis_url: Optional[str] = Field(default=None)
    
    # Qdrant
    qdrant_host: str = Field(default="localhost")
    qdrant_port: int = Field(default=6333)
    qdrant_collection_name: str = Field(default="customer_service_knowledge")
    qdrant_api_key: str = Field(default="")
    
    # JWT Authentication
    jwt_secret_key: str = Field(default="your-super-secret-jwt-key-change-in-production")
    jwt_algorithm: str = Field(default="HS256")
    jwt_access_token_expire_minutes: int = Field(default=60)
    
    # Observability
    langfuse_secret_key: str = Field(default="")
    langfuse_public_key: str = Field(default="")
    langfuse_base_url: str = Field(default="https://us.cloud.langfuse.com")
    
    # Performance Targets (ms)
    router_decision_timeout_ms: int = Field(default=500)
    specialist_response_timeout_ms: int = Field(default=2000)
    supervisor_review_timeout_ms: int = Field(default=1000)
    total_response_timeout_ms: int = Field(default=4000)
    
    # WebSocket
    ws_heartbeat_interval: int = Field(default=30)
    ws_max_connections: int = Field(default=10000)
    
    @property
    def get_database_url(self) -> str:
        """Get database URL, constructing if not provided"""
        if self.database_url:
            return self.database_url
        return f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
    
    @property
    def get_redis_url(self) -> str:
        """Get Redis URL, constructing if not provided"""
        if self.redis_url:
            return self.redis_url
        if self.redis_password:
            return f"redis://:{self.redis_password}@{self.redis_host}:{self.redis_port}/{self.redis_db}"
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()


# Agent color palette
AGENT_COLORS = {
    "router": "#8B5CF6",      # Purple
    "account": "#3B82F6",     # Blue
    "transaction": "#10B981", # Emerald
    "fraud": "#EF4444",       # Red
    "investment": "#F59E0B",  # Amber
    "loan": "#14B8A6",        # Teal
    "insurance": "#6366F1",   # Indigo
    "technical": "#06B6D4",   # Cyan
    "billing": "#F97316",     # Orange
    "compliance": "#7C3AED",  # Violet
    "supervisor": "#1E40AF",  # Navy
    "sentiment": "#EC4899",   # Pink
}

# Agent metadata
AGENT_METADATA = {
    "router": {
        "name": "Router Agent",
        "role": "The Dispatcher",
        "color": AGENT_COLORS["router"],
        "avatar": "🎯",
    },
    "account": {
        "name": "Account Management Specialist",
        "role": "The Administrator",
        "color": AGENT_COLORS["account"],
        "avatar": "👤",
    },
    "transaction": {
        "name": "Transaction Specialist",
        "role": "The Banker",
        "color": AGENT_COLORS["transaction"],
        "avatar": "💰",
    },
    "fraud": {
        "name": "Fraud Prevention Specialist",
        "role": "The Security Officer",
        "color": AGENT_COLORS["fraud"],
        "avatar": "🛡️",
    },
    "investment": {
        "name": "Investment Advisor Specialist",
        "role": "The Financial Planner",
        "color": AGENT_COLORS["investment"],
        "avatar": "📈",
    },
    "loan": {
        "name": "Loan & Credit Specialist",
        "role": "The Loan Officer",
        "color": AGENT_COLORS["loan"],
        "avatar": "🏦",
    },
    "insurance": {
        "name": "Insurance Specialist",
        "role": "The Insurer",
        "color": AGENT_COLORS["insurance"],
        "avatar": "🔒",
    },
    "technical": {
        "name": "Technical Support Specialist",
        "role": "The IT Helper",
        "color": AGENT_COLORS["technical"],
        "avatar": "💻",
    },
    "billing": {
        "name": "Billing & Disputes Specialist",
        "role": "The Accountant",
        "color": AGENT_COLORS["billing"],
        "avatar": "📋",
    },
    "compliance": {
        "name": "Compliance & Regulatory Specialist",
        "role": "The Regulator",
        "color": AGENT_COLORS["compliance"],
        "avatar": "⚖️",
    },
    "supervisor": {
        "name": "Supervisor Agent",
        "role": "The Quality Manager",
        "color": AGENT_COLORS["supervisor"],
        "avatar": "👔",
    },
    "sentiment": {
        "name": "Sentiment Analysis Agent",
        "role": "The Empath",
        "color": AGENT_COLORS["sentiment"],
        "avatar": "💭",
    },
}
