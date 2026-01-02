# =============================================================================
# Solana Client Module
# Solana Meme Coin AI Agent
# Author: qalamhiphop
# =============================================================================

"""
Solana blockchain integration module.
Handles wallet operations, balance checks, and transactions.
"""

import logging
from typing import Dict, Any, Optional, List
from datetime import datetime

from solana.rpc.api import Client
from solana.keypair import Keypair
from solana.rpc.commitment import Confirmed
from solana.system_program import TransferParams, transfer
from solders.pubkey import Pubkey

from src.config import SOLANA, SYSTEM, LOGGER
from src.utils import format_number, retry_on_exception


class SolanaClient:
    """
    Client for Solana blockchain operations.
    
    This class handles:
    - Wallet initialization and management
    - Balance checks (SOL and tokens)
    - Transaction creation and signing
    - Transaction history retrieval
    """
    
    def __init__(self):
        """Initialize Solana client with configured RPC and wallet."""
        self.client = Client(SOLANA.RPC_URL)
        self.wallet: Optional[Keypair] = None
        self._init_wallet()
        
        if self.wallet:
            LOGGER.info(f"[Solana] Client initialized: {self.wallet.pubkey()}")
        else:
            LOGGER.warning("[Solana] No wallet configured - running in read-only mode")
    
    def _init_wallet(self) -> None:
        """Initialize wallet from private key."""
        if not SOLANA.PRIVATE_KEY:
            LOGGER.warning("[Solana] No private key provided")
            return
        
        try:
            self.wallet = Keypair.from_base58_string(SOLANA.PRIVATE_KEY)
            LOGGER.info(f"[Solana] Wallet loaded successfully")
        except Exception as e:
            LOGGER.error(f"[Solana] Failed to load wallet: {e}")
            self.wallet = None
    
    @retry_on_exception(max_retries=3, delay=1.0)
    def get_balance(self) -> Dict[str, Any]:
        """
        Get SOL balance of the wallet.
        
        Returns:
            Dictionary with SOL balance and USD value
        """
        try:
            if not self.wallet:
                return {
                    "sol": 0.0,
                    "usd": 0.0,
                    "lamports": 0,
                    "error": "No wallet configured"
                }
            
            response = self.client.get_balance(self.wallet.pubkey())
            lamports = response.value
            sol_balance = lamports / 1e9
            
            # Estimate USD value (could be improved with price API)
            sol_price_usd = 100.0  # Placeholder
            usd_value = sol_balance * sol_price_usd
            
            return {
                "sol": round(sol_balance, 6),
                "usd": round(usd_value, 2),
                "lamports": lamports,
                "address": str(self.wallet.pubkey())
            }
            
        except Exception as e:
            LOGGER.error(f"[Solana] Get balance failed: {e}")
            return {"sol": 0.0, "usd": 0.0, "error": str(e)}
    
    def get_token_balance(self, token_address: str) -> Dict[str, Any]:
        """
        Get balance of a specific SPL token.
        
        Args:
            token_address: Address of the token
        
        Returns:
            Token balance information
        """
        try:
            if not self.wallet:
                return {"balance": 0, "error": "No wallet configured"}
            
            # Get token accounts owned by wallet
            response = self.client.get_token_accounts_by_owner(
                self.wallet.pubkey(),
                Pubkey.from_string(token_address)
            )
            
            if response.value:
                # Parse account data (simplified)
                account_data = response.value[0].account.data
                # In production, use spl.token.parser
                balance = 0  # Placeholder
                return {"balance": balance}
            
            return {"balance": 0}
            
        except Exception as e:
            LOGGER.error(f"[Solana] Get token balance failed: {e}")
            return {"balance": 0, "error": str(e)}
    
    @retry_on_exception(max_retries=3, delay=2.0)
    def transfer_sol(
        self, 
        recipient: str, 
        amount_sol: float
    ) -> Dict[str, Any]:
        """
        Transfer SOL to a recipient.
        
        Args:
            recipient: Recipient's wallet address
            amount_sol: Amount in SOL
        
        Returns:
            Transaction result
        """
        try:
            if not self.wallet:
                return {"success": False, "error": "No wallet configured"}
            
            if SYSTEM.DRY_RUN:
                LOGGER.info(
                    f"[Solana] [DRY RUN] Would transfer {amount_sol} SOL "
                    f"to {recipient[:8]}...{recipient[-8:]}"
                )
                return {"success": True, "dry_run": True, "amount": amount_sol}
            
            # Validate recipient address
            try:
                recipient_pubkey = Pubkey.from_string(recipient)
            except Exception:
                return {"success": False, "error": "Invalid recipient address"}
            
            # Validate amount
            if amount_sol <= 0:
                return {"success": False, "error": "Amount must be positive"}
            
            # Check balance
            balance = self.get_balance()
            if balance.get("sol", 0) < amount_sol:
                return {
                    "success": False, 
                    "error": "Insufficient balance"
                }
            
            # Create transfer
            params = TransferParams(
                from_pubkey=self.wallet.pubkey(),
                to_pubkey=recipient_pubkey,
                lamports=int(amount_sol * 1e9)
            )
            
            # Send transaction
            result = self.client.send_transfer(params)
            
            if result.value:
                LOGGER.info(
                    f"[Solana] Transfer successful: {amount_sol} SOL to "
                    f"{recipient[:8]}...{recipient[-8:]}"
                )
                return {
                    "success": True,
                    "signature": str(result.value),
                    "amount": amount_sol,
                    "recipient": recipient[:8] + "..."
                }
            else:
                return {"success": False, "error": "Transfer failed"}
                
        except Exception as e:
            LOGGER.error(f"[Solana] Transfer failed: {e}")
            return {"success": False, "error": str(e)}
    
    def get_wallet_address(self) -> Optional[str]:
        """
        Get the wallet public address.
        
        Returns:
            Wallet address string or None
        """
        if self.wallet:
            return str(self.wallet.pubkey())
        return None
    
    def get_recent_transactions(
        self, 
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Get recent transactions for the wallet.
        
        Args:
            limit: Maximum number of transactions to return
        
        Returns:
            List of transaction info dictionaries
        """
        try:
            if not self.wallet:
                return []
            
            signatures = self.client.get_signatures_for_address(
                self.wallet.pubkey(),
                limit=limit
            )
            
            transactions = []
            for sig in signatures.value:
                transactions.append({
                    "signature": str(sig.signature),
                    "slot": sig.slot,
                    "error": sig.err is not None,
                    "timestamp": datetime.now().isoformat()
                })
            
            return transactions
            
        except Exception as e:
            LOGGER.error(f"[Solana] Get transactions failed: {e}")
            return []
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get Solana client status.
        
        Returns:
            Status dictionary
        """
        balance = self.get_balance()
        
        return {
            "connected": True,
            "wallet_configured": self.wallet is not None,
            "wallet_address": self.get_wallet_address(),
            "balance_sol": balance.get("sol", 0),
            "balance_usd": balance.get("usd", 0),
            "rpc_url": SOLANA.RPC_URL
        }
    
    def is_connected(self) -> bool:
        """
        Check if connected to Solana network.
        
        Returns:
            True if connected, False otherwise
        """
        try:
            self.client.get_version()
            return True
        except Exception:
            return False
