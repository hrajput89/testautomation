"""UI client implementations for browser automation."""

from test_framework.clients.ui.base_page import BasePage

__all__ = ["BasePage"]

# Optional imports based on installed packages
try:
    from test_framework.clients.ui.playwright_client import PlaywrightBrowser
    __all__.append("PlaywrightBrowser")
except ImportError:
    pass

try:
    from test_framework.clients.ui.selenium_client import SeleniumBrowser
    __all__.append("SeleniumBrowser")
except ImportError:
    pass
