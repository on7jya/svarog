"""Configuration management for Svarog."""

import os
from pathlib import Path
from typing import Optional

import yaml
from pydantic import BaseModel, Field


class LLMConfig(BaseModel):
    """LLM provider configuration."""
    
    base_url: str = Field(default="http://192.168.1.43:1234/v1")
    primary_model_name: str = Field(default="qwen/qwen3-coder-next")
    fallback_model_name: str = Field(default="zai-org/glm-4.7-flash")
    temperature: float = Field(default=0.1)


class AgentConfig(BaseModel):
    """Agent-specific configuration."""
    
    max_review_attempts: int = Field(default=3)
    require_architecture_approval: bool = Field(default=True)
    require_deployment_approval: bool = Field(default=True)
    max_reflection_cycles: int = Field(default=3)


class MCPConfig(BaseModel):
    """MCP server configuration."""
    
    server_url: str = Field(default="http://localhost:8801/mcp")
    test_runner_tool: str = Field(default="run_tests")
    builder_tool: str = Field(default="build_image")


class StorageConfig(BaseModel):
    """Storage configuration."""
    
    checkpointer_type: str = Field(default="sqlite")
    sqlite_path: str = Field(default="./.checkpoints/checkpoint.db")


class MetricsConfig(BaseModel):
    """Metrics collection configuration."""
    
    token_counter_enabled: bool = Field(default=True)
    test_pass_rate_enabled: bool = Field(default=True)
    quality_score_enabled: bool = Field(default=True)


class Config(BaseModel):
    """Main configuration."""
    
    llm: LLMConfig = Field(default_factory=LLMConfig)
    agents: AgentConfig = Field(default_factory=AgentConfig)
    mcp: MCPConfig = Field(default_factory=MCPConfig)
    storage: StorageConfig = Field(default_factory=StorageConfig)
    metrics: MetricsConfig = Field(default_factory=MetricsConfig)


def load_config(config_path: Optional[str] = None) -> Config:
    """Load configuration from YAML file."""
    if config_path is None:
        # Try default locations
        default_paths = [
            Path(__file__).parent.parent / "config.yaml",
            Path.cwd() / "config.yaml",
            "/etc/svarog/config.yaml"
        ]
        
        for path in default_paths:
            if path.exists():
                config_path = str(path)
                break
    
    if config_path is None:
        # Return default config
        return Config()
    
    with open(config_path, "r") as f:
        data = yaml.safe_load(f)
    
    return Config(**data)


def get_config() -> Config:
    """Get singleton config instance."""
    if not hasattr(get_config, "_instance"):
        get_config._instance = load_config()
    return get_config._instance
