#!/usr/bin/env python3
"""
Zerodha Trading Bot - Main Script
==================================

This script provides a complete trading bot for Zerodha Kite API.
Features:
- Automated trading at scheduled times
- Stop-loss and target management
- Risk management with daily order limits
- Dry run mode for testing
- Comprehensive logging

Usage:
    python main.py

Author: Trading Bot
Date: November 2025
"""

import sys
import os
import logging
import argparse
from datetime import datetime
import pytz

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from auth import ZerodhaAuth
from trading_scheduler import TradingScheduler
from config import Config

class ZerodhaTradingBot:
    """Main trading bot class"""
    
    def __init__(self):
        self.config = Config()
        self.setup_logging()
        self.logger = logging.getLogger(__name__)
        
    def setup_logging(self):
        """Setup comprehensive logging"""
        log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        
        # Create logs directory if it doesn't exist
        if not os.path.exists('logs'):
            os.makedirs('logs')
        
        # Configure logging
        logging.basicConfig(
            level=logging.INFO,
            format=log_format,
            handlers=[
                logging.FileHandler('logs/trading_bot.log'),
                logging.FileHandler('logs/trading_bot_detailed.log'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        # Set different log levels for detailed log
        detailed_handler = logging.FileHandler('logs/trading_bot_detailed.log')
        detailed_handler.setLevel(logging.DEBUG)
        detailed_formatter = logging.Formatter(log_format)
        detailed_handler.setFormatter(detailed_formatter)
        
        root_logger = logging.getLogger()
        root_logger.addHandler(detailed_handler)
    
    def check_prerequisites(self):
        """Check if all prerequisites are met"""
        self.logger.info("Checking prerequisites...")
        
        try:
            # Validate configuration
            self.config.validate_config()
            self.logger.info("[OK] Configuration validated")
            
            # Check if API credentials are set
            if not self.config.API_KEY or self.config.API_KEY == 'your_api_key_here':
                self.logger.error("[ERROR] API_KEY not set in .env file")
                return False
                
            if not self.config.API_SECRET or self.config.API_SECRET == 'your_secret_key_here':
                self.logger.error("[ERROR] API_SECRET not set in .env file")
                return False
            
            self.logger.info("[OK] API credentials are set")
            
            # Test authentication
            auth = ZerodhaAuth()
            if self.config.ACCESS_TOKEN and self.config.ACCESS_TOKEN != 'your_access_token_here':
                try:
                    kite = auth.authenticate_with_access_token()
                    profile = kite.profile()
                    self.logger.info(f"[OK] Authentication successful for: {profile['user_name']}")
                except Exception as e:
                    self.logger.warning(f"[WARNING] Authentication failed: {e}")
                    self.logger.info("You may need to complete the authentication flow")
            else:
                self.logger.warning("[WARNING] ACCESS_TOKEN not set. You'll need to complete authentication flow")
            
            return True
            
        except Exception as e:
            self.logger.error(f"[ERROR] Prerequisites check failed: {e}")
            return False
    
    def setup_authentication(self):
        """Guide user through authentication setup"""
        print("\n" + "="*60)
        print("ZERODHA AUTHENTICATION SETUP")
        print("="*60)
        
        auth = ZerodhaAuth()
        
        print("\nStep 1: Get Login URL")
        login_url = auth.get_login_url()
        print(f"Please visit this URL to login: {login_url}")
        print("\nAfter logging in, you will be redirected to a URL that looks like:")
        print("https://example.com/callback?request_token=XXXXXX&action=login&status=success")
        
        request_token = input("\nStep 2: Enter the request_token from the redirect URL: ").strip()
        
        if request_token:
            try:
                access_token = auth.generate_session(request_token)
                print(f"\n[OK] Authentication successful!")
                print(f"Access token: {access_token}")
                print("Access token has been saved to .env file")
                return True
            except Exception as e:
                print(f"[ERROR] Authentication failed: {e}")
                return False
        else:
            print("[ERROR] No request token provided")
            return False
    
    def display_current_config(self):
        """Display current configuration"""
        print("\n" + "="*60)
        print("CURRENT CONFIGURATION")
        print("="*60)
        
        print(f"Trading Symbol: {self.config.TRADING_SYMBOL}")
        print(f"Exchange: {self.config.EXCHANGE}")
        print(f"Product: {self.config.PRODUCT}")
        print(f"Order Type: {self.config.ORDER_TYPE}")
        if self.config.ORDER_TYPE == 'LIMIT' and self.config.LIMIT_PRICE > 0:
            print(f"Limit Price: {self.config.LIMIT_PRICE}")
        print(f"Quantity: {self.config.QUANTITY}")
        print(f"Trade Time: {self.config.TRADE_TIME}")
        print(f"Timezone: {self.config.TIMEZONE}")
        print(f"Dry Run: {self.config.DRY_RUN}")
        print(f"Max Orders/Day: {self.config.MAX_ORDERS_PER_DAY}")
        print(f"Stop Loss %: {self.config.STOP_LOSS_PERCENTAGE}")
        print(f"Target %: {self.config.TARGET_PERCENTAGE}")
        
        if self.config.DRY_RUN:
            print("\n[WARNING] DRY RUN MODE is ENABLED - No real trades will be executed")
        else:
            print("\n[ALERT] LIVE TRADING MODE - Real trades will be executed!")
    
    def run_scheduler(self):
        """Run the trading scheduler"""
        self.logger.info("Starting Zerodha Trading Bot...")
        
        if not self.check_prerequisites():
            self.logger.error("Prerequisites check failed. Please fix the issues and try again.")
            return False
        
        self.display_current_config()
        
        # Start scheduler
        scheduler = TradingScheduler()
        scheduler.start_scheduler()
    
    def run_test_trade(self):
        """Run a test trade immediately"""
        self.logger.info("Running test trade...")
        
        if not self.check_prerequisites():
            self.logger.error("Prerequisites check failed. Please fix the issues and try again.")
            return False
        
        scheduler = TradingScheduler()
        scheduler.run_immediate_trade()

def main():
    """Main function with command line interface"""
    parser = argparse.ArgumentParser(description='Zerodha Trading Bot')
    parser.add_argument('--setup-auth', action='store_true', help='Setup authentication')
    parser.add_argument('--test', action='store_true', help='Run a test trade immediately')
    parser.add_argument('--config', action='store_true', help='Show current configuration')
    
    args = parser.parse_args()
    
    bot = ZerodhaTradingBot()
    
    if args.setup_auth:
        bot.setup_authentication()
    elif args.test:
        bot.run_test_trade()
    elif args.config:
        bot.display_current_config()
    else:
        # Default: run scheduler
        print("Zerodha Trading Bot")
        print("==================")
        print("Options:")
        print("1. Setup Authentication")
        print("2. Show Current Configuration")
        print("3. Run Test Trade")
        print("4. Start Trading Scheduler")
        print("5. Exit")
        
        while True:
            try:
                choice = input("\nEnter your choice (1-5): ").strip()
                
                if choice == '1':
                    bot.setup_authentication()
                elif choice == '2':
                    bot.display_current_config()
                elif choice == '3':
                    bot.run_test_trade()
                elif choice == '4':
                    bot.run_scheduler()
                    break
                elif choice == '5':
                    print("Goodbye!")
                    break
                else:
                    print("Invalid choice. Please enter 1-5.")
                    
            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break

if __name__ == "__main__":
    main()