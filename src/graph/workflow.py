"""LangGraph workflow definition for Svarog."""

from langgraph.graph import StateGraph, END
from typing import Literal, Dict, Any
import os
import sys

# Add src to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.graph.state import WorkflowState, create_initial_state
from src.agents.architect import ArchitectAgent
from src.agents.supervisor import SupervisorAgent
from src.agents.coder import CoderAgent
from src.agents.reviewer import ReviewerAgent
from src.agents.infrastructure import InfrastructureAgent
from src.tools.mcp_client import MCPClient


# Create nodes
def create_nodes(graph: StateGraph):
    """Create all workflow nodes."""
    
    # Architect node
    async def architect_node(state: WorkflowState) -> dict:
        """Analyze request and create architectural plan."""
        agent = ArchitectAgent()
        
        result = await agent.plan(
            user_request=state.user_request,
            openapi_spec=state.openapi_spec
        )
        
        # Update state with architect results
        updates = {
            "clarification_questions": result.get("questions", []),
            "architectural_plan": result.get("plan")
        }
        
        # Track tokens
        if "metrics" in result:
            updates["metrics"] = state.metrics.copy()
            updates["metrics"].update(result["metrics"])
        
        return updates
    
    # Human clarification node (interrupt)
    def human_clarification_node(state: WorkflowState) -> dict:
        """
        Human-in-the-loop clarification step (HITL1).

        Asks user for additional information if architect has questions.
        """
        if not state.clarification_questions:
            return {}
        
        print("\n" + "="*60)
        print("CLARIFICATION NEEDED")
        print("="*60)
        
        answers = {}
        for question in state.clarification_questions:
            answer = input(f"Q: {question}\nA: ").strip()
            answers[question] = answer
        
        return {"clarification_answers": answers}
    
    # Architecture approval node (interrupt)
    def architecture_approval_node(state: WorkflowState) -> dict:
        """
        Human-in-the-loop architecture approval (HITL2).
        
        Shows architectural plan and waits for user confirmation.
        """
        if not state.architectural_plan:
            return {"human_approvals": {"architecture_approved": True}}
        
        # Skip approval if not required (default: True)
        # Note: config is not in state, so we always require approval for now
        print("\n" + "="*60)
        print("ARCHITECTURE PLAN")
        print("="*60)
        print(state.architectural_plan)
        
        approved = input("\nApprove architecture? (y/n): ").strip().lower() == "y"
        
        return {"human_approvals": {"architecture_approved": approved}}
    
    # Supervisor node
    async def supervisor_node(state: WorkflowState) -> dict:
        """Create task breakdown from architectural plan."""
        agent = SupervisorAgent()
        
        # Convert ArchitecturalPlan to dict if needed
        plan_dict = state.architectural_plan
        if hasattr(plan_dict, "model_dump"):
            plan_dict = plan_dict.model_dump()
        
        result = await agent.create_tasks(
            architectural_plan=plan_dict
        )
        
        return {
            "tasks": result.get("tasks", []),
            "metrics": result.get("metrics", {})
        }
    
    # Parallel coders node
    async def parallel_coders_node(state: WorkflowState) -> dict:
        """Generate code for each task in parallel."""
        generated_files = {}
        
        for task in state.tasks:
            agent = CoderAgent()
            
            result = await agent.generate_code(
                task=task,
                architectural_plan=state.architectural_plan
            )
            
            file_path = task.get("file_path", f"generated_{task['name']}.py")
            generated_files[file_path] = result.get("code", "")
        
        return {
            "generated_files": generated_files,
            "metrics": result.get("metrics", {})
        }
    
    # Reviewer node
    async def reviewer_node(state: WorkflowState) -> dict:
        """Review generated code."""
        agent = ReviewerAgent()
        
        result = await agent.review(
            files=state.generated_files,
            architectural_plan=state.architectural_plan
        )
        
        return {
            "review_report": result.get("report"),
            "metrics": result.get("metrics", {})
        }
    
    # Infrastructure node
    async def infrastructure_node(state: WorkflowState) -> dict:
        """Run tests and build Docker image."""
        agent = InfrastructureAgent()
        
        result = await agent.run_infrastructure(
            files=state.generated_files,
            review_report=state.review_report
        )
        
        return {
            "test_results": result.get("test_report"),
            "build_success": result.get("success", False),
            "metrics": result.get("metrics", {})
        }
    
    # Deployment approval node (interrupt)
    def deployment_approval_node(state: WorkflowState) -> dict:
        """
        Human-in-the-loop deployment approval (HITL3).
        
        Confirms before final deployment.
        """
        if not state.build_success:
            return {"human_approvals": {"deployment_approved": False}}
        
        # Skip approval if not required (default: True)
        # Note: config is not in state, so we always require approval for now
        print("\n" + "="*60)
        print("DEPLOYMENT READY")
        print("="*60)
        
        approved = input("\nDeploy microservice? (y/n): ").strip().lower() == "y"
        
        return {"human_approvals": {"deployment_approved": approved}}
    
    # Finalizer node
    def finalizer_node(state: WorkflowState) -> dict:
        """Generate final response."""
        result = {
            "status": "completed" if not state.error else "failed"
        }
        
        if state.architectural_plan:
            result["architectural_plan"] = state.architectural_plan
        
        if state.generated_files:
            result["generated_files_count"] = len(state.generated_files)
        
        if state.review_report:
            result["review_report"] = state.review_report
        
        if state.test_results:
            result["test_results"] = state.test_results
        
        if state.metrics:
            result["metrics"] = state.metrics
        
        return result
    
    # Add all nodes to graph
    graph.add_node("architect", architect_node)
    graph.add_node("human_clarification", human_clarification_node)
    graph.add_node("architecture_approval", architecture_approval_node)
    graph.add_node("supervisor", supervisor_node)
    graph.add_node("parallel_coders", parallel_coders_node)
    graph.add_node("reviewer", reviewer_node)
    graph.add_node("infrastructure", infrastructure_node)
    graph.add_node("deployment_approval", deployment_approval_node)
    graph.add_node("finalizer", finalizer_node)


def create_edges(graph: StateGraph):
    """Create all workflow edges."""
    
    # Define edges
    graph.add_edge("__start__", "architect")
    
    # Conditional edges for routing
    graph.add_conditional_edges(
        "architect",
        lambda state: (
            "human_clarification" if state.clarification_questions
            else "architecture_approval"
        )
    )
    
    graph.add_conditional_edges(
        "human_clarification",
        lambda state: (
            "architecture_approval" if state.clarification_answers
            else "__end__"
        )
    )
    
    graph.add_conditional_edges(
        "architecture_approval",
        lambda state: (
            "supervisor" if state.human_approvals.get("architecture_approved")
            else "__end__"
        )
    )
    
    graph.add_conditional_edges(
        "supervisor",
        lambda state: (
            "parallel_coders" if state.tasks
            else "__end__"
        )
    )
    
    graph.add_conditional_edges(
        "parallel_coders",
        lambda state: (
            "reviewer" if state.generated_files
            else "__end__"
        )
    )
    
    graph.add_conditional_edges(
        "reviewer",
        lambda state: (
            "infrastructure" if state.review_report
            else "__end__"
        )
    )
    
    graph.add_conditional_edges(
        "infrastructure",
        lambda state: (
            "deployment_approval" if state.build_success
            else "__end__"
        )
    )
    
    graph.add_conditional_edges(
        "deployment_approval",
        lambda state: (
            "finalizer" if state.human_approvals.get("deployment_approved")
            else "__end__"
        )
    )
    
    graph.add_edge("finalizer", END)


def create_workflow(config=None):
    """Create and compile the workflow."""
    from langgraph.checkpoint.base import BaseCheckpointSaver
    from src.config import Config
    
    # Use provided config or load default
    if config is None:
        config = Config()
    
    # Create graph with state
    workflow = StateGraph(WorkflowState)
    
    # Add nodes and edges
    create_nodes(workflow)
    create_edges(workflow)
    
    # Add checkpointer for persistence
    workflow.checkpointer = BaseCheckpointSaver()
    
    # Compile and return
    return workflow.compile()


# Example usage
if __name__ == "__main__":
    import asyncio
    
    async def test_workflow():
        workflow = create_workflow()
        
        # Test with a sample request
        test_request = "Create a simple API for managing tasks"
        
        print(f"Testing workflow with request: {test_request}\n")
        
        config = {"configurable": {"thread_id": "test-1"}}
        
        async for chunk in workflow.astream(
            {"user_request": test_request},
            config=config
        ):
            print(chunk)
    
    asyncio.run(test_workflow())
