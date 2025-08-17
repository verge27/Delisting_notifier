"""
OKX exchange delisting checker.
"""

import logging
from typing import List
from utils import make_request_with_retry, filter_new_delistings

def check_delistings() -> List[str]:
    """
    Check OKX for token delistings.
    Returns a list of delisting notifications.
    """
    logger = logging.getLogger(__name__)
    
    try:
        # Check instruments for trading status
        url = "https://www.okx.com/api/v5/public/instruments"
        params = "?instType=SPOT"
        
        full_url = f"{url}{params}"
        response = make_request_with_retry(full_url)
        
        if not response or response.get('code') != '0':
            return ["OKX: Error fetching exchange data"]
        
        delisted = []
        
        # Check for instruments with suspended/offline status
        for instrument in response.get('data', []):
            state = instrument.get('state', '')
            inst_id = instrument.get('instId', '')
            base_ccy = instrument.get('baseCcy', '')
            
            if state.lower() in ['suspend', 'offline', 'preopen']:
                if state.lower() == 'suspend':
                    delisted.append(f"OKX: {base_ccy} ({inst_id}) trading suspended")
                elif state.lower() == 'offline':
                    delisted.append(f"OKX: {base_ccy} ({inst_id}) taken offline")
        
        # Check system status for maintenance that might affect trading
        try:
            status_url = "https://www.okx.com/api/v5/system/status"
            status_response = make_request_with_retry(status_url)
            
            if status_response and status_response.get('code') == '0':
                for status in status_response.get('data', []):
                    state = status.get('state', '')
                    if state in ['ongoing', 'pre_open']:
                        # Check if it's maintenance affecting spot trading
                        title = status.get('title', '')
                        if 'spot' in title.lower() or 'trading' in title.lower():
                            delisted.append(f"OKX: System maintenance affecting trading - {title}")
                            
        except Exception as e:
            logger.warning(f"Could not check OKX system status: {e}")
        
        # Filter out already reported delistings
        new_delistings = filter_new_delistings("okx", delisted)
        
        return new_delistings
        
    except Exception as e:
        logger.error(f"Error checking OKX delistings: {e}")
        return [f"OKX: Error fetching data - {str(e)}"]