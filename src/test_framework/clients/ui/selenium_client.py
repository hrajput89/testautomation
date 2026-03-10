"""
SeleniumBrowser - Selenium WebDriver browser automation client.
"""

import logging
from typing import Optional, Any

from test_framework.clients.base_client import BaseClient
from test_framework.clients.ui.base_page import BasePage

logger = logging.getLogger(__name__)

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.options import Options as ChromeOptions
    from selenium.webdriver.firefox.options import Options as FirefoxOptions
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False
    logger.warning("Selenium not installed. Install with: pip install selenium")


class SeleniumBrowser(BaseClient):
    """
    Selenium WebDriver browser manager.
    
    Usage:
        browser = SeleniumBrowser(browser="chrome", headless=True)
        driver = browser.get_driver()
        driver.get("https://example.com")
        browser.close()
    """
    
    _instance = None
    
    def __new__(cls, *args, **settings):
        """Singleton pattern."""
        if cls._instance is None:
            if not SELENIUM_AVAILABLE:
                raise ImportError("Selenium is not installed")
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self, **settings):
        if self._initialized:
            return
        
        super().__init__(**settings)
        
        self.browser_name = settings.get('browser', 'chrome')
        self.headless = settings.get('headless', True)
        self.window_width = settings.get('window_width', 1920)
        self.window_height = settings.get('window_height', 1080)
        
        self._create_driver()
        self._initialized = True
    
    def _create_driver(self) -> None:
        """Create WebDriver instance."""
        if self.browser_name.lower() in ('chrome', 'chromium'):
            options = ChromeOptions()
            if self.headless:
                options.add_argument('--headless')
            options.add_argument(f'--window-size={self.window_width},{self.window_height}')
            self.driver = webdriver.Chrome(options=options)
        
        elif self.browser_name.lower() == 'firefox':
            options = FirefoxOptions()
            if self.headless:
                options.add_argument('--headless')
            self.driver = webdriver.Firefox(options=options)
            self.driver.set_window_size(self.window_width, self.window_height)
        
        else:
            raise ValueError(f"Unknown browser: {self.browser_name}")
        
        logger.info(f"Selenium {self.browser_name} browser started")
    
    def get_driver(self):
        """Get WebDriver instance."""
        return self.driver
    
    def close(self) -> None:
        """Close browser."""
        self.driver.quit()
        SeleniumBrowser._instance = None
        self._initialized = False
        logger.info("Selenium browser closed")


class SeleniumPage(BasePage):
    """Selenium-specific page object implementation."""
    
    def __init__(self, driver, **settings):
        super().__init__(driver=driver, **settings)
    
    def _get_locator(self, selector: str):
        """Convert CSS selector to Selenium locator."""
        return (By.CSS_SELECTOR, selector)
    
    def click(self, selector: str) -> None:
        element = self.driver.find_element(*self._get_locator(selector))
        element.click()
    
    def fill(self, selector: str, value: str) -> None:
        element = self.driver.find_element(*self._get_locator(selector))
        element.clear()
        element.send_keys(value)
    
    def get_text(self, selector: str) -> str:
        element = self.driver.find_element(*self._get_locator(selector))
        return element.text
    
    def is_visible(self, selector: str) -> bool:
        try:
            element = self.driver.find_element(*self._get_locator(selector))
            return element.is_displayed()
        except Exception:
            return False
    
    def wait_for_element(self, selector: str, timeout: int = 30) -> Any:
        wait = WebDriverWait(self.driver, timeout)
        return wait.until(EC.presence_of_element_located(self._get_locator(selector)))
    
    def screenshot(self, path: str) -> None:
        self.driver.save_screenshot(path)
    
    def _navigate(self, url: str) -> None:
        self.driver.get(url)
    
    def _get_title(self) -> str:
        return self.driver.title
