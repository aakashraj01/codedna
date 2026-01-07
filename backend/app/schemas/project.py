"""
Pydantic schemas for Project API
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
from uuid import UUID

from app.models.project import ProjectStatus


class ProjectCreate(BaseModel):
    """Schema for creating a project"""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    target_service_name: str = Field(..., min_length=1, max_length=255)
    target_service_url: str = Field(..., min_length=1, max_length=500)
    optimization_config: Optional[Dict[str, Any]] = Field(default_factory=dict)


class ProjectUpdate(BaseModel):
    """Schema for updating a project"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    target_service_url: Optional[str] = None
    optimization_config: Optional[Dict[str, Any]] = None
    status: Optional[ProjectStatus] = None


class ProjectResponse(BaseModel):
    """Schema for project response"""
    id: UUID
    name: str
    description: Optional[str]
    target_service_name: str
    target_service_url: str
    optimization_config: Dict[str, Any]
    current_configuration_id: Optional[UUID]
    best_configuration_id: Optional[UUID]
    status: ProjectStatus
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ProjectListResponse(BaseModel):
    """Schema for project list response"""
    projects: list[ProjectResponse]
    total: int
    skip: int
    limit: int

