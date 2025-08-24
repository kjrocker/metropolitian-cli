"""
Configuration Management

Centralized configuration handling for environment variables,
configuration files, command-line overrides, and default values.
"""

import os
from typing import Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class Config:
    """Application configuration."""
    
    def __init__(self):
        self.data_source = self._get_data_source()
        self.verbose = self._get_bool_env("MET_CLI_VERBOSE", False)
        self.dry_run = self._get_bool_env("MET_CLI_DRY_RUN", False)
        self.default_output_format = self._get_env("MET_CLI_FORMAT", "csv")
        self.cache_dir = self._get_env("MET_CLI_CACHE_DIR", ".cache")
        self.chunk_size = self._get_int_env("MET_CLI_CHUNK_SIZE", 1000)
    
    def _get_data_source(self) -> str:
        """Get the default data source path."""
        env_source = os.getenv("MET_CLI_DATA_SOURCE")
        if env_source and os.path.exists(env_source):
            return env_source
        
        # Default to data/MetObjects.csv in project root
        default_path = "data/MetObjects.csv"
        if os.path.exists(default_path):
            return default_path
        
        return default_path  # Return even if doesn't exist, will be validated later
    
    def _get_env(self, key: str, default: str) -> str:
        """Get environment variable with default."""
        return os.getenv(key, default)
    
    def _get_bool_env(self, key: str, default: bool) -> bool:
        """Get boolean environment variable with default."""
        value = os.getenv(key)
        if value is None:
            return default
        return value.lower() in ('true', '1', 'yes', 'on')
    
    def _get_int_env(self, key: str, default: int) -> int:
        """Get integer environment variable with default."""
        value = os.getenv(key)
        if value is None:
            return default
        try:
            return int(value)
        except ValueError:
            return default
    
    def override(self, **kwargs) -> 'Config':
        """Create a new config with overridden values."""
        new_config = Config()
        for key, value in kwargs.items():
            if hasattr(new_config, key):
                setattr(new_config, key, value)
        return new_config