"""
Metrics collector for Svarog.
"""

import time
from typing import Dict, Any, Optional
from dataclasses import dataclass, field


@dataclass
class Metrics:
    """
    Metrics data structure.
    """
    total_tokens: int = 0
    llm_calls: int = 0
    start_time: float = field(default_factory=time.time)
    end_time: Optional[float] = None
    test_pass_rate: float = 0.0
    quality_score: float = 0.0


class MetricsCollector:
    """
    Collects and reports metrics for Svarog.
    """

    def __init__(self):
        self.metrics = Metrics()

    def record_token_usage(self, tokens: int) -> None:
        """
        Record token usage from LLM response.
        """
        self.metrics.total_tokens += tokens
        self.metrics.llm_calls += 1

    def record_test_result(self, passed: int, total: int) -> None:
        """
        Record test pass rate.
        """
        if total > 0:
            self.metrics.test_pass_rate = passed / total

    def record_quality_score(self, score: float) -> None:
        """
        Record quality score from LLM-as-a-judge.
        """
        self.metrics.quality_score = score

    def finish(self) -> Dict[str, Any]:
        """
        Finalize metrics and return summary.
        """
        self.metrics.end_time = time.time()
        duration = self.metrics.end_time - self.metrics.start_time
        return {
            "total_tokens": self.metrics.total_tokens,
            "llm_calls": self.metrics.llm_calls,
            "duration_seconds": duration,
            "test_pass_rate": self.metrics.test_pass_rate,
            "quality_score": self.metrics.quality_score,
        }

__all__ = ["MetricsCollector", "Metrics"]
