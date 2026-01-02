# =============================================================================
# AI Engine Module
# Solana Meme Coin AI Agent
# Author: qalamhiphop
# =============================================================================

"""
AI content generation and decision-making engine.
Uses LLM APIs for intelligent responses and content creation.
"""

import logging
import json
import requests
from typing import Dict, Any, Optional
from pathlib import Path

from src.config import AI, LOGGER

# Import prompts module
PROMPTS_DIR = Path(__file__).parent / "prompts.py"
if PROMPTS_DIR.exists():
    import importlib.util
    spec = importlib.util.spec_from_file_location("prompts", PROMPTS_DIR)
    prompts_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prompts_module)
    get_persona = prompts_module.get_persona
else:
    # Fallback prompts if file doesn't exist
    def get_persona(name: str) -> Dict[str, str]:
        return {
            "system_prompt": "You are a helpful AI assistant.",
            "price_up_template": "Great news! Price is up {change}%!",
            "price_down_template": "Market correction. Price down {change}%.",
            "generic_template": "Generate a crypto-related post."
        }


class AIAgentEngine:
    """
    Core AI engine for content generation and decision making.
    
    This class handles:
    - LLM API communication (Gemini/Hugging Face)
    - Persona-based content generation
    - Sentiment analysis
    - Response cleanup and formatting
    """
    
    def __init__(self):
        """Initialize the AI engine with configured persona."""
        self.persona = get_persona(AI.PERSONALITY)
        self.system_prompt = self.persona.get("system_prompt", "")
        LOGGER.info(f"[AI] Engine initialized with persona: {AI.PERSONALITY}")
    
    def generate_content(
        self, 
        template_type: str, 
        context: Dict[str, Any]
    ) -> str:
        """
        Generate content based on template type and context.
        
        Args:
            template_type: Type of template (price_up, price_down, generic)
            context: Context dictionary with variables
        
        Returns:
            Generated content string
        """
        try:
            # Select appropriate template
            if template_type == "price_up":
                template = self.persona.get(
                    "price_up_template", 
                    "Price is UP {change}%! Stay bullish!"
                )
            elif template_type == "price_down":
                template = self.persona.get(
                    "price_down_template", 
                    "Price down {change}%. Stay strong!"
                )
            else:
                template = self.persona.get(
                    "generic_template", 
                    "Generate a crypto post."
                )
            
            # Format template with context
            prompt = template.format(**context)
            
            # Generate response
            response = self._call_llm(prompt)
            
            # Cleanup and return
            cleaned_response = self._cleanup_response(response)
            LOGGER.info(f"[AI] Generated {template_type}: {cleaned_response[:50]}...")
            return cleaned_response
            
        except Exception as e:
            LOGGER.error(f"[AI] Generation failed: {e}")
            return self._fallback_response()
    
    def _call_llm(self, user_prompt: str) -> str:
        """
        Call the configured LLM API.
        
        Args:
            user_prompt: The prompt to send to LLM
        
        Returns:
            LLM response text
        """
        if AI.PROVIDER == "gemini":
            return self._call_gemini(user_prompt)
        elif AI.PROVIDER == "huggingface":
            return self._call_huggingface(user_prompt)
        else:
            LOGGER.warning(f"[AI] Unknown provider: {AI.PROVIDER}")
            return self._mock_response(user_prompt)
    
    def _call_gemini(self, user_prompt: str) -> str:
        """
        Call Google Gemini API (free tier available).
        
        Args:
            user_prompt: The prompt to send
        
        Returns:
            Gemini response text
        """
        if not AI.GEMINI_API_KEY:
            LOGGER.warning("[AI] No Gemini API key, using mock response")
            return self._mock_response(user_prompt)
        
        try:
            import google.generativeai as genai
            
            genai.configure(api_key=AI.GEMINI_API_KEY)
            
            model = genai.GenerativeModel(
                model_name=AI.GEMINI_MODEL,
                system_instruction=self.system_prompt
            )
            
            response = model.generate_content(
                user_prompt,
                generation_config={
                    "max_output_tokens": AI.MAX_TOKENS,
                    "temperature": 0.8,
                }
            )
            
            if response.text:
                return response.text
            else:
                LOGGER.warning("[AI] Gemini returned empty response")
                return self._mock_response(user_prompt)
                
        except ImportError:
            LOGGER.error("[AI] google-generativeai not installed")
            return self._mock_response(user_prompt)
        except Exception as e:
            LOGGER.error(f"[AI] Gemini API error: {e}")
            return self._mock_response(user_prompt)
    
    def _call_huggingface(self, user_prompt: str) -> str:
        """
        Call Hugging Face Inference API (free tier available).
        
        Args:
            user_prompt: The prompt to send
        
        Returns:
            Hugging Face response text
        """
        if not AI.HUGGINGFACE_API_KEY:
            LOGGER.warning("[AI] No HuggingFace API key, using mock response")
            return self._mock_response(user_prompt)
        
        try:
            full_prompt = f"{self.system_prompt}\n\nHuman: {user_prompt}\n\nAssistant:"
            
            headers = {
                "Authorization": f"Bearer {AI.HUGGINGFACE_API_KEY}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "inputs": full_prompt,
                "parameters": {
                    "max_new_tokens": AI.MAX_TOKENS,
                    "temperature": 0.8,
                    "top_p": 0.9,
                    "do_sample": True
                }
            }
            
            response = requests.post(
                f"https://api-inference.huggingface.co/models/{AI.HUGGINGFACE_MODEL}",
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    return result[0].get("generated_text", "")
                return str(result)
            else:
                LOGGER.error(f"[AI] HF API error: {response.status_code}")
                return self._mock_response(user_prompt)
                
        except requests.exceptions.RequestException as e:
            LOGGER.error(f"[AI] HuggingFace request failed: {e}")
            return self._mock_response(user_prompt)
        except Exception as e:
            LOGGER.error(f"[AI] HuggingFace error: {e}")
            return self._mock_response(user_prompt)
    
    def _mock_response(self, prompt: str) -> str:
        """
        Generate a mock response when API is unavailable.
        
        Args:
            prompt: The original prompt
        
        Returns:
            Mock response string
        """
        import random
        
        mock_responses = [
            "LFG 🚀 this is going to the moon! WAGMI! 🌕",
            "Diamond hands only my friends 💎🙌",
            "Based and redpilled. Trust the process. 🚀",
            "OGs know what's up. Stay zen. 🧘‍♂️",
            "We eating good tonight! 🍽️🚀",
            "HODL the line! Victory is ours! 💪",
            "To the moon and beyond! 🚀🌙",
            "Trust the plan. WAGMI! 🚀",
        ]
        
        return random.choice(mock_responses)
    
    def _cleanup_response(self, text: str) -> str:
        """
        Clean up and format the LLM response.
        
        Args:
            text: Raw response from LLM
        
        Returns:
            Cleaned response
        """
        if not text:
            return self._fallback_response()
        
        # Remove system prompt remnants
        if "Human:" in text:
            text = text.split("Human:")[0]
        
        # Remove excessive whitespace
        text = " ".join(text.split())
        
        # Strip
        text = text.strip()
        
        # Limit to 280 characters for Twitter
        if len(text) > 280:
            text = text[:277] + "..."
        
        return text
    
    def _fallback_response(self) -> str:
        """Return a fallback response when generation fails."""
        return "WAGMI 🚀 Keep hodling! 🌕"
    
    def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """
        Perform simple sentiment analysis on text.
        
        Args:
            text: Text to analyze
        
        Returns:
            Sentiment analysis result
        """
        positive_words = [
            "moon", "lfg", "wagmi", "bullish", "based", "gain", 
            "pump", "green", "win", "profit", "diamond", "hands"
        ]
        negative_words = [
            "dump", "fud", "scam", "rug", "bear", "loss", 
            "red", "dip", "panic", "sell", "fear", "crash"
        ]
        
        text_lower = text.lower()
        score = 0
        
        for word in positive_words:
            if word in text_lower:
                score += 1
        
        for word in negative_words:
            if word in text_lower:
                score -= 1
        
        if score > 0:
            sentiment = "bullish"
        elif score < 0:
            sentiment = "bearish"
        else:
            sentiment = "neutral"
        
        return {
            "sentiment": sentiment,
            "score": score,
            "text_length": len(text)
        }
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get AI engine status.
        
        Returns:
            Status dictionary
        """
        return {
            "provider": AI.PROVIDER,
            "personality": AI.PERSONALITY,
            "configured": AI.is_configured,
            "model": AI.GEMINI_MODEL if AI.PROVIDER == "gemini" else AI.HUGGINGFACE_MODEL
        }
