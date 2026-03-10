"""
TestStep - Assertion library with rich comparison operators.

Provides readable assertions with detailed logging and multiple operators.
"""

import logging
from typing import Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class StepResult:
    """Result of a single test step."""
    statement: str
    actual: Any
    expected: Any
    operator: str
    passed: bool
    timestamp: datetime = field(default_factory=datetime.now)
    message: str = ""


class AssertionError(Exception):
    """Custom assertion error with detailed information."""
    def __init__(self, message: str, actual: Any = None, expected: Any = None, operator: str = None):
        self.actual = actual
        self.expected = expected
        self.operator = operator
        super().__init__(message)


class teststep:
    """
    Test step assertion library.
    
    Provides a readable assertion API with multiple operators:
        ==  : Equal
        !=  : Not equal
        >   : Greater than
        <   : Less than
        >=  : Greater than or equal
        <=  : Less than or equal
        in  : Value in collection
        not in : Value not in collection
        contains : Collection contains value
        not contains : Collection does not contain value
        is  : Identity check
        is not : Not identity check
        matches : Regex match
        isinstance : Type check
    
    Usage:
        teststep.must("Check response code", response.status_code, '==', 200)
        teststep.must("Verify item in list", item, 'in', items_list)
        teststep.should("Optional check", value, '>', 0)  # Non-fatal assertion
    """
    
    # Store step history for reporting
    _steps: list = []
    
    # Operator mapping
    OPERATORS = {
        '==': lambda a, e: a == e,
        '!=': lambda a, e: a != e,
        '>': lambda a, e: a > e,
        '<': lambda a, e: a < e,
        '>=': lambda a, e: a >= e,
        '<=': lambda a, e: a <= e,
        'in': lambda a, e: a in e,
        'not in': lambda a, e: a not in e,
        'contains': lambda a, e: e in a,
        'not contains': lambda a, e: e not in a,
        'is': lambda a, e: a is e,
        'is not': lambda a, e: a is not e,
        'is None': lambda a, e: a is None,
        'is not None': lambda a, e: a is not None,
        'isinstance': lambda a, e: isinstance(a, e),
        'startswith': lambda a, e: str(a).startswith(str(e)),
        'endswith': lambda a, e: str(a).endswith(str(e)),
        'matches': lambda a, e: bool(__import__('re').match(e, str(a))),
        'is True': lambda a, e: a is True,
        'is False': lambda a, e: a is False,
        'is truthy': lambda a, e: bool(a),
        'is falsy': lambda a, e: not bool(a),
    }
    
    @classmethod
    def must(cls, statement: str, actual: Any, operator: str, expected: Any = None) -> StepResult:
        """
        Assert a condition that must be true. Raises AssertionError on failure.
        
        Args:
            statement: Human-readable description of what's being checked
            actual: The actual value to check
            operator: The comparison operator
            expected: The expected value (not needed for unary operators)
        
        Returns:
            StepResult on success
            
        Raises:
            AssertionError on failure
        """
        result = cls._evaluate(statement, actual, operator, expected)
        
        if result.passed:
            logger.info(f"  ✓ PASS: {statement}")
            logger.debug(f"    Actual: {actual} {operator} Expected: {expected}")
        else:
            logger.error(f"  ✗ FAIL: {statement}")
            logger.error(f"    Actual: {actual}")
            logger.error(f"    Expected: {operator} {expected}")
            raise AssertionError(
                f"Assertion failed: {statement}\n"
                f"  Actual: {actual}\n"
                f"  Expected: {operator} {expected}",
                actual=actual,
                expected=expected,
                operator=operator
            )
        
        cls._steps.append(result)
        return result
    
    @classmethod
    def should(cls, statement: str, actual: Any, operator: str, expected: Any = None) -> StepResult:
        """
        Assert a condition that should be true. Logs warning on failure but doesn't raise.
        
        Same signature as must() but non-fatal.
        """
        result = cls._evaluate(statement, actual, operator, expected)
        
        if result.passed:
            logger.info(f"  ✓ PASS: {statement}")
        else:
            logger.warning(f"  ⚠ SOFT FAIL: {statement}")
            logger.warning(f"    Actual: {actual}")
            logger.warning(f"    Expected: {operator} {expected}")
        
        cls._steps.append(result)
        return result
    
    @classmethod
    def _evaluate(cls, statement: str, actual: Any, operator: str, expected: Any) -> StepResult:
        """Evaluate an assertion and return the result."""
        if operator not in cls.OPERATORS:
            raise ValueError(f"Unknown operator: {operator}. Valid operators: {list(cls.OPERATORS.keys())}")
        
        try:
            passed = cls.OPERATORS[operator](actual, expected)
        except Exception as e:
            passed = False
            logger.error(f"Error evaluating assertion: {e}")
        
        return StepResult(
            statement=statement,
            actual=actual,
            expected=expected,
            operator=operator,
            passed=passed
        )
    
    @classmethod
    def info(cls, message: str) -> None:
        """Log an informational message during test execution."""
        logger.info(f"  ℹ {message}")
    
    @classmethod
    def debug(cls, message: str) -> None:
        """Log a debug message during test execution."""
        logger.debug(f"  🔍 {message}")
    
    @classmethod
    def clear_steps(cls) -> None:
        """Clear the step history."""
        cls._steps = []
    
    @classmethod
    def get_steps(cls) -> list:
        """Get all recorded steps."""
        return cls._steps.copy()


# Alias for convenience
step = teststep
