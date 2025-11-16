# Zerodha Trading Bot

A comprehensive Python-based trading bot for Zerodha Kite API that allows automated trading with scheduling, risk management, and safety features.

## Features

- ✅ **Automated Trading**: Schedule trades at specific times
- ✅ **Risk Management**: Built-in stop-loss and target settings
- ✅ **Safety First**: Dry run mode for testing
- ✅ **Daily Limits**: Maximum orders per day protection
- ✅ **Comprehensive Logging**: Detailed logs for monitoring
- ✅ **Secure Configuration**: Environment-based credential storage
- ✅ **Easy Authentication**: Guided setup process

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API Credentials

1. Edit the `.env` file and add your Zerodha API credentials:
   ```
   API_KEY=your_actual_api_key
   API_SECRET=your_actual_secret_key
   ```

2. Configure trading parameters in `.env`:
   ```
   TRADING_SYMBOL=RELIANCE
   EXCHANGE=NSE
   QUANTITY=1
   TRADE_TIME=09:30
   DRY_RUN=True
   ```

### 3. Setup Authentication

```bash
python main.py --setup-auth
```

Follow the guided process to authenticate with Zerodha.

### 4. Test the Bot

```bash
python main.py --test
```

### 5. Start Scheduled Trading

```bash
python main.py
```

## Configuration

### Environment Variables (.env)

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `API_KEY` | Zerodha API Key | - | Yes |
| `API_SECRET` | Zerodha API Secret | - | Yes |
| `ACCESS_TOKEN` | Generated access token | - | Auto-generated |
| `TRADING_SYMBOL` | Stock symbol to trade | RELIANCE | No |
| `EXCHANGE` | Exchange (NSE/BSE) | NSE | No |
| `PRODUCT` | Product type (MIS/CNC) | MIS | No |
| `ORDER_TYPE` | Order type (MARKET/LIMIT) | MARKET | No |
| `QUANTITY` | Number of shares | 1 | No |
| `TRADE_TIME` | Time to execute trades | 09:30 | No |
| `TIMEZONE` | Timezone for scheduling | Asia/Kolkata | No |
| `DRY_RUN` | Test mode (True/False) | True | No |
| `MAX_ORDERS_PER_DAY` | Daily order limit | 5 | No |
| `STOP_LOSS_PERCENTAGE` | Stop loss % | 2.0 | No |
| `TARGET_PERCENTAGE` | Target profit % | 3.0 | No |

### Trading Strategy

The bot implements a simple buy-and-hold strategy with automatic stop-loss:

1. **Buy Order**: Executes a buy order at the scheduled time
2. **Stop Loss**: Automatically places a stop-loss order
3. **Risk Management**: Monitors daily order limits
4. **Logging**: Records all activities

## Getting Zerodha API Credentials

### Step 1: Create Kite Connect App

1. Visit [Kite Connect](https://kite.trade/)
2. Login with your Zerodha account
3. Go to "Create App" section
4. Fill in the app details:
   - **App Name**: Your bot name
   - **Redirect URL**: `https://example.com/callback` (or any valid URL)
   - **Description**: Trading bot description

### Step 2: Get API Credentials

After creating the app:
- **API Key**: Available immediately after app creation
- **API Secret**: Available in the app details page

### Step 3: Configure Environment

Add these credentials to your `.env` file.

## Authentication Flow

### First Time Setup

1. Run authentication setup:
   ```bash
   python main.py --setup-auth
   ```

2. Visit the provided login URL
3. Login with your Zerodha credentials
4. Extract the `request_token` from the redirect URL
5. Enter the request token when prompted
6. The access token will be automatically saved

### Subsequent Runs

The bot will use the saved access token automatically.

## Safety Features

### Dry Run Mode

- **Default**: `DRY_RUN=True`
- **Purpose**: Test the bot without placing real orders
- **Logs**: All order details are logged without execution

### Risk Management

- **Daily Limits**: Maximum orders per day
- **Stop Loss**: Automatic stop-loss orders
- **Validation**: Comprehensive input validation
- **Error Handling**: Graceful error recovery

## Usage Examples

### Basic Usage

```bash
# Show current configuration
python main.py --config

# Run a test trade
python main.py --test

# Start the scheduler
python main.py
```

### Command Line Interface

The bot provides an interactive menu:

```
Zerodha Trading Bot
==================
Options:
1. Setup Authentication
2. Show Current Configuration
3. Run Test Trade
4. Start Trading Scheduler
5. Exit
```

## Logging

### Log Files

- `logs/trading_bot.log`: Main activity log
- `logs/trading_bot_detailed.log`: Detailed debug information

### Log Levels

- **INFO**: General information
- **WARNING**: Important warnings
- **ERROR**: Error conditions
- **DEBUG**: Detailed debugging (detailed log only)

## File Structure

```
zerodha-trading-bot/
├── main.py              # Main script with CLI
├── auth.py              # Authentication handling
├── trading_scheduler.py # Trading logic and scheduling
├── config.py            # Configuration management
├── .env                 # Environment variables (create this)
├── requirements.txt     # Python dependencies
├── README.md           # This file
└── logs/               # Log files (auto-created)
    ├── trading_bot.log
    └── trading_bot_detailed.log
```

## Important Notes

### Security

- **Never commit** your `.env` file to version control
- Keep your API credentials secure
- Use strong, unique passwords for your Zerodha account

### Market Hours

- The bot respects market hours
- Ensure your scheduled times align with market sessions
- NSE trading hours: 9:15 AM to 3:30 PM (IST)

### Testing

- **Always test** in dry run mode first
- Verify your strategy with small quantities
- Monitor the logs carefully

### Compliance

- Ensure compliance with SEBI regulations
- Understand the risks of automated trading
- This bot is for educational purposes

## Troubleshooting

### Common Issues

1. **Authentication Failed**
   - Check API key and secret
   - Regenerate access token
   - Verify Kite Connect app settings

2. **Import Errors**
   - Install dependencies: `pip install -r requirements.txt`
   - Check Python version (3.7+)

3. **Order Placement Failed**
   - Check market hours
   - Verify trading symbol
   - Ensure sufficient account balance

4. **Scheduling Issues**
   - Check timezone settings
   - Verify time format (24-hour)
   - Ensure system clock is accurate

### Getting Help

1. Check the logs in `logs/` directory
2. Verify configuration in `.env` file
3. Test with dry run mode first

## Disclaimer

⚠️ **Important**: This trading bot is for educational purposes only. Trading in financial markets involves substantial risk of loss. Use at your own risk and ensure you understand the implications of automated trading.

- Past performance does not guarantee future results
- Always test thoroughly before live trading
- Start with small amounts
- Monitor the bot's performance regularly
- Understand the tax implications of your trades

## License

This project is provided as-is for educational purposes. Use responsibly and at your own risk.