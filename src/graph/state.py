"""State definition for LangGraph workflow."""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

from src.pydantic_models import (
    ArchitecturalPlan,
    TaskList,
    GeneratedFile,
    ReviewReport,
    TestReport,
    InfrastructureResult,
)


class WorkflowState(BaseModel):
    """Complete state of the workflow."""
    
    # Input
    user_request: str = Field(description="Original user request")
    openapi_spec: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Optional OpenAPI specification"
    )
    
    # Clarification phase
    clarification_questions: List[str] = Field(
        default_factory=list,
        description="Questions for user clarification"
    )
    clarification_answers: Dict[str, str] = Field(
        default_factory=dict,
        description="User answers to clarification questions"
    )
    
    # Architectural phase
    architectural_plan: Optional[ArchitecturalPlan] = Field(
        default=None,
        description="Complete architectural plan"
    )
    
    # Supervision phase
    tasks: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Tasks for parallel execution"
    )
    
    # Coding phase
    generated_files: Dict[str, str] = Field(
        default_factory=dict,
        description="Generated file contents"
    )
    
    # Review phase
    review_report: Optional[ReviewReport] = Field(
        default=None,
        description="Code review report"
    )
    
    # Infrastructure phase
    test_results: Optional[TestReport] = Field(
        default=None,
        description="Test execution results"
    )
    build_success: bool = Field(
        default=False,
        description="Whether Docker build succeeded"
    )
    
    # Control flow
    review_attempts: int = Field(default=0, description="Number of review attempts")
    max_review_attempts: int = Field(default=3, description="Maximum review attempts")
    
    human_approvals: Dict[str, bool] = Field(
        default_factory=dict,
        description="Human approval flags"
    )
    
    # Metrics
    metrics: Dict[str, Any] = Field(
        default_factory=dict,
        description="Metrics collected during workflow"
    )
    
    # Error handling
    error: Optional[str] = Field(default=None, description="Error message if any")
    
    class Config:
        arbitrary_types_allowed = True


def create_initial_state(user_request: str) -> WorkflowState:
    """Create initial workflow state."""
    return WorkflowState(
        user_request=user_request,
        metrics={
            "total_tokens": 0,
            "llm_calls": 0,
            "start_time": None,
            "end_time": None
        }
    )
