"""Configuration loader for Svarog."""

import os
import yaml
from pathlib import Path


class Config:
    """Load configuration from config.yaml or environment variables."""

    def __init__(self):
        # Load from file if exists
        config_path = Path(__file__).parent.parent / "config.yaml"
        self.config = {}
        
        if config_path.exists():
            with open(config_path) as f:
                self.config = yaml.safe_load(f) or {}
        
        # Override with environment variables
        self.llm_api_url = os.environ.get("LLM_API_URL", "http://localhost:8000/v1")
        self.llm_api_key = os.environ.get("LLM_API_KEY", "sk-no-key-required")
        self.mcp_server_url = os.environ.get("MCP_SERVER_URL", "http://localhost:8801/mcp")
        self.checkpoint_db = os.environ.get("CHECKPOINT_DB", "svarog_checkpoints.db")
        self.max_review_attempts = int(os.environ.get("MAX_REVIEW_ATTEMPTS", "3"))
        self.require_architecture_approval = os.environ.get("REQUIRE_ARCHITECTURE_APPROVAL", "true").lower() == "true"
        self.require_deployment_approval = os.environ.get("REQUIRE_DEPLOYMENT_APPROVAL", "true").lower() == "true"

    def get(self, key, default=None):
        """Get configuration value with fallback."""
        return self.config.get(key, default)
