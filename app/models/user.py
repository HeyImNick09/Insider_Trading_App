"""
User model with role-based access control
"""
from enum import Enum
from typing import Optional, List
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Table
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.base_class import Base


class UserRole(str, Enum):
    """User role enum for role-based access control"""
    ADMIN = "admin"
    PREMIUM = "premium"
    STANDARD = "standard"
    BASIC = "basic"
    GUEST = "guest"


class Permission(str, Enum):
    """Permission enum for fine-grained access control"""
    # Data access permissions
    READ_PUBLIC_DATA = "read_public_data"
    READ_PREMIUM_DATA = "read_premium_data"
    READ_SENSITIVE_DATA = "read_sensitive_data"
    
    # Model permissions
    TRAIN_MODELS = "train_models"
    USE_MODELS = "use_models"
    MANAGE_MODELS = "manage_models"
    
    # User management permissions
    MANAGE_USERS = "manage_users"
    MANAGE_ROLES = "manage_roles"
    
    # System permissions
    VIEW_METRICS = "view_metrics"
    MANAGE_SYSTEM = "manage_system"
    
    # API permissions
    USE_API = "use_api"
    MANAGE_API_KEYS = "manage_api_keys"


# Role-permission association table
role_permissions = Table(
    "role_permissions",
    Base.metadata,
    Column("role", String, primary_key=True),
    Column("permission", String, primary_key=True),
)


# Default role permissions mapping
DEFAULT_ROLE_PERMISSIONS = {
    UserRole.ADMIN: [
        Permission.READ_PUBLIC_DATA,
        Permission.READ_PREMIUM_DATA,
        Permission.READ_SENSITIVE_DATA,
        Permission.TRAIN_MODELS,
        Permission.USE_MODELS,
        Permission.MANAGE_MODELS,
        Permission.MANAGE_USERS,
        Permission.MANAGE_ROLES,
        Permission.VIEW_METRICS,
        Permission.MANAGE_SYSTEM,
        Permission.USE_API,
        Permission.MANAGE_API_KEYS,
    ],
    UserRole.PREMIUM: [
        Permission.READ_PUBLIC_DATA,
        Permission.READ_PREMIUM_DATA,
        Permission.TRAIN_MODELS,
        Permission.USE_MODELS,
        Permission.VIEW_METRICS,
        Permission.USE_API,
    ],
    UserRole.STANDARD: [
        Permission.READ_PUBLIC_DATA,
        Permission.USE_MODELS,
        Permission.USE_API,
    ],
    UserRole.BASIC: [
        Permission.READ_PUBLIC_DATA,
    ],
    UserRole.GUEST: [
        Permission.READ_PUBLIC_DATA,
    ],
}


class User(Base):
    """User model with role-based access control"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, index=True)
    role = Column(String, default=UserRole.BASIC)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    
    # API key for programmatic access
    api_key = Column(String, unique=True, index=True, nullable=True)
    api_key_expires_at = Column(DateTime, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    api_usage = relationship("APIUsage", back_populates="user")
    notifications = relationship("Notification", back_populates="user")
    broker_connections = relationship("BrokerConnection", back_populates="user")
    trading_accounts = relationship("TradingAccount", back_populates="user")
    positions = relationship("Position", back_populates="user")
    orders = relationship("Order", back_populates="user")
    
    def has_permission(self, permission: Permission) -> bool:
        """Check if user has a specific permission based on their role"""
        if self.is_superuser:
            return True
            
        if not self.is_active:
            return False
            
        if self.role not in UserRole.__members__.values():
            return False
            
        return permission in DEFAULT_ROLE_PERMISSIONS.get(self.role, [])
        
    def has_role(self, role: UserRole) -> bool:
        """Check if user has a specific role"""
        if self.is_superuser:
            return True
            
        return self.role == role
        
    def has_api_access(self) -> bool:
        """Check if user has API access"""
        if not self.api_key or not self.api_key_expires_at:
            return False
            
        return self.api_key_expires_at > datetime.utcnow()


class APIUsage(Base):
    """API usage tracking for rate limiting and billing"""
    __tablename__ = "api_usage"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    endpoint = Column(String, nullable=False)
    method = Column(String, nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    response_time_ms = Column(Integer)
    status_code = Column(Integer)
    
    # Relationships
    user = relationship("User", back_populates="api_usage")
