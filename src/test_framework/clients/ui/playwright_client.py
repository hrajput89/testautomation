"""
PlaywrightBrowser - Playwright browser automation client.

Provides Playwright-based browser automation with singleton pattern.
"""

import logging
import re
from typing import Optional, Dict, Any

from test_framework.clients.base_client import BaseClient
from test_framework.clients.ui.base_page import BasePage

logger = logging.getLogger(__name__)

try:
    from playwright.sync_api import sync_playwright, Page, Browser, BrowserContext
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    logger.warning("Playwright not installed. Install with: pip install playwright")


class PlaywrightBrowser(BaseClient):
    """
    Singleton Playwright browser manager.
    
    Features:
    - Singleton pattern ensures single browser instance
    - Support for Chrome, Firefox, and WebKit
    - Configurable headless mode
    - Viewport and window size configuration
    - Tracing support for debugging
    
    Usage:
        browser = PlaywrightBrowser(
            browser="chromium",
            headless=True,
            window_size="1920,1080"
        )
        
        page = browser.get_page()
        page.goto("https://example.com")
        
        browser.close()
    """
    
    _instance = None
    
    def __new__(cls, *args, **settings):
        """Singleton pattern."""
        if cls._instance is None:
            if not PLAYWRIGHT_AVAILABLE:
                raise ImportError("Playwright is not installed")
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self, **settings):
        """
        Initialize Playwright browser.
        
        Args:
            browser (str): Browser type (chromium, firefox, webkit)
            headless (bool): Run in headless mode
            window_size (str): Window size as "width,height"
            tracing (bool): Enable tracing
        """
        if self._initialized:
            return
        
        super().__init__(**settings)
        
        self.browser_name = settings.get('browser', 'chromium')
        self.headless = settings.get('headless', True)
        self.tracing = settings.get('tracing', False)
        
        # Parse window size
        window_size = settings.get('window_size', '1920,1080')
        size_parts = re.split(r'[,x ]', window_size)
        self.window_width = int(size_parts[0])
        self.window_height = int(size_parts[1])
        
        self._create_browser()
        self._initialized = True
    
    def _create_browser(self) -> None:
        """Create browser instance."""
        self.playwright = sync_playwright().start()
        
        browser_types = {
            'chromium': self.playwright.chromium,
            'chrome': self.playwright.chromium,
            'firefox': self.playwright.firefox,
            'webkit': self.playwright.webkit,
            'safari': self.playwright.webkit,
        }
        
        browser_type = browser_types.get(self.browser_name.lower())
        if not browser_type:
            raise ValueError(f"Unknown browser: {self.browser_name}")
        
        self.browser: Browser = browser_type.launch(headless=self.headless)
        
        self.context: BrowserContext = self.browser.new_context(
            viewport={"width": self.window_width, "height": self.window_height},
            ignore_https_errors=True
        )
        
        if self.tracing:
            self.context.tracing.start(screenshots=True, snapshots=True, sources=True)
        
        self.page: Page = self.context.new_page()
        
        logger.info(f"Playwright browser started: {self.browser_name}")
        logger.info(f"  Viewport: {self.window_width}x{self.window_height}")
        logger.info(f"  Headless: {self.headless}")
    
    def get_page(self) -> "Page":
        """Get the current page instance."""
        return self.page
    
    def new_page(self) -> "Page":
        """Create a new page in the current context."""
        return self.context.new_page()
    
    def close(self) -> None:
        """Close browser and cleanup resources."""
        if self.tracing:
            self.context.tracing.stop(path="trace.zip")
        
        self.context.close()
        self.browser.close()
        self.playwright.stop()
        
        PlaywrightBrowser._instance = None
        self._initialized = False
        
        logger.info("Playwright browser closed")


class PlaywrightPage(BasePage):
    """
    Playwright-specific page object implementation.
    
    Usage:
        class LoginPage(PlaywrightPage):
            USERNAME = "#username"
            PASSWORD = "#password"
            
            def login(self, user, pwd):
                self.fill(self.USERNAME, user)
                self.fill(self.PASSWORD, pwd)
    """
    
    def __init__(self, page: "Page", **settings):
        """
        Initialize with Playwright page.
        
        Args:
            page: Playwright Page instance
            **settings: Additional settings
        """
        super().__init__(driver=page, **settings)
        self.page = page
    
    def click(self, selector: str) -> None:
        """Click an element."""
        self.page.click(selector)
    
    def fill(self, selector: str, value: str) -> None:
        """Fill a text input."""
        self.page.fill(selector, value)
    
    def get_text(self, selector: str) -> str:
        """Get text content of an element."""
        return self.page.text_content(selector) or ""
    
    def is_visible(self, selector: str) -> bool:
        """Check if element is visible."""
        return self.page.is_visible(selector)
    
    def wait_for_element(self, selector: str, timeout: int = 30) -> Any:
        """Wait for element to be present."""
        return self.page.wait_for_selector(selector, timeout=timeout * 1000)
    
    def screenshot(self, path: str) -> None:
        """Take a screenshot."""
        self.page.screenshot(path=path)
    
    def _navigate(self, url: str) -> None:
        """Navigate to URL."""
        self.page.goto(url)
    
    def _get_title(self) -> str:
        """Get page title."""
        return self.page.title()
