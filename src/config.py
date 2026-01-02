# =============================================================================
# Configuration Module
# Solana Meme Coin AI Agent
# Author: qalamhiphop
# =============================================================================

"""
Central configuration management module.
Loads environment variables and provides access to all settings.
"""

import os
import logging
from pathlib import Path
from typing import Any, Dict, Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get base directory
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)


# =============================================================================
# Logging Configuration
# =============================================================================

def setup_logging(log_level: str = "INFO") -> logging.Logger:
    """
    Configure logging for the application.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
    
    Returns:
        Configured logger instance
    """
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Create logger
    logger = logging.getLogger("SolanaMemeAgent")
    logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))
    
    # Clear existing handlers
    logger.handlers.clear()
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(logging.Formatter(log_format))
    logger.addHandler(console_handler)
    
    # File handler
    file_handler = logging.FileHandler(LOG_DIR / "agent.log")
    file_handler.setFormatter(logging.Formatter(log_format))
    logger.addHandler(file_handler)
    
    return logger


# =============================================================================
# AI Settings
# =============================================================================

class AISettings:
    """Settings for AI/LLM integration."""
    
    # Provider selection: 'huggingface' or 'gemini'
    PROVIDER: str = os.getenv("AI_PROVIDER", "gemini")
    
    # Personality mode: chaotic_degen, analyst, shitposter, wise_sage
    PERSONALITY: str = os.getenv("AI_PERSONALITY", "chaotic_degen")
    
    # Maximum tokens in response
    MAX_TOKENS: int = int(os.getenv("AI_MAX_TOKENS", 150))
    
    # Google Gemini settings (free tier)
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
    
    # Hugging Face settings (alternative)
    HUGGINGFACE_API_KEY: str = os.getenv("HUGGINGFACE_API_KEY", "")
    HUGGINGFACE_MODEL: str = os.getenv(
        "HUGGINGFACE_MODEL", "mistralai/Mistral-7B-Instruct-v0.2"
    )
    
    @property
    def is_configured(self) -> bool:
        """Check if AI is properly configured."""
        if self.PROVIDER == "gemini":
            return bool(self.GEMINI_API_KEY)
        elif self.PROVIDER == "huggingface":
            return bool(self.HUGGINGFACE_API_KEY)
        return False


# =============================================================================
# Solana Blockchain Settings
# =============================================================================

class SolanaSettings:
    """Settings for Solana blockchain integration."""
    
    # RPC endpoint URL
    RPC_URL: str = os.getenv(
        "SOLANA_RPC_URL", "https://api.mainnet-beta.solana.com"
    )
    
    # Private key in Base58 format
    PRIVATE_KEY: str = os.getenv("SOLANA_PRIVATE_KEY", "")
    
    # Token address to monitor
    TARGET_TOKEN_ADDRESS: str = os.getenv("TARGET_TOKEN_ADDRESS", "")
    
    @property
    def is_configured(self) -> bool:
        """Check if Solana is properly configured."""
        return bool(self.PRIVATE_KEY)
    
    @property
    def wallet_address(self) -> Optional[str]:
        """Get wallet public address from private key."""
        if not self.PRIVATE_KEY:
            return None
        try:
            from solana.keypair import Keypair
            kp = Keypair.from_base58_string(self.PRIVATE_KEY)
            return str(kp.pubkey())
        except Exception:
            return None


# =============================================================================
# Social Media Settings
# =============================================================================

class SocialSettings:
    """Settings for social media integration."""
    
    # Telegram settings
    TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    TELEGRAM_CHAT_ID: str = os.getenv("TELEGRAM_CHAT_ID", "")
    TELEGRAM_MONITOR_CHAT: str = os.getenv("TELEGRAM_MONITOR_CHAT", "")
    
    @property
    def telegram_enabled(self) -> bool:
        """Check if Telegram is configured."""
        return bool(self.TELEGRAM_BOT_TOKEN and self.TELEGRAM_CHAT_ID)
    
    # Twitter/X settings
    X_API_KEY: str = os.getenv("X_API_KEY", "")
    X_API_SECRET: str = os.getenv("X_API_SECRET", "")
    X_ACCESS_TOKEN: str = os.getenv("X_ACCESS_TOKEN", "")
    X_ACCESS_SECRET: str = os.getenv("X_ACCESS_SECRET", "")
    
    @property
    def twitter_enabled(self) -> bool:
        """Check if Twitter is configured."""
        return bool(
            self.X_API_KEY and self.X_API_SECRET and 
            self.X_ACCESS_TOKEN and self.X_ACCESS_SECRET
        )


# =============================================================================
# Market Data Settings
# =============================================================================

class MarketSettings:
    """Settings for market data and monitoring."""
    
    # Poll interval in seconds
    POLL_INTERVAL: int = int(os.getenv("MARKET_POLL_INTERVAL", 600))
    
    # Price change threshold percentage
    PRICE_THRESHOLD: float = float(os.getenv("PRICE_THRESHOLD", 3.0))
    
    # DexScreener API endpoint
    DEXSCREENER_API: str = os.getenv(
        "DEXSCREENER_API", "https://api.dexscreener.com/latest/dex/tokens"
    )


# =============================================================================
# System Settings
# =============================================================================

class SystemSettings:
    """General system settings."""
    
    # Dry run mode (no actual posts/transactions)
    DRY_RUN: bool = os.getenv("DRY_RUN", "false").lower() == "true"
    
    # Post interval ranges in seconds
    MIN_POST_INTERVAL: int = int(os.getenv("MIN_POST_INTERVAL", 7200))
    MAX_POST_INTERVAL: int = int(os.getenv("MAX_POST_INTERVAL", 21600))
    
    # Log level
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # Module enable/disable flags
    ENABLE_AI: bool = True
    ENABLE_SOLANA: bool = True
    ENABLE_SOCIAL: bool = True
    ENABLE_MARKET: bool = True


# =============================================================================
# Global Instances
# =============================================================================

# Create global settings instances
AI = AISettings()
SOLANA = SolanaSettings()
SOCIAL = SocialSettings()
MARKET = MarketSettings()
SYSTEM = SystemSettings()

# Setup logging
LOGGER = setup_logging(SYSTEM.LOG_LEVEL)


# =============================================================================
# Configuration Validation
# =============================================================================

def validate_config() -> Dict[str, Any]:
    """
    Validate the complete configuration.
    
    Returns:
        Dictionary with validation results
    """
    results = {
        "ai_configured": AI.is_configured,
        "solana_configured": SOLANA.is_configured,
        "telegram_enabled": SOCIAL.telegram_enabled,
        "twitter_enabled": SOCIAL.twitter_enabled,
        "all_good": False
    }
    
    # Check minimum requirements
    if not AI.is_configured:
        LOGGER.warning("AI provider not configured")
    
    if not SOLANA.is_configured:
        LOGGER.warning("Solana wallet not configured")
    
    results["all_good"] = AI.is_configured or SOLANA.is_configured
    
    return results


def print_config_status(logger: logging.Logger) -> None:
    """Print configuration status to logger."""
    logger.info("=" * 60)
    logger.info("CONFIGURATION STATUS")
    logger.info("=" * 60)
    logger.info(f"AI Provider: {AI.PROVIDER}")
    logger.info(f"AI Configured: {AI.is_configured}")
    logger.info(f"Solana Configured: {SOLANA.is_configured}")
    logger.info(f"Wallet Address: {SOLANA.wallet_address}")
    logger.info(f"Telegram Enabled: {SOCIAL.telegram_enabled}")
    logger.info(f"Twitter Enabled: {SOCIAL.twitter_enabled}")
    logger.info(f"Dry Run Mode: {SYSTEM.DRY_RUN}")
    logger.info(f"Market Poll Interval: {MARKET.POLL_INTERVAL}s")
    logger.info(f"Price Threshold: {MARKET.PRICE_THRESHOLD}%")
    logger.info("=" * 60)
