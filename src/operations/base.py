"""
Base Operation Class

All operations inherit from BaseOperation which provides standard interface
for configuration, input/output handling, progress tracking, error management,
and metadata collection.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any
from dataclasses import dataclass
from ..core.config import Config


@dataclass
class OperationResult:
    """Result of an operation execution."""
    success: bool
    message: str = ""
    error: str = ""
    data: Any = None


class BaseOperation(ABC):
    """Base class for all CLI operations."""
    
    def __init__(self, config: Config):
        self.config = config
    
    @abstractmethod
    def validate_args(self, args: Dict[str, Any]) -> bool:
        """Validate arguments for the operation."""
        pass
    
    @abstractmethod
    def execute(self, args: Dict[str, Any]) -> OperationResult:
        """Execute the operation with given arguments."""
        pass
    
    @abstractmethod
    def get_help(self) -> str:
        """Get help text for the operation."""
        pass
    
    def _validate_required_args(self, args: Dict[str, Any], required: list) -> bool:
        """Helper to validate required arguments."""
        missing = []
        for arg in required:
            if arg not in args or args[arg] is None:
                missing.append(arg)
        
        if missing:
            print(f"Error: Missing required arguments: {', '.join(missing)}")
            print(self.get_help())
            return False
        
        return True