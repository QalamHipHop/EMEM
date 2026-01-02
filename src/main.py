# =============================================================================
# Main Entry Point
# Solana Meme Coin AI Agent
# Author: qalamhiphop
# =============================================================================

"""
Main application entry point for Solana Meme Coin AI Agent.
Handles initialization, scheduling, and graceful shutdown.
"""

import signal
import sys
import random
import time
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from flask import Flask, jsonify

# Import configuration and logging
from src.config import (
    SYSTEM, SOLANA, AI, MARKET, SOCIAL,
    LOGGER, print_config_status
)

# Import core modules
from src.ai_engine import AIAgentEngine
from src.solana_client import SolanaClient
from src.social_manager import SocialManager
from src.market_data import MarketData

# Initialize Flask for health checks
app = Flask(__name__)


# =============================================================================
# Flask Routes
# =============================================================================

@app.route('/')
def index():
    """Application status page."""
    return jsonify({
        "status": "online",
        "agent": "Solana Meme Coin AI Agent",
        "version": "1.0.0",
        "author": "qalamhiphop",
        "time": datetime.now().isoformat()
    })


@app.route('/health')
def health():
    """Health check endpoint."""
    return jsonify({"status": "healthy"})


@app.route('/stats')
def stats():
    """Application statistics."""
    return jsonify({
        "market": market_data.get_stats(),
        "wallet": solana_client.get_balance(),
        "social": social_manager.get_status(),
        "ai": ai_engine.get_status()
    })


# =============================================================================
# Main Agent Class
# =============================================================================

class MemeAgent:
    """
    Main agent class that orchestrates all components.
    
    This class:
    - Initializes all modules
    - Runs scheduled jobs
    - Handles agent lifecycle
    """
    
    def __init__(self):
        """Initialize the agent and all subsystems."""
        LOGGER.info("=" * 60)
        LOGGER.info("🤖 Solana Meme Coin AI Agent v1.0")
        LOGGER.info("   Author: qalamhiphop")
        LOGGER.info("=" * 60)
        
        # Initialize modules
        self.ai_engine = AIAgentEngine()
        self.solana_client = SolanaClient()
        self.social_manager = SocialManager()
        self.market_data = MarketData()
        
        # Scheduler
        self.scheduler = BackgroundScheduler()
        self.running = True
        
        # Print configuration status
        print_config_status(LOGGER)
        
        LOGGER.info("✅ Agent initialized successfully")
    
    def log_status(self) -> None:
        """Log current system status."""
        solana_status = self.solana_client.get_status()
        social_status = self.social_manager.get_status()
        market_stats = self.market_data.get_stats()
        
        LOGGER.info("=" * 50)
        LOGGER.info("📊 SYSTEM STATUS")
        LOGGER.info(f"   Wallet: {solana_status.get('wallet_address', 'N/A')}")
        LOGGER.info(f"   Balance: {solana_status.get('balance_sol', 0):.4f} SOL")
        LOGGER.info(f"   Social: Telegram={social_status['telegram']}, Twitter={social_status['twitter']}")
        LOGGER.info(f"   Market Data: {market_stats.get('data_points', 0)} points")
        LOGGER.info("=" * 50)
    
    def job_market_check(self) -> None:
        """
        Scheduled job: Check market data and respond to changes.
        """
        LOGGER.info("[Job] Running market check...")
        
        if not SOLANA.TARGET_TOKEN_ADDRESS:
            LOGGER.warning("[Job] No token address configured")
            return
        
        # Fetch market data
        data = self.market_data.get_token_data(SOLANA.TARGET_TOKEN_ADDRESS)
        
        if data.get("error"):
            LOGGER.warning(f"[Job] Market data error: {data}")
            return
        
        price = data.get("price", 0)
        change_1h = data.get("price_change_1h", 0)
        
        LOGGER.info(
            f"[Job] Price: ${price:.6f}, "
            f"1h Change: {change_1h}%, "
            f"Volume: ${data.get('volume_24h', 0):,.0f}"
        )
        
        # Analyze price action
        analysis = self.market_data.analyze_price_action(price)
        action = analysis.get("action")
        
        # React to price changes
        if action in ["price_up", "price_down"]:
            context = {
                "change": abs(analysis["change_percent"]),
                "direction": analysis["direction"],
                "price": price,
                "token_symbol": data.get("base_token", "?")
            }
            
            # Generate content
            content = self.ai_engine.generate_content(action, context)
            
            # Post to social media
            result = self.social_manager.post_both(
                message=content,
                tweet_suffix=f"${data.get('base_token', '')} #{analysis['direction']}"
            )
            
            if result.get("telegram", {}).get("success") or result.get("twitter", {}).get("success"):
                self.market_data.mark_posted()
                LOGGER.info(f"[Job] Posted about {action}")
        
        # Random generic posts
        elif self.market_data.should_post_generic() and random.random() > 0.5:
            context = {
                "price": price,
                "token_symbol": data.get("base_token", "?"),
                "volume": data.get("volume_24h", 0)
            }
            
            content = self.ai_engine.generate_content("generic", context)
            result = self.social_manager.post_both(content)
            
            if result.get("telegram", {}).get("success"):
                self.market_data.mark_posted()
                LOGGER.info("[Job] Posted generic content")
    
    def job_wallet_report(self) -> None:
        """
        Scheduled job: Report wallet status.
        """
        LOGGER.info("[Job] Wallet report...")
        
        balance = self.solana_client.get_balance()
        transactions = self.solana_client.get_recent_transactions(3)
        
        report = f"""💰 **Wallet Status**
SOL: {balance.get('sol', 0):.4f} (${balance.get('usd', 0):.2f})
Recent TXs: {len(transactions)}
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"""
        
        self.social_manager.post_telegram(report)
    
    def job_ai_insight(self) -> None:
        """
        Scheduled job: Generate AI insight post.
        """
        LOGGER.info("[Job] AI insight generation...")
        
        balance = self.solana_client.get_balance()
        market_data = {}
        
        if SOLANA.TARGET_TOKEN_ADDRESS:
            market_data = self.market_data.get_token_data(SOLANA.TARGET_TOKEN_ADDRESS)
        
        context = {
            "wallet_balance": balance.get("sol", 0),
            "market_cap": market_data.get("market_cap", 0),
            "volume": market_data.get("volume_24h", 0),
            "time": datetime.now().strftime("%H:%M")
        }
        
        content = self.ai_engine.generate_content("generic", context)
        self.social_manager.post_both(content)
    
    def start(self) -> None:
        """Start the agent and all scheduled jobs."""
        LOGGER.info("🚀 Starting SolMeme-AutoAgent v1.0")
        
        # Log initial status
        self.log_status()
        
        # Schedule market check
        self.scheduler.add_job(
            self.job_market_check,
            'interval',
            seconds=MARKET.POLL_INTERVAL,
            id='market_check',
            replace_existing=True
        )
        LOGGER.info(f"[Scheduler] Market check every {MARKET.POLL_INTERVAL}s")
        
        # Schedule wallet reports (every 6 hours)
        self.scheduler.add_job(
            self.job_wallet_report,
            'interval',
            hours=6,
            id='wallet_report'
        )
        LOGGER.info("[Scheduler] Wallet report every 6 hours")
        
        # Schedule AI insights (random interval 4-8 hours)
        self.scheduler.add_job(
            self.job_ai_insight,
            'interval',
            hours=random.randint(4, 8),
            id='ai_insight'
        )
        LOGGER.info("[Scheduler] AI insights every 4-8 hours")
        
        # Start scheduler
        self.scheduler.start()
        LOGGER.info("✅ Scheduler started")
        
        # Run initial market check
        self.job_market_check()
        
        LOGGER.info("🎉 Agent is running! Press Ctrl+C to stop.")
    
    def stop(self) -> None:
        """Stop the agent gracefully."""
        LOGGER.info("🛑 Stopping agent...")
        self.scheduler.shutdown()
        self.running = False
        LOGGER.info("✅ Agent stopped")


# =============================================================================
# Global Instances
# =============================================================================

agent = MemeAgent()


# =============================================================================
# Signal Handlers
# =============================================================================

def signal_handler(signum, frame):
    """Handle shutdown signals."""
    LOGGER.info(f"📡 Received signal {signum}")
    agent.stop()
    sys.exit(0)


signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)


# =============================================================================
# Main Execution
# =============================================================================

if __name__ == "__main__":
    # Start the agent
    agent.start()
    
    # Run Flask for health checks (blocking)
    try:
        app.run(
            host='0.0.0.0',
            port=10000,
            debug=False,
            use_reloader=False,
            threaded=True
        )
    except KeyboardInterrupt:
        agent.stop()
