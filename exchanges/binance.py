"""
Binance exchange delisting checker.
"""

import logging
from typing import List
from utils import make_request_with_retry, filter_new_delistings

def check_delistings() -> List[str]:
    """
    Check Binance for token delistings.
    Returns a list of delisting notifications.
    """
    logger = logging.getLogger(__name__)
    
    try:
        # Check exchange info for trading status
        url = "https://api.binance.com/api/v3/exchangeInfo"
        response = make_request_with_retry(url)
        
        if not response:
            return ["Binance: Error fetching exchange data"]
        
        delisted = []
        
        # Check for symbols with trading disabled
        for symbol in response.get('symbols', []):
            if not symbol.get('isSpotTradingAllowed', True):
                base_asset = symbol.get('baseAsset', '')
                if base_asset:
                    delisted.append(f"Binance: {base_asset} ({symbol.get('symbol', '')}) spot trading disabled")
        
        # Check announcements API for delisting notices
        try:
            announcements_url = "https://www.binance.com/bapi/composite/v1/public/cms/article/list/query"
            announcements_data = {
                "type": 1,
                "catalogId": 48,
                "pageNo": 1,
                "pageSize": 20
            }
            
            # Note: This is a simplified check. In practice, you'd need to parse announcement content
            # for delisting keywords and dates
            announcements = make_request_with_retry(
                announcements_url, 
                headers={"Content-Type": "application/json"}
            )
            
            if announcements and announcements.get('data', {}).get('articles'):
                for article in announcements['data']['articles'][:5]:  # Check recent articles
                    title = article.get('title', '').lower()
                    if any(keyword in title for keyword in ['delist', 'removal', 'cease trading']):
                        delisted.append(f"Binance: Delisting announcement - {article.get('title', 'Unknown')}")
                        
        except Exception as e:
            logger.warning(f"Could not check Binance announcements: {e}")
        
        # Filter out already reported delistings
        new_delistings = filter_new_delistings("binance", delisted)
        
        return new_delistings
        
    except Exception as e:
        logger.error(f"Error checking Binance delistings: {e}")
        return [f"Binance: Error fetching data - {str(e)}"]