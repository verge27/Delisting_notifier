#!/usr/bin/env python3
"""
Test script to verify the delisting notifier setup.
Run this to check if all components are working correctly.
"""

import sys
import logging
from utils import setup_logging, load_config
from emailer import test_email_configuration

def test_configuration():
    """Test configuration loading."""
    print("🔧 Testing configuration...")
    try:
        config = load_config()
        
        # Check email configuration
        email_section = config['EMAIL']
        required_email_fields = ['smtp_server', 'smtp_port', 'email_from', 'email_to', 'email_password']
        
        missing_fields = []
        for field in required_email_fields:
            if not email_section.get(field):
                missing_fields.append(field)
        
        if missing_fields:
            print(f"❌ Missing email configuration: {', '.join(missing_fields)}")
            return False
        else:
            print("✅ Email configuration looks good")
            return True
            
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False

def test_exchange_imports():
    """Test that all exchange modules can be imported."""
    print("\n📊 Testing exchange module imports...")
    
    exchanges = ['binance', 'bybit', 'okx', 'bitget']
    dexes = ['uniswap', 'pancakeswap']
    
    success = True
    
    for exchange in exchanges:
        try:
            module = __import__(f'exchanges.{exchange}', fromlist=[exchange])
            if hasattr(module, 'check_delistings'):
                print(f"✅ {exchange.capitalize()} module imported successfully")
            else:
                print(f"❌ {exchange.capitalize()} module missing check_delistings function")
                success = False
        except ImportError as e:
            print(f"❌ Failed to import {exchange}: {e}")
            success = False
    
    for dex in dexes:
        try:
            module = __import__(f'dex.{dex}', fromlist=[dex])
            if hasattr(module, 'check_delistings'):
                print(f"✅ {dex.capitalize()} module imported successfully")
            else:
                print(f"❌ {dex.capitalize()} module missing check_delistings function")
                success = False
        except ImportError as e:
            print(f"❌ Failed to import {dex}: {e}")
            success = False
    
    return success

def test_api_connectivity():
    """Test basic API connectivity."""
    print("\n🌐 Testing API connectivity...")
    
    try:
        from exchanges import binance
        result = binance.check_delistings()
        if isinstance(result, list):
            print("✅ Binance API connectivity working")
            return True
        else:
            print("❌ Binance API returned unexpected result")
            return False
    except Exception as e:
        print(f"❌ API connectivity test failed: {e}")
        return False

def test_email_functionality():
    """Test email sending capability."""
    print("\n📧 Testing email functionality...")
    
    try:
        success = test_email_configuration()
        return success
    except Exception as e:
        print(f"❌ Email test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🧪 Delisting Notifier Setup Test")
    print("=" * 40)
    
    # Setup logging
    setup_logging()
    
    tests = [
        ("Configuration", test_configuration),
        ("Module Imports", test_exchange_imports),
        ("API Connectivity", test_api_connectivity),
        ("Email Functionality", test_email_functionality)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
    
    print("\n" + "=" * 40)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Your setup is ready.")
        print("\nNext steps:")
        print("1. Deploy to Railway")
        print("2. Set up cron job with schedule: 0 6 * * *")
        print("3. Monitor the logs for daily execution")
        return 0
    else:
        print("❌ Some tests failed. Please fix the issues before deploying.")
        print("\nCommon fixes:")
        print("- Check your config.ini file")
        print("- Verify email credentials")
        print("- Ensure internet connectivity")
        print("- Install all requirements: pip install -r requirements.txt")
        return 1

if __name__ == "__main__":
    sys.exit(main())