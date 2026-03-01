#!/usr/bin/env python3
"""Main entry point for Svarog service."""

import argparse
import asyncio
import os
import sys

# Add src to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.graph.workflow import create_workflow
from src.config import load_config


async def run_service(user_request: str, config_path: str = None):
    """Run the Svarog service with given request."""
    from src.graph.workflow import create_workflow
    
    config = load_config(config_path)
    
    workflow = create_workflow(config)
    app = workflow
    
    final_state = await app.ainvoke({
        "user_request": user_request,
        "metrics": {
            "total_tokens": 0,
            "llm_calls": 0,
            "start_time": None,
            "end_time": None
        }
    })
    
    return final_state


async def interactive_mode(config_path: str = None):
    """Run Svarog in interactive mode."""
    config = load_config(config_path)
    
    workflow = create_workflow(config)
    app = workflow
    
    print("Svarog Interactive Mode")
    print("=" * 50)
    print("Enter your request (or 'quit' to exit)")
    print()
    
    while True:
        try:
            user_input = input(">> ").strip()
            
            if user_input.lower() in ("quit", "exit", "q"):
                print("Goodbye!")
                break
            
            if not user_input:
                continue
            
            print()
            result = await run_service(user_input, config_path)
            
            if "error" in result and result["error"]:
                print(f"Error: {result['error']}")
            else:
                print()
                print("=== Result ===")
                if result.get("architectural_plan"):
                    print(f"Architecture: {result['architectural_plan']}")
                if result.get("generated_files"):
                    print(f"Files generated: {len(result['generated_files'])}")
                if result.get("test_results"):
                    print(f"Tests: {result['test_results']}")
            
            print()
            
        except KeyboardInterrupt:
            print("\nInterrupted")
            break
        except EOFError:
            break


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Svarog - Multi-Agent System for Microservice Generation"
    )
    parser.add_argument(
        "--request", "-r",
        type=str,
        help="User request for microservice generation"
    )
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Run in interactive mode"
    )
    parser.add_argument(
        "--config", "-c",
        type=str,
        default=None,
        help="Path to config file (default: config.yaml)"
    )
    
    args = parser.parse_args()
    
    if args.interactive:
        asyncio.run(interactive_mode(args.config))
    elif args.request:
        result = asyncio.run(run_service(args.request, args.config))
        print(result)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
