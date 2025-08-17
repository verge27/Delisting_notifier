#!/usr/bin/env python3
"""
Delisting Notifier - Main Script
Monitors major CEXes and DEXes for token delistings and sends daily email alerts.
"""

import sys
import logging
from datetime import datetime
from typing import List
from exchanges import binance, bybit, okx, bitget
from dex import uniswap, pancakeswap
from emailer import send_email
from utils import setup_logging, load_config, format_report

def main():
    """Main function to check delistings and send email report."""
    
    # Setup logging
    setup_logging()
    logger = logging.getLogger(__name__)
    
    try:
        # Load configuration
        config = load_config()
        logger.info("Starting delisting check at %s", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        
        report = []
        
        # CEX checks
        exchanges_to_check = [
            ("Binance", binance),
            ("Bybit", bybit), 
            ("OKX", okx),
            ("Bitget", bitget)
        ]
        
        logger.info("Checking centralized exchanges...")
        for exchange_name, exchange_module in exchanges_to_check:
            try:
                logger.info(f"Checking {exchange_name}...")
                delistings = exchange_module.check_delistings()
                if delistings:
                    report.extend([f"**{exchange_name}**: {delisting}" for delisting in delistings])
                    logger.info(f"{exchange_name}: Found {len(delistings)} delistings")
                else:
                    logger.info(f"{exchange_name}: No delistings found")
            except Exception as e:
                error_msg = f"**{exchange_name}**: Error checking delistings - {str(e)}"
                report.append(error_msg)
                logger.error(f"Error checking {exchange_name}: {e}")
        
        # DEX checks
        dexes_to_check = [
            ("Uniswap", uniswap),
            ("PancakeSwap", pancakeswap)
        ]
        
        logger.info("Checking decentralized exchanges...")
        for dex_name, dex_module in dexes_to_check:
            try:
                logger.info(f"Checking {dex_name}...")
                delistings = dex_module.check_delistings()
                if delistings:
                    report.extend([f"**{dex_name}**: {delisting}" for delisting in delistings])
                    logger.info(f"{dex_name}: Found {len(delistings)} potential issues")
                else:
                    logger.info(f"{dex_name}: No issues found")
            except Exception as e:
                error_msg = f"**{dex_name}**: Error checking - {str(e)}"
                report.append(error_msg)
                logger.error(f"Error checking {dex_name}: {e}")
        
        # Generate and send report
        if report:
            summary = format_report(report)
            logger.info(f"Sending report with {len(report)} items")
        else:
            summary = "✅ **No delistings found today.**\n\nAll monitored exchanges and DEXes are operating normally."
            logger.info("No delistings found - sending all-clear report")
        
        # Send email
        send_email(summary)
        logger.info("Email sent successfully")
        
    except Exception as e:
        logger.error(f"Critical error in main execution: {e}")
        try:
            # Send error email if possible
            error_summary = f"🚨 **Delisting Notifier Error**\n\nThe delisting checker encountered a critical error:\n\n{str(e)}\n\nPlease check the logs and system status."
            send_email(error_summary)
        except Exception as email_error:
            logger.error(f"Failed to send error email: {email_error}")
        sys.exit(1)

if __name__ == "__main__":
    main()