"""
Bitget exchange delisting checker.
"""

import logging
from typing import List
from utils import make_request_with_retry, filter_new_delistings

def check_delistings() -> List[str]:
    """
    Check Bitget for token delistings.
    Returns a list of delisting notifications.
    """
    logger = logging.getLogger(__name__)
    
    try:
        # Check symbols for trading status
        url = "https://api.bitget.com/api/spot/v1/public/products"
        response = make_request_with_retry(url)
        
        if not response or response.get('code') != '00000':
            return ["Bitget: Error fetching exchange data"]
        
        delisted = []
        
        # Check for symbols with abnormal status
        for product in response.get('data', []):
            status = product.get('status', '')
            symbol = product.get('symbol', '')
            base_coin = product.get('baseCoin', '')
            
            # Check if trading is disabled or symbol is offline
            if status.lower() in ['offline', 'suspend', 'halt', 'pause']:
                delisted.append(f"Bitget: {base_coin} ({symbol}) status: {status}")
        
        # Check server time and any maintenance notices
        try:
            time_url = "https://api.bitget.com/api/spot/v1/public/time"
            time_response = make_request_with_retry(time_url)
            
            # In a real implementation, you might want to check for specific maintenance windows
            # that could indicate upcoming delistings
            
        except Exception as e:
            logger.warning(f"Could not check Bitget server status: {e}")
        
        # Filter out already reported delistings
        new_delistings = filter_new_delistings("bitget", delisted)
        
        return new_delistings
        
    except Exception as e:
        logger.error(f"Error checking Bitget delistings: {e}")
        return [f"Bitget: Error fetching data - {str(e)}"]