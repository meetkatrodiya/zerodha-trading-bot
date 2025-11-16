import schedule
import time
import logging
import pytz
from datetime import datetime, timedelta
from kiteconnect import KiteConnect
from auth import ZerodhaAuth
from config import Config

class TradingScheduler:
    """Handle scheduled trading operations"""
    
    def __init__(self):
        self.config = Config()
        self.auth = ZerodhaAuth()
        self.kite = None
        self.orders_today = 0
        self.setup_logging()
        
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('trading_bot.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def is_market_open(self, current_time):
        """Check if market is currently open"""
        # NSE trading hours: 9:15 AM to 3:30 PM (Monday to Friday)
        weekday = current_time.weekday()  # 0=Monday, 6=Sunday
        
        # Check if it's a weekday
        if weekday > 4:  # Saturday or Sunday
            return False
        
        # Check trading hours (9:15 AM to 3:30 PM)
        market_open = current_time.replace(hour=9, minute=15, second=0, microsecond=0)
        market_close = current_time.replace(hour=15, minute=30, second=0, microsecond=0)
        
        return market_open <= current_time <= market_close
    
    def initialize_connection(self):
        """Initialize Kite connection"""
        try:
            self.kite = self.auth.get_authenticated_kite()
            self.logger.info("Kite connection initialized successfully")
            return True
        except Exception as e:
            self.logger.error(f"Failed to initialize Kite connection: {e}")
            return False
    
    def get_current_price(self, symbol, exchange):
        """Get current market price of a symbol"""
        try:
            instrument_token = f"{exchange}:{symbol}"
            quote = self.kite.quote(instrument_token)
            current_price = quote[instrument_token]['last_price']
            self.logger.info(f"Current price of {symbol}: {current_price}")
            return current_price
        except Exception as e:
            if "Insufficient permission" in str(e):
                self.logger.warning(f"Market data permission not available: {e}")
                # For dry run or testing, use a dummy price
                dummy_price = 2500.0  # Dummy price for RELIANCE
                self.logger.info(f"Using dummy price for {symbol}: {dummy_price} (DRY RUN)")
                return dummy_price
            else:
                self.logger.error(f"Error getting current price: {e}")
                return None
    
    def place_order(self, transaction_type, quantity=None, price=None):
        """Place a trading order"""
        try:
            if self.orders_today >= self.config.MAX_ORDERS_PER_DAY:
                self.logger.warning(f"Maximum orders per day ({self.config.MAX_ORDERS_PER_DAY}) reached")
                return None
            
            if not quantity:
                quantity = self.config.QUANTITY
            
            # Check if markets are open - if not, place AMO order
            current_time = datetime.now(pytz.timezone(self.config.TIMEZONE))
            market_hours = self.is_market_open(current_time)
            
            order_params = {
                'variety': 'amo' if not market_hours else 'regular',  # Use AMO when market is closed
                'tradingsymbol': self.config.TRADING_SYMBOL,
                'exchange': self.config.EXCHANGE,
                'transaction_type': transaction_type,  # 'BUY' or 'SELL'
                'quantity': quantity,
                'product': self.config.PRODUCT,
                'order_type': self.config.ORDER_TYPE,
                'validity': 'DAY'
            }
            
            if self.config.ORDER_TYPE == 'LIMIT' and price:
                order_params['price'] = price
            
            # Log order type
            order_type_msg = "AMO (After Market Order)" if not market_hours else "Regular Order"
            self.logger.info(f"Placing {order_type_msg}")
            
            # Safety check - dry run mode
            if self.config.DRY_RUN:
                self.logger.info(f"DRY RUN: Would place {order_type_msg.lower()}: {order_params}")
                return {'order_id': 'DRY_RUN_ORDER'}
            
            # Place actual order
            order_id = self.kite.place_order(**order_params)
            self.orders_today += 1
            
            self.logger.info(f"{order_type_msg} placed successfully. Order ID: {order_id}")
            self.logger.info(f"Order details: {order_params}")
            
            return {'order_id': order_id}
            
        except Exception as e:
            self.logger.error(f"Error placing order: {e}")
            return None
    
    def place_stop_loss_order(self, transaction_type, trigger_price, quantity=None):
        """Place a stop-loss order"""
        try:
            if not quantity:
                quantity = self.config.QUANTITY
            
            # Check if markets are open - if not, place AMO order
            current_time = datetime.now(pytz.timezone(self.config.TIMEZONE))
            market_hours = self.is_market_open(current_time)
            
            order_params = {
                'variety': 'amo' if not market_hours else 'regular',  # Use AMO when market is closed
                'tradingsymbol': self.config.TRADING_SYMBOL,
                'exchange': self.config.EXCHANGE,
                'transaction_type': transaction_type,
                'quantity': quantity,
                'product': self.config.PRODUCT,
                'order_type': 'SL',
                'validity': 'DAY',
                'trigger_price': trigger_price
            }
            
            # Log order type
            order_type_msg = "AMO Stop-Loss" if not market_hours else "Regular Stop-Loss"
            self.logger.info(f"Placing {order_type_msg} order")
            
            if self.config.DRY_RUN:
                self.logger.info(f"DRY RUN: Would place {order_type_msg.lower()}: {order_params}")
                return {'order_id': 'DRY_RUN_SL_ORDER'}
            
            order_id = self.kite.place_order(**order_params)
            self.orders_today += 1
            
            self.logger.info(f"{order_type_msg} order placed. Order ID: {order_id}")
            return {'order_id': order_id}
            
        except Exception as e:
            self.logger.error(f"Error placing stop-loss order: {e}")
            return None
    
    def buy_with_stop_loss_and_target(self):
        """Execute buy order with automatic stop-loss and target"""
        try:
            # Get current price for reference
            current_price = self.get_current_price(self.config.TRADING_SYMBOL, self.config.EXCHANGE)
            if not current_price:
                current_price = 1500  # Fallback price
            
            # Determine buy price
            if self.config.ORDER_TYPE == 'LIMIT' and self.config.LIMIT_PRICE > 0:
                buy_price = self.config.LIMIT_PRICE
                self.logger.info(f"Using configured LIMIT price: {buy_price}")
            else:
                buy_price = current_price
                self.logger.info(f"Using market price: {buy_price}")
            
            # Place buy order
            if self.config.ORDER_TYPE == 'LIMIT':
                buy_order = self.place_order('BUY', price=buy_price)
            else:
                buy_order = self.place_order('BUY')
                
            if not buy_order:
                return
            
            # Calculate stop-loss and target prices based on the buy price
            stop_loss_price = buy_price * (1 - self.config.STOP_LOSS_PERCENTAGE / 100)
            target_price = buy_price * (1 + self.config.TARGET_PERCENTAGE / 100)
            
            self.logger.info(f"Buy price: {buy_price}")
            self.logger.info(f"Stop loss: {stop_loss_price}")
            self.logger.info(f"Target: {target_price}")
            
            # Place stop-loss order
            time.sleep(1)  # Small delay
            self.place_stop_loss_order('SELL', stop_loss_price)
            
            # You can also place a target order (limit sell order)
            # This would require additional logic to cancel one when the other executes
            
        except Exception as e:
            self.logger.error(f"Error in buy_with_stop_loss_and_target: {e}")
    
    def scheduled_trade(self):
        """Execute scheduled trade"""
        self.logger.info("Executing scheduled trade...")
        
        if not self.initialize_connection():
            self.logger.error("Failed to initialize connection. Skipping trade.")
            return
        
        # Reset daily order count at market open
        current_time = datetime.now(pytz.timezone(self.config.TIMEZONE))
        if current_time.hour == 9 and current_time.minute <= 30:
            self.orders_today = 0
            self.logger.info("Daily order count reset")
        
        # Execute the trading strategy
        self.buy_with_stop_loss_and_target()
    
    def start_scheduler(self):
        """Start the trading scheduler"""
        self.logger.info(f"Starting trading scheduler...")
        self.logger.info(f"Scheduled trade time: {self.config.TRADE_TIME}")
        self.logger.info(f"Trading symbol: {self.config.TRADING_SYMBOL}")
        self.logger.info(f"Dry run mode: {self.config.DRY_RUN}")
        
        # Schedule the trade
        schedule.every().day.at(self.config.TRADE_TIME).do(self.scheduled_trade)
        
        self.logger.info("Scheduler started. Waiting for scheduled time...")
        
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    
    def run_immediate_trade(self):
        """Run trade immediately (for testing)"""
        self.logger.info("Running immediate trade for testing...")
        self.scheduled_trade()

if __name__ == "__main__":
    scheduler = TradingScheduler()
    
    # For testing, run immediate trade
    print("Choose an option:")
    print("1. Run immediate trade (for testing)")
    print("2. Start scheduler")
    
    choice = input("Enter choice (1 or 2): ")
    
    if choice == "1":
        scheduler.run_immediate_trade()
    elif choice == "2":
        scheduler.start_scheduler()
    else:
        print("Invalid choice")