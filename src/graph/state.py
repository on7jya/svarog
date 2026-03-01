"""State definition for LangGraph workflow."""

from typing import TypedDict, List, Dict, Any, Optional


class WorkflowState(TypedDict):
    """Complete state of the workflow."""
    
    # Input
    user_request: str
    openapi_spec: Optional[Dict[str, Any]]
    
    # Clarification phase
    clarification_questions: List[str]
    clarification_answers: Dict[str, str]
    
    # Architectural phase
    architectural_plan: Optional[Dict[str, Any]]  # Changed from ArchitecturalPlan to dict
    
    # Supervision phase
    tasks: List[Dict[str, Any]]
    
    # Coding phase
    generated_files: Dict[str, str]
    
    # Review phase
    review_report: Optional[Dict[str, Any]]  # Changed from ReviewReport to dict
    
    # Infrastructure phase
    test_results: Optional[Dict[str, Any]]  # Changed from TestReport to dict
    build_success: bool
    
    # Control flow
    review_attempts: int
    max_review_attempts: int
    
    human_approvals: Dict[str, bool]
    
    # Metrics
    metrics: Dict[str, Any]
    
    # Error handling
    error: Optional[str]


def create_initial_state(user_request: str) -> WorkflowState:
    """Create initial workflow state."""
    return {
        "user_request": user_request,
        "openapi_spec": None,
        "clarification_questions": [],
        "clarification_answers": {},
        "architectural_plan": None,
        "tasks": [],
        "generated_files": {},
        "review_report": None,
        "test_results": None,
        "build_success": False,
        "review_attempts": 0,
        "max_review_attempts": 3,
        "human_approvals": {},
        "metrics": {
            "total_tokens": 0,
            "llm_calls": 0,
            "start_time": None,
            "end_time": None
        },
        "error": None
    }
