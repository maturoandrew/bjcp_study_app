#!/usr/bin/env python3
"""
BJCP Study App Launcher
Simple launcher script that checks dependencies and runs the main application.
"""

import sys
import subprocess
import importlib.util

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 7):
        print("❌ Error: Python 3.7 or higher is required.")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True

def check_tkinter():
    """Check if tkinter is available"""
    try:
        import tkinter
        print("✅ tkinter is available")
        return True
    except ImportError:
        print("❌ Error: tkinter is not available.")
        print("On Ubuntu/Debian, install with: sudo apt-get install python3-tk")
        print("On macOS with Homebrew: brew install python-tk")
        print("On Windows, tkinter should be included with Python.")
        return False

def check_json():
    """Check if json module is available"""
    try:
        import json
        print("✅ json module is available")
        return True
    except ImportError:
        print("❌ Error: json module is not available.")
        return False

def check_sqlite3():
    """Check if sqlite3 module is available"""
    try:
        import sqlite3
        print("✅ sqlite3 module is available")
        return True
    except ImportError:
        print("❌ Error: sqlite3 module is not available.")
        return False

def check_styles_file():
    """Check if styles.json exists"""
    import os
    if os.path.exists('styles.json'):
        print("✅ styles.json found")
        return True
    else:
        print("❌ Error: styles.json not found in current directory.")
        print("Please ensure styles.json is in the same directory as this script.")
        return False

def main():
    """Main launcher function"""
    print("🚀 BJCP Study App Launcher")
    print("=" * 40)
    
    # Check all requirements
    checks = [
        check_python_version(),
        check_tkinter(),
        check_json(),
        check_sqlite3(),
        check_styles_file()
    ]
    
    if not all(checks):
        print("\n❌ Some requirements are not met. Please fix the issues above.")
        sys.exit(1)
    
    print("\n✅ All requirements met! Starting BJCP Study App...")
    print("=" * 40)
    
    try:
        # Import and run the main application
        from bjcp_study_app import main as run_app
        run_app()
    except ImportError as e:
        print(f"❌ Error importing main application: {e}")
        print("Please ensure bjcp_study_app.py is in the same directory.")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error running application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 