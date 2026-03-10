"""
Configuration - Hierarchical configuration management.

Supports loading from YAML files, environment variables, and CLI arguments
with a clear override hierarchy.
"""

import os
import logging
from pathlib import Path
from typing import Any, Dict, Optional

import yaml

logger = logging.getLogger(__name__)


class Configuration:
    """
    Hierarchical configuration loader.
    
    Override priority (highest to lowest):
    1. Programmatic settings (passed to constructor)
    2. Environment variables (prefixed with TESTFW_)
    3. Custom config file
    4. Default configuration
    
    Usage:
        # Load from file
        config = Configuration("config/my_config.yaml")
        
        # Access values
        api_url = config.get("targets.api.url")
        timeout = config.get("general.timeout", default=30)
        
        # Environment variable override
        # TESTFW_targets_api_url=http://localhost:8080
    """
    
    ENV_PREFIX = "TESTFW_"
    
    def __init__(self, 
                 config_file: Optional[str] = None,
                 settings: Optional[Dict] = None):
        """
        Initialize configuration.
        
        Args:
            config_file: Path to YAML configuration file
            settings: Programmatic settings (highest priority)
        """
        self.settings: Dict[str, Any] = {}
        self._config_file = config_file
        
        # Load in order of priority (lowest to highest)
        self._load_defaults()
        
        if config_file:
            self._load_config_file(config_file)
        
        self._load_environment_variables()
        
        if settings:
            self._merge_settings(settings)
        
        logger.debug(f"Configuration loaded: {list(self.settings.keys())}")
    
    def _load_defaults(self) -> None:
        """Load default configuration."""
        default_config = {
            "general": {
                "log_level": "INFO",
                "timeout": 30,
                "retry_count": 3,
                "fail_fast": False,
            },
            "environment": {
                "name": "default",
                "tenant": None,
            },
            "targets": {},
            "clients": {
                "api": [],
                "ui": [],
                "database": [],
            },
        }
        self.settings = default_config
    
    def _load_config_file(self, config_file: str) -> None:
        """Load configuration from YAML file."""
        path = Path(config_file)
        
        if not path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_file}")
        
        try:
            with open(path, 'r') as f:
                file_config = yaml.safe_load(f) or {}
            
            self._merge_settings(file_config)
            logger.info(f"Loaded configuration from: {config_file}")
            
        except yaml.YAMLError as e:
            raise ValueError(f"Invalid YAML in {config_file}: {e}")
    
    def _load_environment_variables(self) -> None:
        """
        Load settings from environment variables.
        
        Environment variables are formatted as:
        TESTFW_section_key=value
        
        Nested keys use underscore as separator:
        TESTFW_targets_api_url -> targets.api.url
        """
        for key, value in os.environ.items():
            if not key.startswith(self.ENV_PREFIX):
                continue
            
            # Remove prefix and convert to nested path
            config_key = key[len(self.ENV_PREFIX):]
            path_parts = config_key.lower().split('_')
            
            # Convert string values to appropriate types
            converted_value = self._convert_value(value)
            
            # Set nested value
            self._set_nested(path_parts, converted_value)
            logger.debug(f"Loaded from env: {config_key} = {converted_value}")
    
    def _convert_value(self, value: str) -> Any:
        """Convert string value to appropriate type."""
        # Boolean
        if value.lower() in ('true', 'yes', '1'):
            return True
        if value.lower() in ('false', 'no', '0'):
            return False
        
        # Integer
        try:
            return int(value)
        except ValueError:
            pass
        
        # Float
        try:
            return float(value)
        except ValueError:
            pass
        
        # String
        return value
    
    def _set_nested(self, path_parts: list, value: Any) -> None:
        """Set a nested value in settings."""
        current = self.settings
        for part in path_parts[:-1]:
            if part not in current:
                current[part] = {}
            current = current[part]
        current[path_parts[-1]] = value
    
    def _merge_settings(self, new_settings: Dict) -> None:
        """Deep merge new settings into existing."""
        self.settings = self._deep_merge(self.settings, new_settings)
    
    def _deep_merge(self, base: Dict, override: Dict) -> Dict:
        """Recursively merge dictionaries."""
        result = base.copy()
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._deep_merge(result[key], value)
            else:
                result[key] = value
        return result
    
    def get(self, path: str, default: Any = None) -> Any:
        """
        Get configuration value by dot-separated path.
        
        Args:
            path: Dot-separated path (e.g., "targets.api.url")
            default: Default value if path not found
        
        Returns:
            Configuration value or default
        """
        parts = path.split('.')
        current = self.settings
        
        try:
            for part in parts:
                current = current[part]
            return current
        except (KeyError, TypeError):
            return default
    
    def set(self, path: str, value: Any) -> None:
        """
        Set configuration value by dot-separated path.
        
        Args:
            path: Dot-separated path
            value: Value to set
        """
        parts = path.split('.')
        self._set_nested(parts, value)
    
    def get_target(self, target_name: str) -> Dict:
        """Get target configuration by name."""
        return self.get(f"targets.{target_name}", {})
    
    def __getitem__(self, key: str) -> Any:
        """Allow dict-like access."""
        return self.get(key)
    
    def __contains__(self, key: str) -> bool:
        """Check if key exists."""
        return self.get(key) is not None
