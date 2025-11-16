import os
import logging
from kiteconnect import KiteConnect
from config import Config

class ZerodhaAuth:
    """Handle Zerodha authentication and API connection"""
    
    def __init__(self):
        self.config = Config()
        self.config.validate_config()
        self.kite = None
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
    
    def get_login_url(self):
        """Generate login URL for first-time authentication"""
        self.kite = KiteConnect(api_key=self.config.API_KEY)
        login_url = self.kite.login_url()
        self.logger.info(f"Login URL: {login_url}")
        return login_url
    
    def generate_session(self, request_token):
        """Generate session using request token"""
        try:
            if not self.kite:
                self.kite = KiteConnect(api_key=self.config.API_KEY)
            
            data = self.kite.generate_session(request_token, api_secret=self.config.API_SECRET)
            access_token = data["access_token"]
            
            # Set access token
            self.kite.set_access_token(access_token)
            
            self.logger.info("Session generated successfully")
            self.logger.info(f"Access Token: {access_token}")
            
            # Save access token to .env file for future use
            self._save_access_token(access_token)
            
            return access_token
            
        except Exception as e:
            self.logger.error(f"Error generating session: {e}")
            raise
    
    def authenticate_with_access_token(self, access_token=None):
        """Authenticate using existing access token"""
        try:
            if not access_token:
                access_token = self.config.ACCESS_TOKEN
            
            if not access_token:
                raise ValueError("No access token provided")
            
            self.kite = KiteConnect(api_key=self.config.API_KEY)
            self.kite.set_access_token(access_token)
            
            # Verify authentication by getting profile
            profile = self.kite.profile()
            self.logger.info(f"Authenticated successfully for user: {profile['user_name']}")
            
            return self.kite
            
        except Exception as e:
            self.logger.error(f"Error authenticating with access token: {e}")
            raise
    
    def _save_access_token(self, access_token):
        """Save access token to .env file"""
        try:
            # Read existing .env content
            env_path = '.env'
            with open(env_path, 'r') as file:
                lines = file.readlines()
            
            # Update or add ACCESS_TOKEN
            updated = False
            for i, line in enumerate(lines):
                if line.startswith('ACCESS_TOKEN='):
                    lines[i] = f'ACCESS_TOKEN={access_token}\n'
                    updated = True
                    break
            
            if not updated:
                lines.append(f'ACCESS_TOKEN={access_token}\n')
            
            # Write back to file
            with open(env_path, 'w') as file:
                file.writelines(lines)
            
            self.logger.info("Access token saved to .env file")
            
        except Exception as e:
            self.logger.error(f"Error saving access token: {e}")
    
    def get_authenticated_kite(self):
        """Get authenticated KiteConnect instance"""
        if not self.kite:
            # Try to authenticate with existing access token
            if self.config.ACCESS_TOKEN:
                return self.authenticate_with_access_token()
            else:
                raise ValueError("No access token found. Please complete authentication flow first.")
        
        return self.kite

# Example usage for first-time setup
if __name__ == "__main__":
    auth = ZerodhaAuth()
    
    # For first-time setup
    print("For first-time setup:")
    print("1. Get login URL:")
    login_url = auth.get_login_url()
    print(f"Visit: {login_url}")
    print("2. After login, extract request_token from redirect URL")
    
    # Uncomment and use this for first-time authentication
    # request_token = input("Enter request token: ")
    # access_token = auth.generate_session(request_token)
    # print(f"Access token generated: {access_token}")
    
    # For subsequent runs with saved access token
    try:
        kite = auth.authenticate_with_access_token()
        print("Authentication successful!")
        print(f"User profile: {kite.profile()}")
    except Exception as e:
        print(f"Authentication failed: {e}")
        print("Please run first-time setup or check your access token.")