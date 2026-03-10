"""
BasePage - Page Object Model base class.

Provides common UI operations for all page objects.
"""

import logging
from typing import Any, Optional, List
from abc import ABC, abstractmethod

from test_framework.clients.base_client import BaseClient

logger = logging.getLogger(__name__)


class BasePage(BaseClient, ABC):
    """
    Base class for Page Object Model implementation.
    
    Provides common UI operations that work with any browser driver.
    Subclasses implement driver-specific operations.
    
    Usage:
        class LoginPage(BasePage):
            # Locators
            USERNAME_INPUT = "#username"
            PASSWORD_INPUT = "#password"
            LOGIN_BUTTON = "button[type='submit']"
            
            def login(self, username: str, password: str):
                self.fill(self.USERNAME_INPUT, username)
                self.fill(self.PASSWORD_INPUT, password)
                self.click(self.LOGIN_BUTTON)
    """
    
    # Page URL (relative to base_url)
    url: str = ""
    
    def __init__(self, driver, **settings):
        """
        Initialize page object.
        
        Args:
            driver: Browser driver instance (Playwright page or Selenium driver)
            **settings: Additional settings
        """
        super().__init__(**settings)
        self.driver = driver
        self.base_url = settings.get('base_url', '')
    
    @abstractmethod
    def click(self, selector: str) -> None:
        """Click an element."""
        pass
    
    @abstractmethod
    def fill(self, selector: str, value: str) -> None:
        """Fill a text input."""
        pass
    
    @abstractmethod
    def get_text(self, selector: str) -> str:
        """Get text content of an element."""
        pass
    
    @abstractmethod
    def is_visible(self, selector: str) -> bool:
        """Check if element is visible."""
        pass
    
    @abstractmethod
    def wait_for_element(self, selector: str, timeout: int = 30) -> Any:
        """Wait for element to be present."""
        pass
    
    @abstractmethod
    def screenshot(self, path: str) -> None:
        """Take a screenshot."""
        pass
    
    def navigate(self, url: Optional[str] = None) -> None:
        """
        Navigate to page URL.
        
        Args:
            url: URL to navigate to (uses self.url if not provided)
        """
        target_url = url or f"{self.base_url}{self.url}"
        logger.info(f"Navigating to: {target_url}")
        self._navigate(target_url)
    
    @abstractmethod
    def _navigate(self, url: str) -> None:
        """Driver-specific navigation."""
        pass
    
    def get_page_title(self) -> str:
        """Get current page title."""
        return self._get_title()
    
    @abstractmethod
    def _get_title(self) -> str:
        """Driver-specific title retrieval."""
        pass
