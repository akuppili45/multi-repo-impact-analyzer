"""
LLM client wrapper for OpenAI and Groq APIs.
Provides simple interface for LLM calls with error handling and retry logic.
"""

import os
import time
import logging
from typing import Optional, Dict, Any, List

logger = logging.getLogger(__name__)

# Try importing both OpenAI and Groq
try:
    from openai import OpenAI, OpenAIError, RateLimitError, APIError
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    logger.warning("OpenAI package not available")

try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False
    logger.warning("Groq package not available")


class LLMClientError(Exception):
    """Custom exception for LLM client errors"""
    pass


class LLMClient:
    """
    Wrapper for OpenAI API calls.
    Handles authentication, retries, and token counting.
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = 0.3,
        max_tokens: int = 2000,
        provider: Optional[str] = None
    ):
        """
        Initialize LLM client.
        
        Args:
            api_key: API key. If None, auto-detects from GROQ_API_KEY or OPENAI_API_KEY
            model: Model to use. If None, uses default for provider
            temperature: Sampling temperature (0.0-1.0)
            max_tokens: Maximum tokens in response
            provider: 'groq' or 'openai'. If None, auto-detects based on available API keys
        """
        # Auto-detect provider based on available API keys
        groq_key = os.getenv("GROQ_API_KEY")
        openai_key = os.getenv("OPENAI_API_KEY")
        
        if provider:
            self.provider = provider.lower()
        elif groq_key and GROQ_AVAILABLE:
            self.provider = "groq"
        elif openai_key and OPENAI_AVAILABLE:
            self.provider = "openai"
        else:
            raise LLMClientError("No LLM provider available. Set GROQ_API_KEY or OPENAI_API_KEY")
        
        # Set API key and client based on provider
        if self.provider == "groq":
            if not GROQ_AVAILABLE:
                raise LLMClientError("Groq package not installed. Run: pip install groq")
            self.api_key = api_key or groq_key
            if not self.api_key:
                raise LLMClientError("Groq API key not provided. Set GROQ_API_KEY environment variable.")
            self.client = Groq(api_key=self.api_key)
            # Default Groq model (fast and good for code)
            self.model = model or os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
            
        elif self.provider == "openai":
            if not OPENAI_AVAILABLE:
                raise LLMClientError("OpenAI package not installed. Run: pip install openai")
            self.api_key = api_key or openai_key
            if not self.api_key:
                raise LLMClientError("OpenAI API key not provided. Set OPENAI_API_KEY environment variable.")
            self.client = OpenAI(api_key=self.api_key)
            self.model = model or os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
        
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.total_tokens_used = 0
        
        logger.info(f"LLM client initialized with provider: {self.provider}, model: {self.model}")
    
    def chat_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        retries: int = 3
    ) -> str:
        """
        Make a chat completion request with retry logic.
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            temperature: Override default temperature
            max_tokens: Override default max_tokens
            retries: Number of retry attempts on failure
        
        Returns:
            Response text from the model
        
        Raises:
            LLMClientError: If request fails after retries
        """
        temp = temperature if temperature is not None else self.temperature
        max_tok = max_tokens if max_tokens is not None else self.max_tokens
        
        for attempt in range(retries):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=temp,
                    max_tokens=max_tok
                )
                
                # Track token usage
                if hasattr(response, 'usage'):
                    tokens = response.usage.total_tokens
                    self.total_tokens_used += tokens
                    logger.info(f"LLM request used {tokens} tokens (total: {self.total_tokens_used})")
                
                content = response.choices[0].message.content
                return content
                
            except Exception as e:
                error_msg = str(e)
                
                # Check if it's a rate limit error (works for both providers)
                if "rate" in error_msg.lower() or "429" in error_msg:
                    wait_time = 2 ** attempt  # Exponential backoff
                    logger.warning(f"Rate limit hit, waiting {wait_time}s before retry {attempt + 1}/{retries}")
                    time.sleep(wait_time)
                    
                    if attempt == retries - 1:
                        raise LLMClientError(f"Rate limit exceeded after {retries} retries: {e}")
                
                # Check if it's an API error
                elif "api" in error_msg.lower() or hasattr(e, 'status_code'):
                    logger.error(f"{self.provider.upper()} API error on attempt {attempt + 1}/{retries}: {e}")
                    
                    if attempt == retries - 1:
                        raise LLMClientError(f"API error after {retries} retries: {e}")
                    
                    time.sleep(1)
                
                # Other errors - don't retry
                else:
                    raise LLMClientError(f"{self.provider.upper()} error: {e}")
        
        raise LLMClientError("Failed to get response after all retries")
    
    def simple_prompt(self, prompt: str, system_message: Optional[str] = None) -> str:
        """
        Simple prompt interface for single-turn conversations.
        
        Args:
            prompt: User prompt
            system_message: Optional system message to set context
        
        Returns:
            Model response
        """
        messages = []
        
        if system_message:
            messages.append({"role": "system", "content": system_message})
        
        messages.append({"role": "user", "content": prompt})
        
        return self.chat_completion(messages)
    
    def analyze_code(self, code: str, instruction: str) -> str:
        """
        Analyze code with specific instructions.
        
        Args:
            code: Code to analyze
            instruction: What to analyze for
        
        Returns:
            Analysis result
        """
        system_message = (
            "You are an expert code analyzer. "
            "Provide clear, concise analysis focusing on the specific instruction given."
        )
        
        prompt = f"{instruction}\n\n```\n{code}\n```"
        
        return self.simple_prompt(prompt, system_message)
    
    def get_token_usage(self) -> int:
        """Get total tokens used in this session"""
        return self.total_tokens_used
    
    def reset_token_counter(self):
        """Reset token usage counter"""
        self.total_tokens_used = 0
        logger.info("Token counter reset")


