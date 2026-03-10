"""
BaseClient - Foundation for all client implementations.

Provides common functionality for API, UI, Database, and other clients.
"""

import logging
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


class BaseClient:
    """
    Base client with common functionality.
    
    All client implementations should inherit from this class.
    Provides:
    - Settings management
    - Logging integration
    - Common lifecycle methods
    
    Usage:
        class MyApiClient(BaseClient):
            def __init__(self, **settings):
                super().__init__(**settings)
                self.base_url = settings.get('url')
            
            def get_users(self):
                # Implementation
                pass
    """
    
    def __init__(self, **settings):
        """
        Initialize client with settings.
        
        Args:
            **settings: Client configuration from config file or programmatic
        """
        self.settings = settings
        self._setup_logging()
        self._initialize()
    
    def _setup_logging(self) -> None:
        """Setup client-specific logging."""
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
    
    def _initialize(self) -> None:
        """
        Initialize client resources.
        Override in subclass for custom initialization.
        """
        pass
    
    def get_setting(self, key: str, default: Any = None) -> Any:
        """
        Get a setting value.
        
        Args:
            key: Setting key (supports dot notation)
            default: Default value if not found
        
        Returns:
            Setting value or default
        """
        if '.' in key:
            parts = key.split('.')
            current = self.settings
            try:
                for part in parts:
                    current = current[part]
                return current
            except (KeyError, TypeError):
                return default
        return self.settings.get(key, default)
    
    def close(self) -> None:
        """
        Close client and release resources.
        Override in subclass for cleanup.
        """
        pass
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
        return False
    
    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}>"
