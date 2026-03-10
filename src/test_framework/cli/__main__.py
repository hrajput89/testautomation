"""
CLI entry point.
"""

import argparse
import sys
import logging

from test_framework.core.test_runner import TestRunner
from test_framework.config import Configuration
from test_framework.utils.logger import setup_logging


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Test Automation Framework CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # Run command
    run_parser = subparsers.add_parser("run", help="Run tests")
    run_parser.add_argument(
        "config",
        help="Configuration file path"
    )
    run_parser.add_argument(
        "--test-cases", "-t",
        nargs="+",
        help="Specific test cases to run"
    )
    run_parser.add_argument(
        "--tags",
        nargs="+",
        help="Filter tests by tags"
    )
    run_parser.add_argument(
        "--fail-fast", "-f",
        action="store_true",
        help="Stop on first failure"
    )
    run_parser.add_argument(
        "--log-level", "-l",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Log level"
    )
    
    # Discover command
    discover_parser = subparsers.add_parser("discover", help="Discover tests")
    discover_parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Path to search for tests"
    )
    discover_parser.add_argument(
        "--pattern", "-p",
        default="test_*.py",
        help="File pattern to match"
    )
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    if args.command == "run":
        run_tests(args)
    elif args.command == "discover":
        discover_tests(args)


def run_tests(args):
    """Run tests from configuration."""
    setup_logging(level=args.log_level)
    logger = logging.getLogger(__name__)
    
    logger.info(f"Running tests from: {args.config}")
    
    try:
        runner = TestRunner()
        result = runner.run_from_config(
            args.config,
            test_names=args.test_cases,
            tags=args.tags,
            fail_fast=args.fail_fast
        )
        
        runner.exit()
        
    except Exception as e:
        logger.error(f"Test execution failed: {e}")
        sys.exit(1)


def discover_tests(args):
    """Discover available tests."""
    from test_framework.core.test_loader import TestLoader
    
    setup_logging(level="INFO")
    logger = logging.getLogger(__name__)
    
    loader = TestLoader(args.path)
    test_files = loader.discover_tests(pattern=args.pattern)
    
    print(f"\nDiscovered {len(test_files)} test file(s):\n")
    for f in test_files:
        print(f"  {f}")


if __name__ == "__main__":
    main()
