#!/usr/bin/env python3
"""
Simple test script to verify the BJCP Study App can load without errors.
"""

import json
import sys

def test_styles_loading():
    """Test if styles.json can be loaded and parsed"""
    try:
        with open('styles.json', 'r', encoding='utf-8') as f:
            styles = json.load(f)
        
        print(f"✅ Successfully loaded {len(styles)} beer styles")
        
        # Check for common data issues
        issues = []
        for i, style in enumerate(styles):
            if not style.get('name'):
                issues.append(f"Style {i}: Missing name")
            if not style.get('category'):
                issues.append(f"Style {i}: Missing category")
            if not style.get('overallimpression'):
                issues.append(f"Style {i}: Missing overall impression")
        
        if issues:
            print(f"⚠️  Found {len(issues)} potential data issues:")
            for issue in issues[:5]:  # Show first 5 issues
                print(f"   {issue}")
            if len(issues) > 5:
                print(f"   ... and {len(issues) - 5} more")
        else:
            print("✅ No obvious data issues found")
        
        return True
        
    except FileNotFoundError:
        print("❌ Error: styles.json not found")
        return False
    except json.JSONDecodeError as e:
        print(f"❌ Error: Invalid JSON in styles.json: {e}")
        return False
    except Exception as e:
        print(f"❌ Error loading styles.json: {e}")
        return False

def test_imports():
    """Test if all required modules can be imported"""
    required_modules = ['tkinter', 'json', 'random', 'datetime', 'sqlite3', 're']
    
    for module in required_modules:
        try:
            __import__(module)
            print(f"✅ {module} module available")
        except ImportError as e:
            print(f"❌ {module} module not available: {e}")
            return False
    
    return True

def main():
    """Run all tests"""
    print("🧪 Testing BJCP Study App Components")
    print("=" * 40)
    
    # Test imports
    print("\n1. Testing module imports...")
    imports_ok = test_imports()
    
    # Test styles loading
    print("\n2. Testing styles.json loading...")
    styles_ok = test_styles_loading()
    
    # Summary
    print("\n" + "=" * 40)
    if imports_ok and styles_ok:
        print("✅ All tests passed! The app should work correctly.")
        print("\nYou can now run the app with:")
        print("  python bjcp_study_app.py")
    else:
        print("❌ Some tests failed. Please fix the issues above.")
        sys.exit(1)

if __name__ == "__main__":
    main() 