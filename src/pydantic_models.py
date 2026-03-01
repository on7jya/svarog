"""Pydantic models for Svarog."""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class ArchitecturalPlan(BaseModel):
    """Architectural plan model."""
    
    endpoints: List[str] = Field(default_factory=list)
    structure: str = "FastAPI-based microservice"
    dependencies: List[str] = Field(default_factory=list)


class TaskList(BaseModel):
    """Task list model."""
    
    tasks: List[Dict[str, Any]] = Field(default_factory=list)


class GeneratedFile(BaseModel):
    """Generated file model."""
    
    path: str
    content: str


class ReviewReport(BaseModel):
    """Review report model."""
    
    quality_score: int = Field(ge=1, le=10)
    issues_found: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)


class TestReport(BaseModel):
    """Test report model."""
    
    passed: int = 0
    failed: int = 0
    total: int = 0


class InfrastructureResult(BaseModel):
    """Infrastructure result model."""
    
    test_report: Optional[TestReport] = None
    success: bool = False
    image_name: Optional[str] = None
