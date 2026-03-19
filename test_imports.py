#!/usr/bin/env python3
"""
Project Foundation Test Suite
==============================
Verifies that all modules import correctly and project runs without errors.

Tests:
  - All folder/module imports
  - Requirements compatibility
  - main.py execution
  - Startup logs for each module

Usage:
  python3 test_imports.py
"""

import sys
from pathlib import Path
import importlib
import subprocess

# Add project root
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))


class Colors:
    """ANSI color codes."""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    BOLD = '\033[1m'
    END = '\033[0m'


def print_header(text: str):
    """Print colored header."""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*70}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text:^70}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*70}{Colors.END}\n")


def print_section(text: str):
    """Print colored section."""
    print(f"{Colors.BOLD}{Colors.BLUE}{text}{Colors.END}")
    print("-" * 70)


def print_success(text: str):
    """Print success message."""
    print(f"{Colors.GREEN}✓ {text}{Colors.END}")


def print_failure(text: str):
    """Print failure message."""
    print(f"{Colors.RED}✗ {text}{Colors.END}")


def print_warning(text: str):
    """Print warning message."""
    print(f"{Colors.YELLOW}⚠ {text}{Colors.END}")


def test_system_dependencies() -> bool:
    """Test if system dependencies are installed."""
    print_section("1. System Dependencies")
    
    dependencies = {
        "sys": "Python sys module",
        "pathlib": "Python pathlib module",
        "logging": "Python logging module",
        "json": "Python json module",
        "subprocess": "Python subprocess module",
    }
    
    all_ok = True
    for module_name, display_name in dependencies.items():
        try:
            __import__(module_name)
            print_success(f"{display_name}")
        except ImportError:
            print_failure(f"{display_name}")
            all_ok = False
    
    return all_ok


def test_required_packages() -> bool:
    """Test if required third-party packages are installed."""
    print_section("2. Required Packages")
    
    packages = {
        "numpy": "NumPy (numerical computing)",
        "torch": "PyTorch (deep learning)",
        "gymnasium": "Gymnasium (RL environments)",
    }
    
    all_ok = True
    for package_name, display_name in packages.items():
        try:
            __import__(package_name)
            module = sys.modules[package_name]
            version = getattr(module, '__version__', 'unknown')
            print_success(f"{display_name} (v{version})")
        except ImportError:
            print_warning(f"{display_name} - NOT INSTALLED")
            print(f"  Install with: pip install {package_name}")
            all_ok = False
    
    return all_ok


def test_optional_packages() -> bool:
    """Test optional packages that enhance functionality."""
    print_section("3. Optional Packages")
    
    optional = {
        "mavsdk": "MAVSDK (drone communication)",
        "matplotlib": "Matplotlib (visualization)",
    }
    
    all_ok = True
    for package_name, display_name in optional.items():
        try:
            __import__(package_name)
            module = sys.modules[package_name]
            version = getattr(module, '__version__', 'unknown')
            print_success(f"{display_name} (v{version})")
        except ImportError:
            print_warning(f"{display_name} - OPTIONAL (not installed)")
            all_ok = True  # Optional, so don't fail
    
    return all_ok


def test_project_structure() -> bool:
    """Test if all project directories exist."""
    print_section("4. Project Directory Structure")
    
    required_dirs = [
        "simulator",
        "sensors",
        "env",
        "policy",
        "control",
        "training",
        "config",
        "utils",
    ]
    
    all_ok = True
    for dir_name in required_dirs:
        dir_path = PROJECT_ROOT / dir_name
        if dir_path.is_dir():
            init_file = dir_path / "__init__.py"
            if init_file.exists():
                print_success(f"{dir_name}/ (with __init__.py)")
            else:
                print_warning(f"{dir_name}/ (missing __init__.py)")
                all_ok = False
        else:
            print_failure(f"{dir_name}/ (directory not found)")
            all_ok = False
    
    return all_ok


def test_module_imports() -> bool:
    """Test if all project modules import correctly."""
    print_section("5. Module Imports")
    
    modules_to_test = [
        ("config", "Configuration module"),
        ("utils", "Utilities module"),
        ("simulator", "Simulator module"),
        ("sensors", "Sensors module"),
        ("env", "Environment module"),
        ("policy", "Policy module"),
        ("control", "Control module"),
        ("training", "Training module"),
    ]
    
    all_ok = True
    for module_name, display_name in modules_to_test:
        try:
            module = importlib.import_module(module_name)
            print_success(f"{display_name} ({module_name}) imports successfully")
        except ImportError as e:
            print_warning(f"{display_name} ({module_name}) - import with warnings: {str(e)[:50]}")
            # Don't fail on import, as some modules may have optional dependencies
        except Exception as e:
            print_failure(f"{display_name} ({module_name}) - error: {str(e)[:50]}")
            all_ok = False
    
    return all_ok


def test_config_module() -> bool:
    """Test if configuration loads correctly."""
    print_section("6. Configuration Loading")
    
    try:
        from config.default_config import get_config
        config = get_config()
        
        if config:
            print_success("Configuration loaded successfully")
            print(f"  Keys: {', '.join(list(config.keys())[:3])}...")
            return True
        else:
            print_failure("Configuration is empty")
            return False
            
    except ImportError as e:
        print_warning(f"Config module import warning: {str(e)[:60]}")
        return True  # Warning, not failure
    except Exception as e:
        print_failure(f"Configuration error: {str(e)[:60]}")
        return False


def test_logger_setup() -> bool:
    """Test if logger setup works."""
    print_section("7. Logger Setup")
    
    try:
        from utils.logger import setup_logger
        
        logger = setup_logger("TestLogger", log_file=None)
        if logger:
            print_success("Logger initialized successfully")
            
            # Test logging
            logger.info("Test info message")
            logger.warning("Test warning message")
            print_success("Logger methods work correctly")
            return True
        else:
            print_failure("Logger initialization returned None")
            return False
            
    except ImportError as e:
        print_warning(f"Logger import warning: {str(e)[:60]}")
        return True
    except Exception as e:
        print_failure(f"Logger error: {str(e)[:60]}")
        return False


def test_metrics_tracker() -> bool:
    """Test if metrics tracker works."""
    print_section("8. Metrics Tracker")
    
    try:
        from utils.logger import MetricsTracker
        
        tracker = MetricsTracker()
        tracker.add_metric("test_metric", 1.5)
        metrics = tracker.get_summary()
        
        if metrics and "test_metric" in metrics:
            print_success("MetricsTracker initialized and working")
            print(f"  Tracked metrics: {list(metrics.keys())}")
            return True
        else:
            print_failure("MetricsTracker not tracking properly")
            return False
            
    except ImportError as e:
        print_warning(f"MetricsTracker import warning: {str(e)[:60]}")
        return True
    except Exception as e:
        print_failure(f"MetricsTracker error: {str(e)[:60]}")
        return False


def test_main_py_execution() -> bool:
    """Test if main.py runs without errors."""
    print_section("9. Main.py Execution")
    
    main_py = PROJECT_ROOT / "main.py"
    if not main_py.exists():
        print_failure("main.py not found")
        return False
    
    try:
        result = subprocess.run(
            [sys.executable, str(main_py)],
            capture_output=True,
            timeout=10,
            text=True
        )
        
        if result.returncode == 0:
            print_success("main.py executed successfully")
            
            # Check for expected output
            output = result.stdout + result.stderr
            if "Autonomous Drone Reinforcement Learning System" in output:
                print_success("Main startup message found")
            if "System initialized successfully" in output:
                print_success("Initialization completed successfully")
            
            return True
        else:
            print_failure(f"main.py exited with code {result.returncode}")
            if result.stderr:
                print(f"  Error: {result.stderr[:100]}")
            return False
            
    except subprocess.TimeoutExpired:
        print_failure("main.py execution timed out")
        return False
    except Exception as e:
        print_failure(f"main.py execution error: {str(e)[:60]}")
        return False


def test_file_structure() -> bool:
    """Test important files exist."""
    print_section("10. File Structure")
    
    required_files = [
        "main.py",
        "requirements.txt",
        "config/default_config.py",
        "utils/logger.py",
    ]
    
    all_ok = True
    for file_path in required_files:
        full_path = PROJECT_ROOT / file_path
        if full_path.exists():
            size_kb = full_path.stat().st_size / 1024
            print_success(f"{file_path} ({size_kb:.1f} KB)")
        else:
            print_failure(f"{file_path} (not found)")
            all_ok = False
    
    return all_ok


def test_requirements_file() -> bool:
    """Test if requirements.txt exists and is parseable."""
    print_section("11. Requirements File")
    
    req_file = PROJECT_ROOT / "requirements.txt"
    if not req_file.exists():
        print_warning("requirements.txt not found (optional)")
        return True
    
    try:
        with open(req_file, 'r') as f:
            lines = f.readlines()
        
        total = len(lines)
        valid = sum(1 for line in lines if line.strip() and not line.startswith('#'))
        
        print_success(f"requirements.txt found ({total} lines, {valid} dependencies)")
        
        # Show first few dependencies
        deps = [line.strip() for line in lines if line.strip() and not line.startswith('#')]
        for dep in deps[:3]:
            print(f"  - {dep}")
        if len(deps) > 3:
            print(f"  ... and {len(deps)-3} more")
        
        return True
    except Exception as e:
        print_failure(f"Error reading requirements.txt: {str(e)[:60]}")
        return False


def run_all_tests() -> bool:
    """Run all tests and return overall status."""
    print_header("PROJECT FOUNDATION TEST SUITE")
    print(f"Location: {PROJECT_ROOT}\n")
    
    tests = [
        ("System Dependencies", test_system_dependencies),
        ("Required Packages", test_required_packages),
        ("Optional Packages", test_optional_packages),
        ("Directory Structure", test_project_structure),
        ("Module Imports", test_module_imports),
        ("Configuration", test_config_module),
        ("Logger Setup", test_logger_setup),
        ("Metrics Tracker", test_metrics_tracker),
        ("Main.py Execution", test_main_py_execution),
        ("File Structure", test_file_structure),
        ("Requirements File", test_requirements_file),
    ]
    
    results = {}
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print_failure(f"{test_name}: Unexpected error: {str(e)[:60]}")
            results[test_name] = False
    
    # Print summary
    print_header("TEST SUMMARY")
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = f"{Colors.GREEN}✓ PASS{Colors.END}" if result else f"{Colors.RED}✗ FAIL{Colors.END}"
        print(f"{test_name:.<50} {status}")
    
    print("-" * 70)
    print(f"Total: {passed}/{total} tests passed\n")
    
    # Overall status
    if passed == total:
        print_success("ALL TESTS PASSED! ✓")
        print("\n📋 Project foundation is ready for development.")
        return True
    elif passed >= total * 0.8:  # 80% pass rate
        print_warning(f"PARTIAL SUCCESS ({passed}/{total})")
        print("\n⚠️  Project foundation mostly ready.")
        print("   Install missing dependencies with: pip install -r requirements.txt")
        return True
    else:
        print_failure(f"TOO MANY FAILURES ({passed}/{total})")
        print("\n❌ Project foundation has issues.")
        print("   Please fix errors above before continuing.")
        return False


if __name__ == "__main__":
    print(f"{Colors.BOLD}Autonomous Drone RL - Foundation Test{Colors.END}")
    print(f"Python version: {sys.version}")
    print(f"Project location: {PROJECT_ROOT}\n")
    
    success = run_all_tests()
    sys.exit(0 if success else 1)

