"""
TestRunner - Orchestrates test execution from configuration.
"""

import logging
import sys
from typing import Optional, List, Dict, Any

from test_framework.core.test_loader import TestLoader
from test_framework.core.test_suite import TestSuite, SuiteResult
from test_framework.config import Configuration

logger = logging.getLogger(__name__)


class TestRunner:
    """
    Test runner that orchestrates test execution.
    
    Manages:
    - Configuration loading
    - Test suite discovery and instantiation
    - Environment setup
    - Test execution and result aggregation
    """
    
    def __init__(self, config: Optional[Configuration] = None):
        """
        Initialize runner.
        
        Args:
            config: Configuration object (created if not provided)
        """
        self.config = config or Configuration()
        self.loader = TestLoader()
        self.results: List[SuiteResult] = []
    
    def run_suite(self,
                  suite_class: type,
                  test_names: Optional[List[str]] = None,
                  tags: Optional[List[str]] = None,
                  fail_fast: bool = False) -> SuiteResult:
        """
        Run a single test suite.
        
        Args:
            suite_class: TestSuite class to run
            test_names: Specific test names to run
            tags: Filter tests by tags
            fail_fast: Stop on first failure
        
        Returns:
            SuiteResult with test results
        """
        # Get tenant from config if available
        tenant = self.config.get("environment.tenant")
        
        # Create suite instance with configuration
        suite = suite_class(
            configuration=self.config,
            environment=None  # Environment is set up in suite.setup()
        )
        
        # Run the suite
        result = suite.run(
            test_names=test_names,
            tags=tags,
            tenant=tenant,
            fail_fast=fail_fast
        )
        
        self.results.append(result)
        return result
    
    def run_from_config(self, config_file: str, **kwargs) -> SuiteResult:
        """
        Run tests using a configuration file.
        
        Args:
            config_file: Path to YAML configuration file
            **kwargs: Additional options (test_names, tags, fail_fast)
        
        Returns:
            SuiteResult with test results
        """
        # Load configuration
        self.config = Configuration(config_file)
        
        # Get test suite from config
        suite_path = self.config.get("environment.testsuite")
        if not suite_path:
            raise ValueError("No testsuite specified in configuration")
        
        # Load the suite
        module = self.loader.load_module(suite_path)
        suite_class = self.loader.get_test_suite(module)
        
        if not suite_class:
            raise ValueError(f"No TestSuite found in {suite_path}")
        
        return self.run_suite(suite_class, **kwargs)
    
    def run_from_module(self, module_path: str, **kwargs) -> SuiteResult:
        """
        Run tests from a module path.
        
        Args:
            module_path: Python module path or file path
            **kwargs: Additional options
        
        Returns:
            SuiteResult with test results
        """
        module = self.loader.load_module(module_path)
        suite_class = self.loader.get_test_suite(module)
        
        if not suite_class:
            raise ValueError(f"No TestSuite found in {module_path}")
        
        return self.run_suite(suite_class, **kwargs)
    
    def get_exit_code(self) -> int:
        """
        Get exit code based on test results.
        
        Returns:
            0 if all tests passed, 1 otherwise
        """
        for result in self.results:
            if not result.all_passed:
                return 1
        return 0
    
    def exit(self) -> None:
        """Exit with appropriate code based on results."""
        sys.exit(self.get_exit_code())
