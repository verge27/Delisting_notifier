"""
Bybit exchange delisting checker.
"""

import logging
from typing import List
from utils import make_request_with_retry, filter_new_delistings

def check_delistings() -> List[str]:
    """
    Check Bybit for token delistings.
    Returns a list of delisting notifications.
    """
    logger = logging.getLogger(__name__)
    
    try:
        # Check instruments info for trading status
        url = "https://api.bybit.com/v5/market/instruments-info"
        params = {"category": "spot"}
        
        full_url = f"{url}?category=spot"
        response = make_request_with_retry(full_url)
        
        if not response or response.get('retCode') != 0:
            return ["Bybit: Error fetching exchange data"]
        
        delisted = []
        
        # Check for symbols with abnormal status
        for instrument in response.get('result', {}).get('list', []):
            status = instrument.get('status', '')
            symbol = instrument.get('symbol', '')
            base_coin = instrument.get('baseCoin', '')
            
            if status.lower() in ['suspend', 'closed', 'halt']:
                delisted.append(f"Bybit: {base_coin} ({symbol}) trading {status.lower()}")
        
        # Check announcements (simplified approach)
        try:
            # Bybit doesn't have a public announcements API, but we can check their help center
            # This is a placeholder for demonstration
            announcements_url = "https://api.bybit.com/v5/announcements/index"
            
            # In practice, you might need to scrape their announcements page
            # or use their official announcement feeds if available
            
        except Exception as e:
            logger.warning(f"Could not check Bybit announcements: {e}")
        
        # Filter out already reported delistings
        new_delistings = filter_new_delistings("bybit", delisted)
        
        return new_delistings
        
    except Exception as e:
        logger.error(f"Error checking Bybit delistings: {e}")
        return [f"Bybit: Error fetching data - {str(e)}"]