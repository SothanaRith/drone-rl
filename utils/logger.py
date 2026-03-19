"""
Logger Utility
==============
Centralized logging configuration for the project.

Provides:
    - Structured logging setup
    - Different log levels
    - File and console output
    - Metric tracking
"""

import logging
import sys
from pathlib import Path
from typing import Optional


def setup_logger(
    name: str,
    log_file: Optional[str] = None,
    level: int = logging.INFO
) -> logging.Logger:
    """
    Setup a logger with file and console handlers.
    
    Args:
        name: Logger name
        log_file: Optional file path for logging
        level: Logging level
        
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler (optional)
    if log_file:
        Path(log_file).parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


class MetricsTracker:
    """Track and log training metrics."""
    
    def __init__(self):
        """Initialize metrics tracker."""
        self.metrics = {}
    
    def update(self, name: str, value: float):
        """Record a metric value."""
        if name not in self.metrics:
            self.metrics[name] = []
        self.metrics[name].append(value)
    
    def get_mean(self, name: str) -> float:
        """Get mean value of a metric."""
        if name in self.metrics:
            return sum(self.metrics[name]) / len(self.metrics[name])
        return 0.0
    
    def reset(self):
        """Reset all metrics."""
        self.metrics = {}

