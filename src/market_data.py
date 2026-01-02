# =============================================================================
# Market Data Module
# Solana Meme Coin AI Agent
# Author: qalamhiphop
# =============================================================================

"""
Market data fetching and analysis module.
Uses free APIs for token price and market data.
"""

import logging
import json
import requests
import random
from typing import Dict, Any, Optional
from datetime import datetime
from pathlib import Path

from src.config import MARKET, LOGGER
from src.utils import format_number, format_percentage


class MarketData:
    """
    Market data fetcher and analyzer.
    
    Features:
    - DexScreener API integration
    - Price change detection
    - Historical data tracking
    - Price action analysis
    """
    
    def __init__(self):
        """Initialize market data manager."""
        self.state_file = MARKET.DATA_DIR if hasattr(MARKET, 'DATA_DIR') else Path("data/state.json")
        self.state = self._load_state()
        
        LOGGER.info("[Market] Market data module initialized")
    
    def _load_state(self) -> Dict[str, Any]:
        """
        Load saved state from file.
        
        Returns:
            State dictionary
        """
        if self.state_file.exists():
            try:
                with open(self.state_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                LOGGER.warning(f"[Market] Failed to load state: {e}")
        
        return {
            "last_price": 0,
            "last_update": None,
            "last_post_time": None,
            "price_history": []
        }
    
    def _save_state(self) -> None:
        """Save current state to file."""
        try:
            with open(self.state_file, 'w') as f:
                json.dump(self.state, f, indent=2)
        except Exception as e:
            LOGGER.error(f"[Market] Failed to save state: {e}")
    
    def get_token_data(self, token_address: str) -> Dict[str, Any]:
        """
        Fetch token data from DexScreener API (free).
        
        Args:
            token_address: Token contract address
        
        Returns:
            Token data dictionary
        """
        try:
            url = f"{MARKET.DEXSCREENER_API}/{token_address}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if "pair" in data:
                    pair = data["pair"]
                    return {
                        "address": pair.get("pairAddress", ""),
                        "base_token": pair.get("baseToken", {}).get("symbol", "?"),
                        "quote_token": pair.get("quoteToken", "?"),
                        "price": float(pair.get("priceUsd", 0)),
                        "price_change_1h": pair.get("priceChange", {}).get("h1", 0),
                        "price_change_24h": pair.get("priceChange", {}).get("h24", 0),
                        "liquidity": pair.get("liquidity", {}).get("usd", 0),
                        "volume_24h": pair.get("volume", {}).get("h24", 0),
                        "market_cap": pair.get("fdv", 0),
                        "txns_24h": pair.get("txns", {}).get("h24", 0),
                        "timestamp": datetime.now().isoformat()
                    }
            
            LOGGER.warning(f"[Market] No data for {token_address}")
            return self._empty_data()
            
        except requests.exceptions.Timeout:
            LOGGER.error("[Market] API timeout")
            return self._empty_data()
        except requests.exceptions.RequestException as e:
            LOGGER.error(f"[Market] API request failed: {e}")
            return self._empty_data()
        except Exception as e:
            LOGGER.error(f"[Market] Unexpected error: {e}")
            return self._empty_data()
    
    def _empty_data(self) -> Dict[str, Any]:
        """
        Return empty data structure for errors.
        
        Returns:
            Empty data dictionary
        """
        return {
            "address": "",
            "base_token": "?",
            "quote_token": "?",
            "price": 0,
            "price_change_1h": 0,
            "price_change_24h": 0,
            "liquidity": 0,
            "volume_24h": 0,
            "market_cap": 0,
            "timestamp": datetime.now().isoformat(),
            "error": True
        }
    
    def analyze_price_action(self, current_price: float) -> Dict[str, Any]:
        """
        Analyze price change from last check.
        
        Args:
            current_price: Current token price
        
        Returns:
            Analysis result dictionary
        """
        last_price = self.state.get("last_price", 0)
        
        if last_price == 0:
            # First time - just store price
            self.state["last_price"] = current_price
            self._save_state()
            return {
                "action": "initial",
                "change_percent": 0,
                "direction": "neutral"
            }
        
        # Calculate percentage change
        change = ((current_price - last_price) / last_price) * 100
        
        # Store in history
        history = self.state.get("price_history", [])
        history.append({
            "price": current_price,
            "change": change,
            "time": datetime.now().isoformat()
        })
        
        # Keep last 100 data points
        history = history[-100:]
        self.state["price_history"] = history
        
        # Update last price
        self.state["last_price"] = current_price
        self._save_state()
        
        # Determine action based on threshold
        threshold = MARKET.PRICE_THRESHOLD
        
        if change > threshold:
            direction = "up"
            action = "price_up"
        elif change < -threshold:
            direction = "down"
            action = "price_down"
        else:
            direction = "neutral"
            action = "neutral"
        
        return {
            "action": action,
            "change_percent": round(change, 2),
            "direction": direction
        }
    
    def should_post_generic(self) -> bool:
        """
        Determine if it's time for a generic post.
        
        Returns:
            True if should post, False otherwise
        """
        last_post = self.state.get("last_post_time")
        
        if not last_post:
            return True
        
        # Calculate time since last post
        try:
            from datetime import datetime as dt
            last_time = dt.fromisoformat(last_post)
            elapsed = (dt.now() - last_time).total_seconds()
            
            # Calculate interval range
            min_interval = MARKET.POLL_INTERVAL * 6
            max_interval = MARKET.POLL_INTERVAL * 24
            
            if elapsed > min_interval:
                # Add randomness to feel more human
                should_post = elapsed > random.uniform(min_interval, max_interval)
                return should_post
            
            return False
            
        except Exception:
            return True
    
    def mark_posted(self) -> None:
        """Mark that a post was made."""
        self.state["last_post_time"] = datetime.now().isoformat()
        self._save_state()
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get market statistics.
        
        Returns:
            Statistics dictionary
        """
        history = self.state.get("price_history", [])
        
        if not history:
            return {"data_points": 0}
        
        prices = [h["price"] for h in history if h["price"] > 0]
        
        return {
            "data_points": len(history),
            "current_price": prices[-1] if prices else 0,
            "highest_price": max(prices) if prices else 0,
            "lowest_price": min(prices) if prices else 0,
            "last_update": self.state.get("last_update"),
            "price_history_count": len(history)
        }
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get market module status.
        
        Returns:
            Status dictionary
        """
        return {
            "poll_interval": MARKET.POLL_INTERVAL,
            "price_threshold": MARKET.PRICE_THRESHOLD,
            "state_file": str(self.state_file),
            "data_points": len(self.state.get("price_history", []))
        }
