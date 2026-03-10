"""
TestCase - Base class for all test cases.

Provides lifecycle hooks (setup, run, teardown), result tracking,
and multi-tenant filtering capabilities.
"""

import logging
import time
import traceback
from enum import Enum
from typing import Any, Callable, Optional, List
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


class RunLevel(Enum):
    """Defines the execution level of a test case."""
    INTERNAL = "internal"  # Helper test, not executed directly
    RUN = "run"           # Active test to be executed
    SKIP = "skip"         # Skipped test


class TestStatus(Enum):
    """Test execution status."""
    NOT_RUN = "not_run"
    PASSED = "passed"
    FAILED = "failed"
    ERROR = "error"
    SKIPPED = "skipped"


@dataclass
class TestResult:
    """Stores test execution results."""
    status: TestStatus = TestStatus.NOT_RUN
    message: str = ""
    duration: float = 0.0
    steps: List[dict] = field(default_factory=list)
    error: Optional[Exception] = None
    traceback: Optional[str] = None

    @property
    def passed(self) -> bool:
        return self.status == TestStatus.PASSED

    @property
    def failed(self) -> bool:
        return self.status in (TestStatus.FAILED, TestStatus.ERROR)


class TestCase:
    """
    Base test case class with lifecycle hooks.
    
    Attributes:
        name (str): Test case name (defaults to class name)
        title (str): Human-readable test title
        description (str): Test case description
        run_level (RunLevel): Execution level (RUN, SKIP, INTERNAL)
        order (int): Execution order within suite
        tags (list): Tags for filtering tests
        include_tenants (list): Only run for these tenants
        exclude_tenants (list): Skip for these tenants
    
    Lifecycle:
        1. setup() - Called before run()
        2. run() - Main test logic
        3. teardown() - Called after run() (always, even on failure)
    """
    
    # Class attributes for test metadata
    name: str = ""
    title: str = ""
    description: str = ""
    run_level: RunLevel = RunLevel.INTERNAL
    order: int = 0
    tags: List[str] = []
    
    # Multi-tenant filtering
    include_tenants: List[str] = []
    exclude_tenants: List[str] = []
    
    def __init__(self, suite: Optional["TestSuite"] = None):
        """Initialize test case with optional parent suite."""
        self.suite = suite
        self.result = TestResult()
        self.time: dict = {"start": 0, "end": 0}
        self._on_failure_callbacks: List[Callable] = []
        
        # Use class name if name not set
        if not self.name:
            self.name = self.__class__.__name__
    
    @property
    def environment(self):
        """Access environment from parent suite."""
        return self.suite.environment if self.suite else None
    
    @property
    def config(self):
        """Access configuration from parent suite."""
        return self.suite.configuration if self.suite else None
    
    def setup(self) -> None:
        """
        Setup method called before run().
        Override in subclass for test-specific setup.
        """
        pass
    
    def run(self) -> None:
        """
        Main test execution method.
        Override in subclass with test logic.
        """
        raise NotImplementedError("Subclass must implement run() method")
    
    def teardown(self) -> None:
        """
        Teardown method called after run().
        Override in subclass for cleanup.
        Always called, even if run() fails.
        """
        pass
    
    def set_on_failure(self, callback: Callable) -> None:
        """Register a callback to be called on test failure."""
        self._on_failure_callbacks.append(callback)
    
    def _execute_on_failure_callbacks(self) -> None:
        """Execute all registered failure callbacks."""
        for callback in self._on_failure_callbacks:
            try:
                callback()
            except Exception as e:
                logger.warning(f"Failure callback raised exception: {e}")
    
    def execute(self) -> TestResult:
        """
        Execute the test case with full lifecycle.
        
        Returns:
            TestResult: The result of test execution
        """
        logger.info(f"\n{'='*60}")
        logger.info(f"TESTCASE: {self.name}")
        if self.title:
            logger.info(f"Title: {self.title}")
        logger.info(f"{'='*60}")
        
        self.time["start"] = time.time()
        
        try:
            # Setup phase
            logger.debug(f"Running setup for {self.name}")
            self.setup()
            
            # Run phase
            logger.debug(f"Running test {self.name}")
            self.run()
            
            # If we get here without exception, test passed
            self.result.status = TestStatus.PASSED
            self.result.message = "Test passed"
            
        except AssertionError as e:
            self.result.status = TestStatus.FAILED
            self.result.message = str(e)
            self.result.error = e
            self.result.traceback = traceback.format_exc()
            logger.error(f"Test FAILED: {e}")
            self._execute_on_failure_callbacks()
            
        except Exception as e:
            self.result.status = TestStatus.ERROR
            self.result.message = f"Unexpected error: {e}"
            self.result.error = e
            self.result.traceback = traceback.format_exc()
            logger.error(f"Test ERROR: {e}")
            logger.error(traceback.format_exc())
            self._execute_on_failure_callbacks()
            
        finally:
            # Teardown always runs
            try:
                logger.debug(f"Running teardown for {self.name}")
                self.teardown()
            except Exception as e:
                logger.error(f"Teardown failed: {e}")
                if self.result.status == TestStatus.PASSED:
                    self.result.status = TestStatus.ERROR
                    self.result.message = f"Teardown failed: {e}"
            
            self.time["end"] = time.time()
            self.result.duration = self.time["end"] - self.time["start"]
        
        # Log result
        status_icon = "✓" if self.result.passed else "✗"
        logger.info(f"\n{status_icon} {self.name}: {self.result.status.value} ({self.result.duration:.2f}s)")
        
        return self.result
    
    def should_run_for_tenant(self, tenant: str) -> bool:
        """Check if this test should run for the given tenant."""
        if self.include_tenants and tenant not in self.include_tenants:
            return False
        if self.exclude_tenants and tenant in self.exclude_tenants:
            return False
        return True
    
    def __repr__(self) -> str:
        return f"<TestCase: {self.name} ({self.run_level.value})>"
