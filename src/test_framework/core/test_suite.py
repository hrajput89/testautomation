"""
TestSuite - Orchestrates test collection and execution.

Groups related test cases and provides shared setup/teardown.
"""

import logging
import time
from typing import List, Optional, Type, Dict, Any
from dataclasses import dataclass, field

from test_framework.core.test_case import TestCase, RunLevel, TestResult, TestStatus

logger = logging.getLogger(__name__)


@dataclass
class SuiteResult:
    """Results for entire test suite execution."""
    name: str
    total: int = 0
    passed: int = 0
    failed: int = 0
    errors: int = 0
    skipped: int = 0
    duration: float = 0.0
    test_results: Dict[str, TestResult] = field(default_factory=dict)
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate as percentage."""
        if self.total == 0:
            return 0.0
        return (self.passed / self.total) * 100
    
    @property
    def all_passed(self) -> bool:
        """Check if all tests passed."""
        return self.failed == 0 and self.errors == 0


class TestSuite:
    """
    Test suite orchestrator.
    
    Groups related test cases and manages:
    - Test discovery and filtering
    - Shared environment and configuration
    - Suite-level setup/teardown
    - Result aggregation
    
    Attributes:
        name (str): Suite name (defaults to class name)
        description (str): Suite description
        testcases (list): List of TestCase classes to run
        tags (list): Tags for filtering suites
    
    Usage:
        class MyTestSuite(TestSuite):
            name = "My API Tests"
            testcases = [TestLogin, TestDashboard, TestLogout]
            
            def setup(self):
                self.api_client = ApiClient(self.config.api_url)
            
            def teardown(self):
                self.api_client.close()
    """
    
    # Class attributes
    name: str = ""
    description: str = ""
    testcases: List[Type[TestCase]] = []
    tags: List[str] = []
    
    def __init__(self, configuration=None, environment=None):
        """
        Initialize test suite.
        
        Args:
            configuration: Configuration object with settings
            environment: Environment object with clients/targets
        """
        self.configuration = configuration
        self.environment = environment
        self.result = SuiteResult(name=self.name or self.__class__.__name__)
        self._test_instances: List[TestCase] = []
        
        if not self.name:
            self.name = self.__class__.__name__
    
    def setup(self) -> None:
        """
        Suite-level setup called before any tests run.
        Override in subclass for suite-specific setup.
        """
        pass
    
    def teardown(self) -> None:
        """
        Suite-level teardown called after all tests complete.
        Override in subclass for cleanup.
        """
        pass
    
    def _create_test_instances(self) -> List[TestCase]:
        """Create instances of all test case classes."""
        instances = []
        for test_class in self.testcases:
            if not isinstance(test_class, type) or not issubclass(test_class, TestCase):
                logger.warning(f"Skipping {test_class}: not a valid TestCase class")
                continue
            
            instance = test_class(suite=self)
            instances.append(instance)
        
        # Sort by order attribute
        instances.sort(key=lambda tc: tc.order)
        return instances
    
    def _filter_tests(self, 
                      test_names: Optional[List[str]] = None,
                      tags: Optional[List[str]] = None,
                      tenant: Optional[str] = None) -> List[TestCase]:
        """
        Filter test instances based on criteria.
        
        Args:
            test_names: Specific test names to run
            tags: Only run tests with these tags
            tenant: Current tenant for multi-tenant filtering
        """
        filtered = []
        
        for test in self._test_instances:
            # Skip internal tests
            if test.run_level == RunLevel.INTERNAL:
                continue
            
            # Skip explicitly skipped tests
            if test.run_level == RunLevel.SKIP:
                logger.info(f"Skipping {test.name}: marked as SKIP")
                continue
            
            # Filter by name
            if test_names and test.name not in test_names:
                continue
            
            # Filter by tags
            if tags and not any(tag in test.tags for tag in tags):
                continue
            
            # Filter by tenant
            if tenant and not test.should_run_for_tenant(tenant):
                logger.info(f"Skipping {test.name}: excluded for tenant {tenant}")
                continue
            
            filtered.append(test)
        
        return filtered
    
    def run(self,
            test_names: Optional[List[str]] = None,
            tags: Optional[List[str]] = None,
            tenant: Optional[str] = None,
            fail_fast: bool = False) -> SuiteResult:
        """
        Execute the test suite.
        
        Args:
            test_names: Specific test names to run (runs all if None)
            tags: Only run tests with these tags
            tenant: Current tenant for multi-tenant filtering
            fail_fast: Stop on first failure if True
        
        Returns:
            SuiteResult with aggregated results
        """
        start_time = time.time()
        
        logger.info(f"\n{'#'*60}")
        logger.info(f"# TESTSUITE: {self.name}")
        if self.description:
            logger.info(f"# {self.description}")
        logger.info(f"{'#'*60}\n")
        
        # Create test instances
        self._test_instances = self._create_test_instances()
        
        # Filter tests
        tests_to_run = self._filter_tests(test_names, tags, tenant)
        self.result.total = len(tests_to_run)
        
        if not tests_to_run:
            logger.warning("No tests to run!")
            return self.result
        
        logger.info(f"Running {len(tests_to_run)} test(s)...\n")
        
        try:
            # Suite setup
            logger.debug("Running suite setup")
            self.setup()
            
            # Execute tests
            for test in tests_to_run:
                result = test.execute()
                self.result.test_results[test.name] = result
                
                # Update counters
                if result.status == TestStatus.PASSED:
                    self.result.passed += 1
                elif result.status == TestStatus.FAILED:
                    self.result.failed += 1
                elif result.status == TestStatus.ERROR:
                    self.result.errors += 1
                elif result.status == TestStatus.SKIPPED:
                    self.result.skipped += 1
                
                # Fail fast
                if fail_fast and result.failed:
                    logger.warning("Fail fast enabled - stopping execution")
                    break
        
        finally:
            # Suite teardown always runs
            try:
                logger.debug("Running suite teardown")
                self.teardown()
            except Exception as e:
                logger.error(f"Suite teardown failed: {e}")
        
        self.result.duration = time.time() - start_time
        self._log_summary()
        
        return self.result
    
    def _log_summary(self) -> None:
        """Log test suite summary."""
        logger.info(f"\n{'='*60}")
        logger.info(f"SUITE SUMMARY: {self.name}")
        logger.info(f"{'='*60}")
        logger.info(f"  Total:   {self.result.total}")
        logger.info(f"  Passed:  {self.result.passed} ✓")
        logger.info(f"  Failed:  {self.result.failed} ✗")
        logger.info(f"  Errors:  {self.result.errors} ⚠")
        logger.info(f"  Skipped: {self.result.skipped} ○")
        logger.info(f"  Duration: {self.result.duration:.2f}s")
        logger.info(f"  Success Rate: {self.result.success_rate:.1f}%")
        logger.info(f"{'='*60}\n")
    
    def __repr__(self) -> str:
        return f"<TestSuite: {self.name} ({len(self.testcases)} tests)>"
