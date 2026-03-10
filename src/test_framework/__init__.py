"""
Test Automation Framework
A comprehensive Python test automation framework supporting API, UI, Database, and functional testing.
"""

__version__ = "1.0.0"
__author__ = "Your Name"

from test_framework.core.test_case import TestCase, RunLevel
from test_framework.core.test_suite import TestSuite
from test_framework.core.test_step import teststep
from test_framework.config import Configuration

__all__ = [
    "TestCase",
    "TestSuite",
    "teststep",
    "Configuration",
    "RunLevel",
]
