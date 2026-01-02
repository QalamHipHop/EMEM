# =============================================================================
# Social Media Manager Module
# Solana Meme Coin AI Agent
# Author: qalamhiphop
# =============================================================================

"""
Social media integration for Telegram and Twitter/X.
Handles posting, messaging, and basic interactions.
"""

import logging
import threading
from typing import Dict, Any, Callable, Optional

from src.config import SOCIAL, SYSTEM, LOGGER


class SocialManager:
    """
    Manager for social media platform integrations.
    
    Supports:
    - Telegram (posting and basic receiving)
    - Twitter/X (posting only)
    """
    
    def __init__(self):
        """Initialize social media connections."""
        self.telegram_active = False
        self.twitter_active = False
        self.telegram_bot = None
        
        self._init_telegram()
        self._init_twitter()
        
        LOGGER.info(
            f"[Social] Initialized - Telegram: {self.telegram_active}, "
            f"Twitter: {self.twitter_active}"
        )
    
    def _init_telegram(self) -> None:
        """Initialize Telegram bot connection."""
        if not SOCIAL.telegram_enabled:
            LOGGER.warning("[Social] Telegram not configured")
            return
        
        try:
            from telegram import Bot
            self.telegram_bot = Bot(token=SOCIAL.TELEGRAM_BOT_TOKEN)
            self.telegram_active = True
            LOGGER.info("[Social] Telegram initialized successfully")
        except ImportError:
            LOGGER.warning("[Social] python-telegram-bot not installed")
            self.telegram_active = False
        except Exception as e:
            LOGGER.error(f"[Social] Telegram init failed: {e}")
            self.telegram_active = False
    
    def _init_twitter(self) -> None:
        """Initialize Twitter/X API connection."""
        if not SOCIAL.twitter_enabled:
            LOGGER.warning("[Social] Twitter not configured")
            return
        
        try:
            import tweepy
            
            self.twitter_client = tweepy.Client(
                consumer_key=SOCIAL.X_API_KEY,
                consumer_secret=SOCIAL.X_API_SECRET,
                access_token=SOCIAL.X_ACCESS_TOKEN,
                access_token_secret=SOCIAL.X_ACCESS_SECRET
            )
            self.twitter_active = True
            LOGGER.info("[Social] Twitter initialized successfully")
        except ImportError:
            LOGGER.warning("[Social] tweepy not installed")
            self.twitter_active = False
        except Exception as e:
            LOGGER.error(f"[Social] Twitter init failed: {e}")
            self.twitter_active = False
    
    def post_telegram(
        self, 
        message: str, 
        chat_id: str = None
    ) -> Dict[str, Any]:
        """
        Send a message to Telegram.
        
        Args:
            message: Message text (HTML supported)
            chat_id: Target chat ID (uses default if not provided)
        
        Returns:
            Result dictionary
        """
        if not self.telegram_active:
            return {"success": False, "error": "Telegram not active"}
        
        try:
            target_chat = chat_id or SOCIAL.TELEGRAM_CHAT_ID
            
            if SYSTEM.DRY_RUN:
                LOGGER.info(f"[Social] [DRY RUN] Telegram: {message[:100]}...")
                return {"success": True, "dry_run": True}
            
            self.telegram_bot.send_message(
                chat_id=target_chat,
                text=message,
                parse_mode='HTML'
            )
            
            LOGGER.info("[Social] Telegram message sent successfully")
            return {"success": True}
            
        except Exception as e:
            LOGGER.error(f"[Social] Telegram send failed: {e}")
            return {"success": False, "error": str(e)}
    
    def post_twitter(self, tweet: str) -> Dict[str, Any]:
        """
        Send a tweet to Twitter/X.
        
        Args:
            tweet: Tweet text (max 280 chars)
        
        Returns:
            Result dictionary
        """
        if not self.twitter_active:
            return {"success": False, "error": "Twitter not active"}
        
        try:
            # Ensure tweet is within limits
            if len(tweet) > 280:
                tweet = tweet[:277] + "..."
            
            if SYSTEM.DRY_RUN:
                LOGGER.info(f"[Social] [DRY RUN] Twitter: {tweet}")
                return {"success": True, "dry_run": True}
            
            response = self.twitter_client.create_tweet(text=tweet)
            
            if response.data:
                LOGGER.info(f"[Social] Tweet sent: {response.data}")
                return {"success": True, "tweet_id": response.data.id}
            else:
                return {"success": False, "error": "No data in response"}
                
        except Exception as e:
            LOGGER.error(f"[Social] Twitter send failed: {e}")
            return {"success": False, "error": str(e)}
    
    def post_both(
        self, 
        message: str, 
        tweet_suffix: str = ""
    ) -> Dict[str, Any]:
        """
        Post to both Telegram and Twitter.
        
        Args:
            message: Message for both platforms
            tweet_suffix: Suffix for tweet (hashtags, etc.)
        
        Returns:
            Dictionary with results for each platform
        """
        results = {}
        
        # Telegram
        tg_result = self.post_telegram(message)
        results["telegram"] = tg_result
        
        # Twitter (with potential suffix)
        tweet = message[:280]
        if tweet_suffix:
            tweet = f"{tweet} {tweet_suffix}"
        
        tw_result = self.post_twitter(tweet)
        results["twitter"] = tw_result
        
        return results
    
    def start_telegram_listener(
        self, 
        callback: Callable[[str], None]
    ) -> None:
        """
        Start a listener for Telegram messages.
        
        Args:
            callback: Function to call on new message
        """
        if not self.telegram_active:
            LOGGER.warning("[Social] Cannot start listener - Telegram not active")
            return
        
        def listener_loop():
            """Background listener loop."""
            try:
                # This is a simplified listener
                # For production, use telegram.ext.Updater with webhooks
                LOGGER.info("[Social] Telegram listener started (basic mode)")
                # In production, implement proper webhook/polling
            except Exception as e:
                LOGGER.error(f"[Social] Listener error: {e}")
        
        thread = threading.Thread(target=listener_loop, daemon=True)
        thread.start()
        LOGGER.info("[Social] Telegram listener thread started")
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get social manager status.
        
        Returns:
            Status dictionary
        """
        return {
            "telegram": self.telegram_active,
            "twitter": self.twitter_active,
            "dry_run": SYSTEM.DRY_RUN
        }
