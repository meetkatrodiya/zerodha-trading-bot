#!/usr/bin/env python3
"""
Simple test script to verify API credentials
"""

import os
from dotenv import load_dotenv
from kiteconnect import KiteConnect

# Load environment variables
load_dotenv()

def test_credentials():
    api_key = os.getenv('API_KEY')
    api_secret = os.getenv('API_SECRET')
    
    print("="*60)
    print("TESTING ZERODHA API CREDENTIALS")
    print("="*60)
    
    # Check if credentials are loaded
    if not api_key:
        print("[ERROR] API_KEY not found in .env file")
        return False
        
    if not api_secret:
        print("[ERROR] API_SECRET not found in .env file")
        return False
    
    print(f"[OK] API_KEY loaded: {api_key}")
    print(f"[OK] API_SECRET loaded: {api_secret[:5]}...{api_secret[-5:]} (partially hidden)")
    print(f"[OK] API_SECRET length: {len(api_secret)} characters")
    
    # Test KiteConnect initialization
    try:
        kite = KiteConnect(api_key=api_key)
        login_url = kite.login_url()
        print(f"[OK] KiteConnect initialized successfully")
        print(f"[OK] Login URL generated: {login_url}")
        
        # Now test with a dummy request token to see if we get the same error
        print("\n" + "-"*60)
        print("TESTING AUTHENTICATION FLOW")
        print("-"*60)
        print("Please visit the login URL above and get a request token.")
        print("Enter 'test' to skip the actual authentication test.")
        
        request_token = input("\nEnter request token (or 'test' to skip): ").strip()
        
        if request_token and request_token != 'test':
            try:
                # This should fail if credentials are wrong
                data = kite.generate_session(request_token, api_secret=api_secret)
                print("[OK] Authentication successful!")
                print(f"Access token: {data['access_token']}")
                return True
            except Exception as e:
                print(f"[ERROR] Authentication failed: {e}")
                print("\nThis confirms there's an issue with your credentials.")
                return False
        else:
            print("Skipping authentication test.")
            return True
            
    except Exception as e:
        print(f"[ERROR] Error initializing KiteConnect: {e}")
        return False

if __name__ == "__main__":
    test_credentials()