# =============================================================================
# Core Tests
# Solana Meme Coin AI Agent
# Author: qalamhiphop
# =============================================================================

"""
Unit tests for core modules.
"""

import pytest
import os
import sys
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))


# =============================================================================
# Test Configuration
# =============================================================================

@pytest.fixture(autouse=True)
def setup_test_env(tmp_path, monkeypatch):
    """Setup test environment."""
    # Set test environment variables
    monkeypatch.setenv("AI_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "test_key")
    monkeypatch.setenv("SOLANA_PRIVATE_KEY", "")
    monkeypatch.setenv("DRY_RUN", "true")
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    
    # Create temp data directory
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    monkeypatch.chdir(tmp_path)


# =============================================================================
# Config Tests
# =============================================================================

class TestConfig:
    """Tests for configuration module."""
    
    def test_config_loads(self):
        """Test that config loads without errors."""
        from src.config import AI, SOLANA, MARKET, SYSTEM
        assert AI is not None
        assert SOLANA is not None
        assert MARKET is not None
        assert SYSTEM is not None
    
    def test_dry_run_default(self):
        """Test that dry run defaults to false."""
        from src.config import SYSTEM
        # Should be true because we set it in fixture
        assert SYSTEM.DRY_RUN is True
    
    def test_market_poll_interval(self):
        """Test market poll interval configuration."""
        from src.config import MARKET
        assert isinstance(MARKET.POLL_INTERVAL, int)
        assert MARKET.POLL_INTERVAL > 0


# =============================================================================
# Utils Tests
# =============================================================================

class TestUtils:
    """Tests for utility functions."""
    
    def test_format_number(self):
        """Test number formatting."""
        from src.utils import format_number
        assert format_number(1234.567) == "1,234.57"
        assert format_number(1000000) == "1,000,000.00"
    
    def test_format_currency(self):
        """Test currency formatting."""
        from src.utils import format_currency
        assert "$" in format_currency(1000)
        assert "K" in format_currency(1500)
        assert "M" in format_currency(1500000)
        assert "B" in format_currency(1500000000)
    
    def test_format_percentage(self):
        """Test percentage formatting."""
        from src.utils import format_percentage
        assert format_percentage(5.5) == "+5.50%"
        assert format_percentage(-3.2) == "-3.20%"
        assert format_percentage(0) == "0.00%"
    
    def test_truncate_text(self):
        """Test text truncation."""
        from src.utils import truncate_text
        assert len(truncate_text("hello world", 5)) <= 8
        assert truncate_text("hi", 10) == "hi"
    
    def test_safe_divide(self):
        """Test safe division."""
        from src.utils import safe_divide
        assert safe_divide(10, 2) == 5.0
        assert safe_divide(10, 0) == 0.0
        assert safe_divide(10, 0, default=99) == 99
    
    def test_clamp_value(self):
        """Test value clamping."""
        from src.utils import clamp_value
        assert clamp_value(5, 0, 10) == 5
        assert clamp_value(15, 0, 10) == 10
        assert clamp_value(-5, 0, 10) == 0


# =============================================================================
# AI Engine Tests
# =============================================================================

class TestAIEngine:
    """Tests for AI engine module."""
    
    def test_engine_initializes(self):
        """Test that AI engine initializes."""
        from src.ai_engine import AIAgentEngine
        engine = AIAgentEngine()
        assert engine is not None
    
    def test_fallback_response(self):
        """Test fallback response generation."""
        from src.ai_engine import AIAgentEngine
        engine = AIAgentEngine()
        response = engine._fallback_response()
        assert isinstance(response, str)
        assert len(response) > 0
    
    def test_cleanup_response(self):
        """Test response cleanup."""
        from src.ai_engine import AIAgentEngine
        engine = AIAgentEngine()
        
        # Test truncation
        long_text = "a" * 300
        cleaned = engine._cleanup_response(long_text)
        assert len(cleaned) <= 280
    
    def test_sentiment_analysis(self):
        """Test simple sentiment analysis."""
        from src.ai_engine import AIAgentEngine
        engine = AIAgentEngine()
        
        bullish = engine.analyze_sentiment("We mooning! LFG 🚀")
        assert bullish["sentiment"] == "bullish"
        
        bearish = engine.analyze_sentiment("Dump and panic sell!")
        assert bearish["sentiment"] == "bearish"
        
        neutral = engine.analyze_sentiment("Hello world")
        assert neutral["sentiment"] == "neutral"


# =============================================================================
# Market Data Tests
# =============================================================================

class TestMarketData:
    """Tests for market data module."""
    
    def test_market_data_initializes(self):
        """Test that market data module initializes."""
        from src.market_data import MarketData
        md = MarketData()
        assert md is not None
        assert md.state is not None
    
    def test_empty_data_structure(self):
        """Test empty data structure."""
        from src.market_data import MarketData
        md = MarketData()
        empty = md._empty_data()
        assert empty["error"] is True
        assert empty["price"] == 0
    
    def test_analyze_price_action_initial(self):
        """Test initial price analysis."""
        from src.market_data import MarketData
        md = MarketData()
        result = md.analyze_price_action(1.0)
        assert result["action"] == "initial"
        assert result["change_percent"] == 0
    
    def test_price_up_detection(self):
        """Test price increase detection."""
        from src.market_data import MarketData
        md = MarketData()
        
        # First reading
        md.analyze_price_action(1.0)
        
        # Second reading (10% increase)
        result = md.analyze_price_action(1.1)
        assert result["direction"] == "up"
        assert result["change_percent"] == 10.0
    
    def test_price_down_detection(self):
        """Test price decrease detection."""
        from src.market_data import MarketData
        md = MarketData()
        
        # First reading
        md.analyze_price_action(1.0)
        
        # Second reading (10% decrease)
        result = md.analyze_price_action(0.9)
        assert result["direction"] == "down"
        assert result["change_percent"] == -10.0


# =============================================================================
# Social Manager Tests
# =============================================================================

class TestSocialManager:
    """Tests for social media manager module."""
    
    def test_social_manager_initializes(self):
        """Test that social manager initializes."""
        from src.social_manager import SocialManager
        sm = SocialManager()
        assert sm is not None
    
    def test_status_without_config(self):
        """Test status when not configured."""
        from src.social_manager import SocialManager
        sm = SocialManager()
        status = sm.get_status()
        assert "telegram" in status
        assert "twitter" in status
        assert status["telegram"] is False or status["twitter"] is False


# =============================================================================
# Solana Client Tests
# =============================================================================

class TestSolanaClient:
    """Tests for Solana client module."""
    
    def test_client_initializes_without_wallet(self):
        """Test client initialization without wallet."""
        from src.solana_client import SolanaClient
        sc = SolanaClient()
        assert sc is not None
        assert sc.wallet is None
    
    def test_get_balance_without_wallet(self):
        """Test balance check without wallet."""
        from src.solana_client import SolanaClient
        sc = SolanaClient()
        balance = sc.get_balance()
        assert "error" in balance
        assert balance["sol"] == 0
    
    def test_get_wallet_address_without_wallet(self):
        """Test wallet address without configured wallet."""
        from src.solana_client import SolanaClient
        sc = SolanaClient()
        address = sc.get_wallet_address()
        assert address is None
    
    def test_get_status(self):
        """Test status retrieval."""
        from src.solana_client import SolanaClient
        sc = SolanaClient()
        status = sc.get_status()
        assert "connected" in status
        assert "wallet_configured" in status
        assert status["wallet_configured"] is False


# =============================================================================
# Prompts Tests
# =============================================================================

class TestPrompts:
    """Tests for prompts module."""
    
    def test_get_persona(self):
        """Test persona retrieval."""
        from src.prompts import get_persona
        persona = get_persona("chaotic_degen")
        assert "system_prompt" in persona
        assert "price_up_template" in persona
    
    def test_get_default_persona(self):
        """Test default persona fallback."""
        from src.prompts import get_persona
        persona = get_persona("unknown_persona")
        assert "system_prompt" in persona
    
    def test_list_personas(self):
        """Test listing all personas."""
        from src.prompts import list_personas
        personas = list_personas()
        assert isinstance(personas, list)
        assert len(personas) > 0
        assert "chaotic_degen" in personas


# =============================================================================
# Run Tests
# =============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
