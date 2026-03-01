"""Coder agent for Svarog."""

from typing import Dict, Any


class CoderAgent:
    """Coder agent that generates code for tasks."""
    
    def __init__(self):
        self.name = "Coder"
    
    async def generate_code(
        self,
        task: Dict[str, Any],
        architectural_plan: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate code for a single task."""
        code = f"""# Auto-generated endpoint
from fastapi import APIRouter

router = APIRouter()

@router.get("{task.get('name', '/endpoint')}")
async def endpoint():
    return {{"status": "ok"}}
"""
        
        return {
            "code": code,
            "metrics": {"llm_calls": 1, "tokens": 300}
        }
