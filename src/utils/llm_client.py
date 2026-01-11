"""
LLM client wrapper for OpenAI API.
Provides simple interface for GPT-4 calls with error handling and retry logic.
"""

import os
import time
import logging
from typing import Optional, Dict, Any, List
from openai import OpenAI, OpenAIError, RateLimitError, APIError

logger = logging.getLogger(__name__)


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
        model: str = "gpt-4",
        temperature: float = 0.3,
        max_tokens: int = 2000
    ):
        """
        Initialize LLM client.
        
        Args:
            api_key: OpenAI API key. If None, reads from OPENAI_API_KEY env var.
            model: Model to use (gpt-4, gpt-3.5-turbo, etc.)
            temperature: Sampling temperature (0.0-1.0)
            max_tokens: Maximum tokens in response
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        
        if not self.api_key:
            raise LLMClientError("OpenAI API key not provided. Set OPENAI_API_KEY environment variable.")
        
        self.client = OpenAI(api_key=self.api_key)
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        
        self.total_tokens_used = 0
        
        logger.info(f"LLM client initialized with model: {model}")
    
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
                
            except RateLimitError as e:
                wait_time = 2 ** attempt  # Exponential backoff
                logger.warning(f"Rate limit hit, waiting {wait_time}s before retry {attempt + 1}/{retries}")
                time.sleep(wait_time)
                
                if attempt == retries - 1:
                    raise LLMClientError(f"Rate limit exceeded after {retries} retries: {e}")
            
            except APIError as e:
                logger.error(f"OpenAI API error on attempt {attempt + 1}/{retries}: {e}")
                
                if attempt == retries - 1:
                    raise LLMClientError(f"API error after {retries} retries: {e}")
                
                time.sleep(1)
            
            except OpenAIError as e:
                raise LLMClientError(f"OpenAI error: {e}")
            
            except Exception as e:
                raise LLMClientError(f"Unexpected error: {e}")
        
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


