"""
Example UI Test Suite

Demonstrates how to create UI tests using Playwright.
"""

from test_framework.core import TestCase, TestSuite, teststep, RunLevel

# Import is optional - will only work if playwright is installed
try:
    from test_framework.clients.ui import PlaywrightBrowser
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False


class TestPageTitle(TestCase):
    """Test page title is correct."""
    
    run_level = RunLevel.RUN
    title = "Verify page title"
    order = 1
    tags = ["ui", "smoke"]
    
    def setup(self):
        if not PLAYWRIGHT_AVAILABLE:
            self.run_level = RunLevel.SKIP
            return
        self.page = self.suite.browser.get_page()
        self.base_url = self.config.get("targets.ui.url", "https://example.com")
    
    def run(self):
        self.page.goto(self.base_url)
        
        title = self.page.title()
        teststep.must("Page has a title", len(title), '>', 0)
        teststep.info(f"Page title: {title}")


class TestPageContent(TestCase):
    """Test page contains expected content."""
    
    run_level = RunLevel.RUN
    title = "Verify page content"
    order = 2
    tags = ["ui"]
    
    def setup(self):
        if not PLAYWRIGHT_AVAILABLE:
            self.run_level = RunLevel.SKIP
            return
        self.page = self.suite.browser.get_page()
        self.base_url = self.config.get("targets.ui.url", "https://example.com")
    
    def run(self):
        self.page.goto(self.base_url)
        
        # Check for heading
        heading = self.page.locator("h1")
        teststep.must("Page has h1 heading", heading.count(), '>', 0)


class UITestSuite(TestSuite):
    """
    Example UI Test Suite.
    
    Demonstrates browser automation with Playwright.
    """
    
    name = "UI Example Tests"
    description = "Demonstrates UI testing with Playwright"
    
    testcases = [
        TestPageTitle,
        TestPageContent,
    ]
    
    def setup(self):
        """Initialize browser."""
        if not PLAYWRIGHT_AVAILABLE:
            return
        
        ui_config = self.configuration.get_target("ui")
        self.browser = PlaywrightBrowser(
            browser=ui_config.get("browser", "chromium"),
            headless=ui_config.get("headless", True),
            window_size=ui_config.get("window_size", "1920,1080")
        )
    
    def teardown(self):
        """Close browser."""
        if PLAYWRIGHT_AVAILABLE and hasattr(self, 'browser'):
            self.browser.close()
