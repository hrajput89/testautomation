"""
TestLoader - Discovers and loads test modules dynamically.
"""

import importlib
import importlib.util
import logging
import os
import sys
from pathlib import Path
from typing import List, Optional, Type

from test_framework.core.test_suite import TestSuite
from test_framework.core.test_case import TestCase

logger = logging.getLogger(__name__)


class TestLoader:
    """
    Discovers and loads test modules.
    
    Supports loading from:
    - Python module paths (e.g., "tests.api.test_users")
    - File paths (e.g., "tests/api/test_users.py")
    - Directories (discovers all test files)
    """
    
    def __init__(self, base_path: Optional[str] = None):
        """
        Initialize loader.
        
        Args:
            base_path: Base directory for test discovery
        """
        self.base_path = Path(base_path) if base_path else Path.cwd()
    
    def load_module(self, module_path: str) -> object:
        """
        Load a Python module by path.
        
        Args:
            module_path: Either a dotted module path or file path
        
        Returns:
            Loaded module object
        """
        # Check if it's a file path
        if module_path.endswith('.py') or os.path.exists(module_path):
            return self._load_from_file(module_path)
        
        # Otherwise treat as module path
        return self._load_from_module_path(module_path)
    
    def _load_from_file(self, file_path: str) -> object:
        """Load module from file path."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Test file not found: {file_path}")
        
        module_name = path.stem
        spec = importlib.util.spec_from_file_location(module_name, path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
        
        logger.debug(f"Loaded module from file: {file_path}")
        return module
    
    def _load_from_module_path(self, module_path: str) -> object:
        """Load module from dotted path."""
        try:
            module = importlib.import_module(module_path)
            logger.debug(f"Loaded module: {module_path}")
            return module
        except ImportError as e:
            raise ImportError(f"Failed to import module {module_path}: {e}")
    
    def get_test_suite(self, module) -> Optional[Type[TestSuite]]:
        """
        Extract TestSuite class from module.
        
        Args:
            module: Loaded Python module
        
        Returns:
            TestSuite class or None
        """
        for name in dir(module):
            obj = getattr(module, name)
            if (isinstance(obj, type) and 
                issubclass(obj, TestSuite) and 
                obj is not TestSuite):
                logger.debug(f"Found TestSuite: {name}")
                return obj
        
        logger.warning(f"No TestSuite found in module {module.__name__}")
        return None
    
    def get_test_cases(self, module) -> List[Type[TestCase]]:
        """
        Extract all TestCase classes from module.
        
        Args:
            module: Loaded Python module
        
        Returns:
            List of TestCase classes
        """
        test_cases = []
        for name in dir(module):
            obj = getattr(module, name)
            if (isinstance(obj, type) and 
                issubclass(obj, TestCase) and 
                obj is not TestCase):
                test_cases.append(obj)
                logger.debug(f"Found TestCase: {name}")
        
        return test_cases
    
    def discover_tests(self, 
                       directory: Optional[str] = None,
                       pattern: str = "test_*.py") -> List[Path]:
        """
        Discover test files in a directory.
        
        Args:
            directory: Directory to search (defaults to base_path)
            pattern: File pattern to match
        
        Returns:
            List of test file paths
        """
        search_dir = Path(directory) if directory else self.base_path
        
        if not search_dir.exists():
            raise FileNotFoundError(f"Directory not found: {search_dir}")
        
        test_files = list(search_dir.rglob(pattern))
        logger.info(f"Discovered {len(test_files)} test files in {search_dir}")
        
        return test_files
