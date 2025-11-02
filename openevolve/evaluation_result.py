"""Evaluation result data structure"""

from typing import Dict, Any, Optional


class EvaluationResult:
    """
    Container for evaluation results with metrics and artifacts.
    
    Args:
        metrics: Dictionary of numeric metrics (scores, errors, etc.)
        artifacts: Dictionary of additional information and debug data
    """
    
    def __init__(self, metrics: Dict[str, Any], artifacts: Optional[Dict[str, Any]] = None):
        self.metrics = metrics
        self.artifacts = artifacts or {}
    
    def get_combined_score(self) -> float:
        """Get the combined score from metrics"""
        return float(self.metrics.get("combined_score", 0.0))
    
    def has_error(self) -> bool:
        """Check if evaluation had an error"""
        return "error" in self.metrics
    
    def __repr__(self) -> str:
        return f"EvaluationResult(metrics={self.metrics}, artifacts={self.artifacts})"
