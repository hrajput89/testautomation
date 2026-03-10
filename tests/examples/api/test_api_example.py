"""
Example API Test Suite

Demonstrates how to create API tests using the framework.
"""

from test_framework.core import TestCase, TestSuite, teststep, RunLevel
from test_framework.clients.api import RestClient


class TestGetUsers(TestCase):
    """Test fetching users from API."""
    
    run_level = RunLevel.RUN
    title = "Verify GET /users returns user list"
    order = 1
    tags = ["api", "users", "smoke"]
    
    def setup(self):
        """Setup API client."""
        self.api = self.suite.api_client
    
    def run(self):
        """Execute test steps."""
        # Make API request
        response = self.api.get("/users")
        
        # Assertions
        teststep.must("Response status is 200", response.status_code, '==', 200)
        teststep.must("Response is JSON array", isinstance(response.json(), list), '==', True)
        
        users = response.json()
        if users:
            teststep.must("User has id field", 'id', 'in', users[0])
            teststep.must("User has name field", 'name', 'in', users[0])


class TestCreateUser(TestCase):
    """Test creating a new user."""
    
    run_level = RunLevel.RUN
    title = "Verify POST /users creates new user"
    order = 2
    tags = ["api", "users"]
    
    def setup(self):
        self.api = self.suite.api_client
        self.test_user = {
            "name": "Test User",
            "email": "test@example.com"
        }
    
    def run(self):
        response = self.api.post("/users", json=self.test_user)
        
        teststep.must("Response status is 201", response.status_code, '==', 201)
        
        created_user = response.json()
        teststep.must("Created user has id", 'id', 'in', created_user)
        teststep.must("Name matches input", created_user.get('name'), '==', self.test_user['name'])


class TestUserNotFound(TestCase):
    """Test 404 response for non-existent user."""
    
    run_level = RunLevel.RUN
    title = "Verify GET /users/999 returns 404"
    order = 3
    tags = ["api", "users", "negative"]
    
    def setup(self):
        self.api = self.suite.api_client
    
    def run(self):
        response = self.api.get("/users/999999")
        teststep.must("Response status is 404", response.status_code, '==', 404)


class APITestSuite(TestSuite):
    """
    Example API Test Suite.
    
    Tests user management API endpoints.
    """
    
    name = "API Example Tests"
    description = "Demonstrates API testing with RestClient"
    
    testcases = [
        TestGetUsers,
        TestCreateUser,
        TestUserNotFound,
    ]
    
    def setup(self):
        """Initialize API client from configuration."""
        api_config = self.configuration.get_target("api")
        self.api_client = RestClient(
            base_url=api_config.get("url", "https://jsonplaceholder.typicode.com"),
            timeout=api_config.get("timeout", 30)
        )
    
    def teardown(self):
        """Cleanup API client."""
        self.api_client.close()
