"""
Utility functions for the Delisting Notifier system.
"""

import os
import json
import logging
import hashlib
from datetime import datetime, timedelta
from configparser import ConfigParser
from typing import List, Dict, Any, Optional

def setup_logging():
    """Configure logging for the application."""
    log_level = os.getenv('LOG_LEVEL', 'INFO').upper()
    
    logging.basicConfig(
        level=getattr(logging, log_level, logging.INFO),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('delisting_notifier.log')
        ]
    )

def load_config() -> ConfigParser:
    """Load configuration from config.ini file or environment variables."""
    config = ConfigParser()
    
    # Try to load from file first
    if os.path.exists('config.ini'):
        config.read('config.ini')
    else:
        # Create default sections if no config file exists
        config.add_section('EMAIL')
        config.add_section('API_KEYS')
        config.add_section('SETTINGS')
    
    # Override with environment variables if they exist
    email_vars = {
        'smtp_server': 'SMTP_SERVER',
        'smtp_port': 'SMTP_PORT', 
        'email_from': 'EMAIL_FROM',
        'email_to': 'EMAIL_TO',
        'email_password': 'EMAIL_PASSWORD'
    }
    
    for config_key, env_var in email_vars.items():
        if os.getenv(env_var):
            config.set('EMAIL', config_key, os.getenv(env_var))
    
    # API keys from environment
    api_keys = [
        'binance_api_key', 'binance_secret_key',
        'bybit_api_key', 'bybit_secret_key', 
        'okx_api_key', 'okx_secret_key', 'okx_passphrase',
        'bitget_api_key', 'bitget_secret_key', 'bitget_passphrase'
    ]
    
    for key in api_keys:
        env_value = os.getenv(key.upper())
        if env_value:
            config.set('API_KEYS', key, env_value)
    
    return config

def format_report(report_items: List[str]) -> str:
    """Format the delisting report for email."""
    if not report_items:
        return "✅ **No delistings found today.**\n\nAll monitored exchanges and DEXes are operating normally."
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")
    
    report = f"""🚨 **Daily Delisting Report**
*Generated on {timestamp}*

---

**Summary**: {len(report_items)} potential delisting(s) or issue(s) detected across monitored platforms.

**Details**:

"""
    
    for i, item in enumerate(report_items, 1):
        report += f"{i}. {item}\n"
    
    report += f"""
---

*This is an automated alert from the Delisting Notifier system. Please verify any findings independently before making trading decisions.*

**Monitored Platforms**: Binance, Bybit, OKX, Bitget, Uniswap, PancakeSwap
"""
    
    return report

def get_cache_key(exchange: str, data: str) -> str:
    """Generate a cache key for deduplication."""
    combined = f"{exchange}:{data}"
    return hashlib.md5(combined.encode()).hexdigest()

def is_cached(cache_key: str, cache_duration_hours: int = 24) -> bool:
    """Check if an item is already cached to avoid duplicate alerts."""
    cache_file = 'delisting_cache.json'
    
    if not os.path.exists(cache_file):
        return False
    
    try:
        with open(cache_file, 'r') as f:
            cache = json.load(f)
        
        if cache_key in cache:
            cached_time = datetime.fromisoformat(cache[cache_key])
            if datetime.now() - cached_time < timedelta(hours=cache_duration_hours):
                return True
        
        return False
    except Exception:
        return False

def add_to_cache(cache_key: str):
    """Add an item to the cache."""
    cache_file = 'delisting_cache.json'
    
    try:
        if os.path.exists(cache_file):
            with open(cache_file, 'r') as f:
                cache = json.load(f)
        else:
            cache = {}
        
        cache[cache_key] = datetime.now().isoformat()
        
        # Clean old entries (older than 7 days)
        week_ago = datetime.now() - timedelta(days=7)
        cache = {k: v for k, v in cache.items() 
                if datetime.fromisoformat(v) > week_ago}
        
        with open(cache_file, 'w') as f:
            json.dump(cache, f, indent=2)
            
    except Exception as e:
        logging.getLogger(__name__).warning(f"Failed to update cache: {e}")

def make_request_with_retry(url: str, headers: Dict[str, str] = None, 
                          max_retries: int = 3, timeout: int = 30) -> Optional[Dict[str, Any]]:
    """Make HTTP request with retry logic."""
    import requests
    import time
    
    logger = logging.getLogger(__name__)
    
    for attempt in range(max_retries):
        try:
            response = requests.get(url, headers=headers or {}, timeout=timeout)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.warning(f"Request attempt {attempt + 1} failed: {e}")
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)  # Exponential backoff
            else:
                logger.error(f"All {max_retries} attempts failed for {url}")
                raise
    
    return None

def filter_new_delistings(exchange: str, delistings: List[str]) -> List[str]:
    """Filter out already reported delistings to avoid spam."""
    new_delistings = []
    
    for delisting in delistings:
        cache_key = get_cache_key(exchange, delisting)
        if not is_cached(cache_key):
            new_delistings.append(delisting)
            add_to_cache(cache_key)
    
    return new_delistings