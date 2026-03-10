"""
RestClient - HTTP REST API client wrapper.

Provides a convenient interface for making HTTP requests with
session management, authentication, and response handling.
"""

import logging
from typing import Any, Dict, Optional, Union
from urllib.parse import urljoin

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from test_framework.clients.base_client import BaseClient

logger = logging.getLogger(__name__)


class RestClient(BaseClient):
    """
    REST API client with requests library.
    
    Features:
    - Session management with connection pooling
    - Automatic retries with exponential backoff
    - Request/response logging
    - JSON handling
    - Authentication support
    
    Usage:
        client = RestClient(
            base_url="https://api.example.com",
            timeout=30,
            headers={"Authorization": "Bearer token"}
        )
        
        response = client.get("/users")
        response = client.post("/users", json={"name": "John"})
    """
    
    def __init__(self, **settings):
        """
        Initialize REST client.
        
        Args:
            base_url (str): Base URL for all requests
            timeout (int): Request timeout in seconds (default: 30)
            headers (dict): Default headers for all requests
            verify_ssl (bool): Verify SSL certificates (default: True)
            retry_count (int): Number of retries (default: 3)
            retry_backoff (float): Backoff factor (default: 0.5)
        """
        super().__init__(**settings)
        
        self.base_url = settings.get('base_url', settings.get('url', ''))
        self.timeout = settings.get('timeout', 30)
        self.verify_ssl = settings.get('verify_ssl', True)
        self.default_headers = settings.get('headers', {})
        
        self._setup_session(settings)
    
    def _setup_session(self, settings: Dict) -> None:
        """Setup requests session with retries."""
        self.session = requests.Session()
        
        # Configure retries
        retry_count = settings.get('retry_count', 3)
        retry_backoff = settings.get('retry_backoff', 0.5)
        
        retry_strategy = Retry(
            total=retry_count,
            backoff_factor=retry_backoff,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS", "POST", "PUT", "DELETE"]
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        
        # Set default headers
        self.session.headers.update(self.default_headers)
    
    def _build_url(self, endpoint: str) -> str:
        """Build full URL from endpoint."""
        if endpoint.startswith(('http://', 'https://')):
            return endpoint
        return urljoin(self.base_url, endpoint.lstrip('/'))
    
    def _log_request(self, method: str, url: str, **kwargs) -> None:
        """Log request details."""
        logger.debug(f"Request: {method} {url}")
        if kwargs.get('params'):
            logger.debug(f"  Params: {kwargs['params']}")
        if kwargs.get('json'):
            logger.debug(f"  JSON: {kwargs['json']}")
    
    def _log_response(self, response: requests.Response) -> None:
        """Log response details."""
        logger.debug(f"Response: {response.status_code} ({response.elapsed.total_seconds():.2f}s)")
    
    def request(self, 
                method: str, 
                endpoint: str,
                **kwargs) -> requests.Response:
        """
        Make an HTTP request.
        
        Args:
            method: HTTP method (GET, POST, PUT, DELETE, etc.)
            endpoint: API endpoint (will be joined with base_url)
            **kwargs: Additional arguments passed to requests
        
        Returns:
            requests.Response object
        """
        url = self._build_url(endpoint)
        
        # Set defaults
        kwargs.setdefault('timeout', self.timeout)
        kwargs.setdefault('verify', self.verify_ssl)
        
        self._log_request(method, url, **kwargs)
        
        response = self.session.request(method, url, **kwargs)
        
        self._log_response(response)
        
        return response
    
    def get(self, endpoint: str, **kwargs) -> requests.Response:
        """Make GET request."""
        return self.request('GET', endpoint, **kwargs)
    
    def post(self, endpoint: str, **kwargs) -> requests.Response:
        """Make POST request."""
        return self.request('POST', endpoint, **kwargs)
    
    def put(self, endpoint: str, **kwargs) -> requests.Response:
        """Make PUT request."""
        return self.request('PUT', endpoint, **kwargs)
    
    def patch(self, endpoint: str, **kwargs) -> requests.Response:
        """Make PATCH request."""
        return self.request('PATCH', endpoint, **kwargs)
    
    def delete(self, endpoint: str, **kwargs) -> requests.Response:
        """Make DELETE request."""
        return self.request('DELETE', endpoint, **kwargs)
    
    def set_auth_token(self, token: str, scheme: str = "Bearer") -> None:
        """
        Set authorization header.
        
        Args:
            token: Authentication token
            scheme: Auth scheme (default: Bearer)
        """
        self.session.headers['Authorization'] = f"{scheme} {token}"
    
    def set_header(self, key: str, value: str) -> None:
        """Set a default header."""
        self.session.headers[key] = value
    
    def close(self) -> None:
        """Close the session."""
        self.session.close()
