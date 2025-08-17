# 🔔 Delisting Notifier

A comprehensive Python application that monitors major centralized exchanges (CEXes) and decentralized exchanges (DEXes) for token delistings and sends daily email alerts.

## 📋 Features

- **Multi-Exchange Monitoring**: Tracks Binance, Bybit, OKX, and Bitget
- **DEX Monitoring**: Monitors Uniswap and PancakeSwap for liquidity issues
- **Email Alerts**: Sends formatted daily reports via SMTP
- **Smart Caching**: Prevents duplicate alerts using intelligent caching
- **Error Handling**: Robust error handling with detailed logging
- **Easy Deployment**: Designed for Railway with cron scheduling
- **Configurable**: Flexible configuration via `config.ini` or environment variables

## 🏗️ Project Structure

```
delisting_notifier/
├── main.py                 # Main application entry point
├── config.ini             # Configuration file (copy from config.ini.example)
├── requirements.txt        # Python dependencies
├── railway.json           # Railway deployment configuration
├── utils.py               # Utility functions
├── emailer.py             # Email functionality
├── exchanges/             # CEX monitoring modules
│   ├── __init__.py
│   ├── binance.py
│   ├── bybit.py
│   ├── okx.py
│   └── bitget.py
└── dex/                   # DEX monitoring modules
    ├── __init__.py
    ├── uniswap.py
    └── pancakeswap.py
```

## 🚀 Quick Start

### 1. Local Setup

```bash
# Clone the repository
git clone <your-repo-url>
cd delisting_notifier

# Install dependencies
pip install -r requirements.txt

# Copy and configure settings
cp config.ini.example config.ini
# Edit config.ini with your email settings

# Test the application
python main.py
```

### 2. Railway Deployment

1. **Push to GitHub**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin <your-github-repo-url>
   git push -u origin main
   ```

2. **Deploy to Railway**:
   - Go to [Railway.app](https://railway.app)
   - Connect your GitHub repository
   - Add environment variables (see Configuration section below)

3. **Set up Cron Job**:
   - In Railway dashboard, go to your service
   - Add a new cron trigger with schedule: `0 6 * * *` (6 AM UTC daily)
   - Set command: `python main.py`

## ⚙️ Configuration

### Option 1: config.ini File

Create a `config.ini` file with your settings:

```ini
[EMAIL]
smtp_server = smtp.gmail.com
smtp_port = 587
email_from = your_email@gmail.com
email_to = recipient@gmail.com
email_password = your_app_password

[API_KEYS]
# Optional: Add API keys for better rate limits
binance_api_key = 
binance_secret_key = 

[SETTINGS]
cache_duration = 24
log_level = INFO
```

### Option 2: Environment Variables

Set these environment variables (recommended for Railway):

```bash
# Email Configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
EMAIL_FROM=your_email@gmail.com
EMAIL_TO=recipient@gmail.com
EMAIL_PASSWORD=your_app_password

# Optional API Keys
BINANCE_API_KEY=your_binance_key
BINANCE_SECRET_KEY=your_binance_secret

# Settings
LOG_LEVEL=INFO
```

### Gmail Setup

For Gmail, you'll need to:
1. Enable 2-factor authentication
2. Generate an App Password (not your regular password)
3. Use the App Password in the `EMAIL_PASSWORD` field

## 🔧 How It Works

### Exchange Monitoring

**Centralized Exchanges**:
- **Binance**: Monitors exchange info API and announcement feeds
- **Bybit**: Checks instrument status and trading availability
- **OKX**: Monitors instrument states and system status
- **Bitget**: Tracks product status and trading states

**Decentralized Exchanges**:
- **Uniswap**: Monitors token liquidity and trading volume
- **PancakeSwap**: Tracks BSC token metrics and pair liquidity

### Alert System

1. **Daily Execution**: Runs once per day via cron
2. **Data Collection**: Queries all configured exchanges
3. **Deduplication**: Uses smart caching to avoid repeat alerts
4. **Report Generation**: Creates formatted email with findings
5. **Email Delivery**: Sends via SMTP with both text and HTML formats

## 📧 Email Examples

### No Issues Found
```
✅ No delistings found today.

All monitored exchanges and DEXes are operating normally.
```

### Issues Detected
```
🚨 Daily Delisting Report
Generated on 2025-01-21 06:00:00 UTC

Summary: 2 potential delisting(s) detected

Details:
1. Binance: TOKEN123 (TOKEN123USDT) spot trading disabled
2. Bybit: EXAMPLE (EXAMPLEUSDT) trading suspended
```

## 🛠️ Development

### Adding New Exchanges

1. Create a new module in `exchanges/` folder
2. Implement `check_delistings()` function that returns `List[str]`
3. Add import to `exchanges/__init__.py`
4. Add to the exchange list in `main.py`

Example:
```python
# exchanges/newexchange.py
def check_delistings() -> List[str]:
    # Your implementation here
    return ["NewExchange: Sample delisting notice"]
```

### Testing

```bash
# Test email configuration
python emailer.py

# Test individual exchange
python -c "from exchanges import binance; print(binance.check_delistings())"

# Run full check
python main.py
```

### Logging

Logs are written to both console and `delisting_notifier.log` file:
- INFO: Normal operations and findings
- WARNING: Non-critical issues (API timeouts, etc.)
- ERROR: Critical errors that need attention

## 📱 Monitoring

### Railway Dashboard
- Monitor execution logs
- Check cron job status
- View resource usage

### Email Alerts
- Daily reports with findings
- Error notifications if system fails
- All-clear messages when no issues found

## 🔒 Security

- API keys stored as environment variables
- Email credentials encrypted in transit
- No sensitive data logged
- Minimal required permissions

## 🆘 Troubleshooting

### Common Issues

**Email not sending**:
- Check SMTP settings and credentials
- Verify App Password for Gmail
- Check firewall/network restrictions

**API Rate Limits**:
- Add API keys to increase limits
- Implement longer delays between requests
- Monitor exchange API documentation

**Railway Deployment**:
- Check environment variables are set
- Verify cron schedule format
- Monitor build logs for errors

### Getting Help

1. Check the logs for detailed error messages
2. Verify all configuration settings
3. Test individual components (email, exchanges)
4. Ensure all dependencies are installed

## 📄 License

This project is provided as-is for educational and monitoring purposes. Use responsibly and in accordance with exchange terms of service.

## ⚠️ Disclaimer

This tool is for informational purposes only. Always verify delisting information through official exchange channels before making trading decisions. The authors are not responsible for any trading losses or missed opportunities.