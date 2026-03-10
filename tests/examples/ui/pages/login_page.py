"""
Example Login Page Object

Demonstrates Page Object Model pattern with the framework.
"""

from test_framework.clients.ui.playwright_client import PlaywrightPage


class LoginPage(PlaywrightPage):
    """
    Login page object with element locators and actions.
    """
    
    # Page URL
    url = "/login"
    
    # Element locators
    USERNAME_INPUT = "#username"
    PASSWORD_INPUT = "#password"
    LOGIN_BUTTON = "button[type='submit']"
    ERROR_MESSAGE = ".error-message"
    WELCOME_MESSAGE = ".welcome"
    
    def login(self, username: str, password: str) -> None:
        """
        Perform login action.
        
        Args:
            username: User's username
            password: User's password
        """
        self.fill(self.USERNAME_INPUT, username)
        self.fill(self.PASSWORD_INPUT, password)
        self.click(self.LOGIN_BUTTON)
    
    def get_error_message(self) -> str:
        """Get login error message if present."""
        if self.is_visible(self.ERROR_MESSAGE):
            return self.get_text(self.ERROR_MESSAGE)
        return ""
    
    def is_logged_in(self) -> bool:
        """Check if user is logged in successfully."""
        return self.is_visible(self.WELCOME_MESSAGE)
