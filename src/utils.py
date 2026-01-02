# =============================================================================
# Utility Functions Module
# Solana Meme Coin AI Agent
# Author: qalamhiphop
# =============================================================================

"""
Utility functions for logging, error handling, and helper methods.
"""

import logging
import functools
import time
import sys
from typing import Callable, Any, Optional
from datetime import datetime

# Get module logger
LOGGER = logging.getLogger(__name__)


# =============================================================================
# Decorators
# =============================================================================

def retry_on_exception(
    max_retries: int = 3, 
    delay: float = 1.0, 
    backoff: float = 2.0,
    exceptions: tuple = (Exception,)
):
    """
    Decorator to retry a function on exception.
    
    Args:
        max_retries: Maximum number of retry attempts
        delay: Initial delay between retries (seconds)
        backoff: Multiplier for delay after each failure
        exceptions: Tuple of exceptions to catch
    
    Returns:
        Decorated function
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            current_delay = delay
            last_exception = None
            
            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt < max_retries:
                        LOGGER.warning(
                            f"Attempt {attempt + 1}/{max_retries + 1} failed: {e}. "
                            f"Retrying in {current_delay:.1f}s..."
                        )
                        time.sleep(current_delay)
                        current_delay *= backoff
                    else:
                        LOGGER.error(
                            f"All {max_retries + 1} attempts failed: {e}"
                        )
                        raise
            
            raise last_exception
        
        return wrapper
    return decorator


def log_execution_time(func: Callable) -> Callable:
    """
    Decorator to log function execution time.
    
    Args:
        func: Function to decorate
    
    Returns:
        Decorated function
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        
        execution_time = end_time - start_time
        LOGGER.debug(
            f"Function '{func.__name__}' executed in {execution_time:.4f}s"
        )
        
        return result
    
    return wrapper


def handle_errors(default_return: Any = None):
    """
    Decorator to handle errors gracefully and return default value.
    
    Args:
        default_return: Value to return on error
    
    Returns:
        Decorated function
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            try:
                return func(*args, **kwargs)
            except Exception as e:
                LOGGER.error(f"Error in {func.__name__}: {e}")
                return default_return
        
        return wrapper
    return decorator


# =============================================================================
# Helper Functions
# =============================================================================

def format_number(number: float, decimals: int = 2) -> str:
    """
    Format a number with thousand separators and decimal places.
    
    Args:
        number: Number to format
        decimals: Number of decimal places
    
    Returns:
        Formatted number string
    """
    try:
        return f"{number:,.{decimals}f}"
    except (ValueError, TypeError):
        return str(number)


def format_currency(amount: float, currency: str = "$") -> str:
    """
    Format an amount as currency.
    
    Args:
        amount: Amount to format
        currency: Currency symbol
    
    Returns:
        Formatted currency string
    """
    try:
        if amount >= 1_000_000_000:
            return f"{currency}{amount/1_000_000_000:.2f}B"
        elif amount >= 1_000_000:
            return f"{currency}{amount/1_000_000:.2f}M"
        elif amount >= 1_000:
            return f"{currency}{amount/1_000:.2f}K"
        else:
            return f"{currency}{format_number(amount, 4)}"
    except (ValueError, TypeError):
        return f"{currency}0.00"


def format_percentage(value: float, decimals: int = 2) -> str:
    """
    Format a value as percentage.
    
    Args:
        value: Value to format
        decimals: Number of decimal places
    
    Returns:
        Formatted percentage string with sign
    """
    try:
        sign = "+" if value > 0 else ""
        return f"{sign}{value:.{decimals}f}%"
    except (ValueError, TypeError):
        return "0.00%"


def format_time_ago(timestamp: datetime) -> str:
    """
    Format a timestamp as time ago (e.g., "2 hours ago").
    
    Args:
        timestamp: Datetime object
    
    Returns:
        Human-readable time difference
    """
    try:
        now = datetime.now()
        diff = now - timestamp
        
        seconds = diff.total_seconds()
        
        if seconds < 60:
            return "just now"
        elif seconds < 3600:
            minutes = int(seconds / 60)
            return f"{minutes}m ago"
        elif seconds < 86400:
            hours = int(seconds / 3600)
            return f"{hours}h ago"
        elif seconds < 604800:
            days = int(seconds / 86400)
            return f"{days}d ago"
        else:
            return timestamp.strftime("%Y-%m-%d")
    except Exception:
        return "unknown"


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Truncate text to a maximum length.
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        suffix: Suffix to add when truncating
    
    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix


def parse_timestamp(timestamp_str: str) -> Optional[datetime]:
    """
    Parse a timestamp string into datetime object.
    
    Args:
        timestamp_str: Timestamp string in ISO format
    
    Returns:
        Datetime object or None if parsing fails
    """
    try:
        return datetime.fromisoformat(timestamp_str.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        return None


def safe_divide(a: float, b: float, default: float = 0.0) -> float:
    """
    Safely divide two numbers, returning default on division by zero.
    
    Args:
        a: Numerator
        b: Denominator
        default: Value to return if denominator is zero
    
    Returns:
        Division result or default
    """
    try:
        if b == 0:
            return default
        return a / b
    except (ZeroDivisionError, TypeError, ValueError):
        return default


def clamp_value(value: float, min_val: float, max_val: float) -> float:
    """
    Clamp a value between minimum and maximum.
    
    Args:
        value: Value to clamp
        min_val: Minimum allowed value
        max_val: Maximum allowed value
    
    Returns:
        Clamped value
    """
    return max(min_val, min(value, max_val))


# =============================================================================
# Console Output Helpers
# =============================================================================

def print_banner():
    """Print application banner."""
    banner = """
    ╔════════════════════════════════════════════════════════════╗
    ║       Solana Meme Coin AI Agent v1.0                       ║
    ║                    by qalamhiphop                          ║
    ╚════════════════════════════════════════════════════════════╝
    """
    print(banner)


def print_status(label: str, value: str, status: str = "OK"):
    """
    Print a status line.
    
    Args:
        label: Status label
        value: Status value
        status: Status indicator (OK, FAIL, WARN)
    """
    status_colors = {
        "OK": "\033[92m",
        "FAIL": "\033[91m",
        "WARN": "\033[93m",
        "INFO": "\033[94m"
    }
    
    color = status_colors.get(status, "\033[0m")
    reset = "\033[0m"
    
    print(f"{color}[{status}]{reset} {label}: {value}")


# =============================================================================
# Exit Handlers
# =============================================================================

def graceful_shutdown(signum=None, frame=None):
    """
    Handle graceful shutdown on SIGINT/SIGTERM.
    
    Args:
        signum: Signal number
        frame: Current stack frame
    """
    LOGGER.info("🛑 Shutting down gracefully...")
    sys.exit(0)


# Register signal handlers
import signal
signal.signal(signal.SIGINT, graceful_shutdown)
signal.signal(signal.SIGTERM, graceful_shutdown)
