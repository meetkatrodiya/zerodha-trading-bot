import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Configuration class for Zerodha trading bot"""
    
    # API Configuration
    API_KEY = os.getenv('API_KEY')
    API_SECRET = os.getenv('API_SECRET')
    REQUEST_TOKEN = os.getenv('REQUEST_TOKEN')
    ACCESS_TOKEN = os.getenv('ACCESS_TOKEN')
    
    # Trading Configuration
    TRADING_SYMBOL = os.getenv('TRADING_SYMBOL', 'RELIANCE')
    EXCHANGE = os.getenv('EXCHANGE', 'NSE')
    PRODUCT = os.getenv('PRODUCT', 'MIS')  # MIS for intraday, CNC for delivery
    ORDER_TYPE = os.getenv('ORDER_TYPE', 'MARKET')  # MARKET or LIMIT
    QUANTITY = int(os.getenv('QUANTITY', 1))
    LIMIT_PRICE = float(os.getenv('LIMIT_PRICE', 0))  # Price for LIMIT orders
    
    # Timing Configuration
    TRADE_TIME = os.getenv('TRADE_TIME', '09:30')
    TIMEZONE = os.getenv('TIMEZONE', 'Asia/Kolkata')
    
    # Safety Settings
    DRY_RUN = os.getenv('DRY_RUN', 'True').lower() == 'true'
    MAX_ORDERS_PER_DAY = int(os.getenv('MAX_ORDERS_PER_DAY', 5))
    STOP_LOSS_PERCENTAGE = float(os.getenv('STOP_LOSS_PERCENTAGE', 2.0))
    TARGET_PERCENTAGE = float(os.getenv('TARGET_PERCENTAGE', 3.0))
    
    @classmethod
    def validate_config(cls):
        """Validate that all required configuration is present"""
        required_fields = ['API_KEY', 'API_SECRET']
        missing_fields = []
        
        for field in required_fields:
            if not getattr(cls, field):
                missing_fields.append(field)
        
        if missing_fields:
            raise ValueError(f"Missing required configuration: {', '.join(missing_fields)}")
        
        return True