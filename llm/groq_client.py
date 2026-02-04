"""
Groq API Client module.

Provides a clean wrapper around Groq's API with error handling,
retry logic, and response formatting.
"""

import time
import os
from typing import List, Optional, Dict, Any

from groq import Groq
from groq import APIError, RateLimitError, APIConnectionError

from config.settings import GeminiConfig  # Reuse existing config structure
from utils.logger import get_logger


logger = get_logger(__name__)


class GroqClient:
    """
    Client for interacting with Groq's API.
    
    Handles:
    - API authentication and configuration
    - Text generation with various parameters
    - Chat-based conversations
    - Error handling and retries
    - Response formatting
    
    Attributes:
        config: API configuration
        client: Configured Groq client instance
    """
    
    # Retry configuration
    MAX_RETRIES = 3
    RETRY_DELAY = 1  # seconds
    
    # Default model - llama-3.3-70b-versatile is fast and high quality
    DEFAULT_MODEL = "llama-3.3-70b-versatile"
    
    def __init__(self, config: GeminiConfig):
        """
        Initialize Groq client.
        
        Args:
            config: Configuration with API key and parameters
        """
        self.config = config
        
        # Initialize Groq client - uses GROQ_API_KEY env var or passed key
        self.client = Groq(api_key=config.api_key or os.environ.get("GROQ_API_KEY"))
        
        # Use config model name or default
        self.model = getattr(config, 'model_name', self.DEFAULT_MODEL)
        
        # Store generation parameters
        self.temperature = getattr(config, 'temperature', 0.7)
        self.max_tokens = getattr(config, 'max_output_tokens', 1024)
        self.top_p = getattr(config, 'top_p', 1.0)
        
        logger.info(f"GroqClient initialized with model '{self.model}'")
    
    def _handle_retry(self, operation, *args, **kwargs) -> Any:
        """
        Execute operation with retry logic.
        
        Args:
            operation: Callable to execute
            *args: Positional arguments for operation
            **kwargs: Keyword arguments for operation
            
        Returns:
            Operation result
            
        Raises:
            Exception: If all retries fail
        """
        last_exception = None
        
        for attempt in range(self.MAX_RETRIES):
            try:
                return operation(*args, **kwargs)
            except RateLimitError as e:
                # Rate limit - wait longer
                wait_time = self.RETRY_DELAY * (2 ** attempt)
                logger.warning(f"Rate limited, waiting {wait_time}s...")
                time.sleep(wait_time)
                last_exception = e
            except APIConnectionError as e:
                # Connection error - retry with backoff
                logger.warning(f"Connection error: {e}")
                last_exception = e
                if attempt < self.MAX_RETRIES - 1:
                    time.sleep(self.RETRY_DELAY * (attempt + 1))
            except APIError as e:
                # API error - don't retry on auth issues
                if e.status_code in [401, 403]:
                    logger.error(f"Auth error: {e}")
                    raise
                logger.warning(f"API error (attempt {attempt + 1}): {e}")
                last_exception = e
                if attempt < self.MAX_RETRIES - 1:
                    time.sleep(self.RETRY_DELAY * (attempt + 1))
            except Exception as e:
                # Other errors - retry with backoff
                logger.warning(f"Attempt {attempt + 1} failed: {e}")
                last_exception = e
                if attempt < self.MAX_RETRIES - 1:
                    time.sleep(self.RETRY_DELAY * (attempt + 1))
        
        # All retries exhausted
        raise last_exception or Exception("All retry attempts failed")
    
    def generate(
        self,
        prompt: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Generate text from a single prompt.
        
        Args:
            prompt: Input prompt
            temperature: Override temperature (optional)
            max_tokens: Override max tokens (optional)
            
        Returns:
            Generated text response
        """
        def _generate():
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature if temperature is not None else self.temperature,
                max_completion_tokens=max_tokens if max_tokens is not None else self.max_tokens,
                top_p=self.top_p
            )
            
            return response.choices[0].message.content
        
        return self._handle_retry(_generate)
    
    def generate_simple(
        self,
        prompt: str,
        temperature: float = 0.1
    ) -> str:
        """
        Generate text with minimal parameters (for internal use).
        
        Used for domain validation and other internal operations
        where we want quick, deterministic responses.
        
        Args:
            prompt: Input prompt
            temperature: Low temperature for consistency
            
        Returns:
            Generated text response
        """
        return self.generate(prompt, temperature=temperature, max_tokens=256)
    
    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None
    ) -> str:
        """
        Generate response in a chat context.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Override temperature (optional)
            
        Returns:
            Generated response text
        """
        def _chat():
            # Convert messages to Groq format
            groq_messages = []
            
            for msg in messages:
                role = msg.get("role", "user")
                content = msg.get("content", "")
                
                # Map 'assistant' to 'assistant' (same in Groq)
                # Map 'system' to 'system' (supported in Groq)
                if role in ["user", "assistant", "system"]:
                    groq_messages.append({
                        "role": role,
                        "content": content
                    })
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=groq_messages,
                temperature=temperature if temperature is not None else self.temperature,
                max_completion_tokens=self.max_tokens,
                top_p=self.top_p
            )
            
            return response.choices[0].message.content
        
        return self._handle_retry(_chat)
    
    def count_tokens(self, text: str) -> int:
        """
        Count tokens in text (approximate).
        
        Note: Groq doesn't provide a token counting endpoint,
        so we use a rough estimate.
        
        Args:
            text: Input text
            
        Returns:
            Token count (approximate)
        """
        # Rough estimate: ~4 characters per token for English
        return len(text) // 4
    
    def is_available(self) -> bool:
        """
        Check if the API is available and configured correctly.
        
        Returns:
            True if API is working
        """
        try:
            # Try a simple generation
            response = self.generate_simple("Hello", temperature=0)
            return len(response) > 0
        except Exception as e:
            logger.error(f"API availability check failed: {e}")
            return False