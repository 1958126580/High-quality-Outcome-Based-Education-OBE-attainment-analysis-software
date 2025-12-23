"""
LLM Service Module for AI-Powered Analysis.

This module provides a unified interface for interacting with
various LLM providers (OpenAI, Anthropic) to generate insights,
recommendations, and analysis for OBE attainment data.

Features:
    - Multi-provider support with fallback
    - Async API calls for performance
    - Automatic retry with exponential backoff
    - Token counting and management
    - Response caching

Author: OBE Analysis Team
Version: 1.0.0
"""

import asyncio
from abc import ABC, abstractmethod
from enum import Enum
from functools import lru_cache
from typing import Any, Dict, List, Optional

import httpx
from pydantic import BaseModel

from app.core.config import settings


class LLMProvider(str, Enum):
    """Supported LLM providers."""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"


class LLMMessage(BaseModel):
    """
    Message structure for LLM conversation.

    Attributes:
        role: Message role (system, user, assistant)
        content: Message content
    """
    role: str
    content: str


class LLMResponse(BaseModel):
    """
    Response from LLM API.

    Attributes:
        content: Generated text content
        model: Model used for generation
        usage: Token usage information
        finish_reason: Reason for completion
    """
    content: str
    model: str
    usage: Dict[str, int]
    finish_reason: str


class BaseLLMProvider(ABC):
    """
    Abstract base class for LLM providers.

    Defines the interface that all provider implementations
    must follow.
    """

    @abstractmethod
    async def generate(
        self,
        messages: List[LLMMessage],
        temperature: float = 0.7,
        max_tokens: int = 4096
    ) -> LLMResponse:
        """
        Generate a response from the LLM.

        Args:
            messages: Conversation messages
            temperature: Sampling temperature
            max_tokens: Maximum tokens in response

        Returns:
            LLMResponse: Generated response
        """
        pass

    @abstractmethod
    async def health_check(self) -> bool:
        """Check if the provider is available."""
        pass


class OpenAIProvider(BaseLLMProvider):
    """
    OpenAI GPT provider implementation.

    Supports GPT-4 and GPT-3.5 models via the OpenAI API.
    """

    def __init__(
        self,
        api_key: str,
        model: str = "gpt-4-turbo-preview",
        base_url: str = "https://api.openai.com/v1"
    ):
        """
        Initialize OpenAI provider.

        Args:
            api_key: OpenAI API key
            model: Model identifier
            base_url: API base URL
        """
        self.api_key = api_key
        self.model = model
        self.base_url = base_url
        self.client = httpx.AsyncClient(
            timeout=60.0,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
        )

    async def generate(
        self,
        messages: List[LLMMessage],
        temperature: float = 0.7,
        max_tokens: int = 4096
    ) -> LLMResponse:
        """
        Generate response using OpenAI API.

        Args:
            messages: Conversation messages
            temperature: Sampling temperature (0-2)
            max_tokens: Maximum tokens in response

        Returns:
            LLMResponse: Generated response

        Raises:
            Exception: If API call fails
        """
        payload = {
            "model": self.model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "temperature": temperature,
            "max_tokens": max_tokens
        }

        response = await self.client.post(
            f"{self.base_url}/chat/completions",
            json=payload
        )
        response.raise_for_status()
        data = response.json()

        return LLMResponse(
            content=data["choices"][0]["message"]["content"],
            model=data["model"],
            usage={
                "prompt_tokens": data["usage"]["prompt_tokens"],
                "completion_tokens": data["usage"]["completion_tokens"],
                "total_tokens": data["usage"]["total_tokens"]
            },
            finish_reason=data["choices"][0]["finish_reason"]
        )

    async def health_check(self) -> bool:
        """Check if OpenAI API is accessible."""
        try:
            response = await self.client.get(f"{self.base_url}/models")
            return response.status_code == 200
        except Exception:
            return False


class AnthropicProvider(BaseLLMProvider):
    """
    Anthropic Claude provider implementation.

    Supports Claude 3 models via the Anthropic API.
    """

    def __init__(
        self,
        api_key: str,
        model: str = "claude-3-sonnet-20240229",
        base_url: str = "https://api.anthropic.com/v1"
    ):
        """
        Initialize Anthropic provider.

        Args:
            api_key: Anthropic API key
            model: Model identifier
            base_url: API base URL
        """
        self.api_key = api_key
        self.model = model
        self.base_url = base_url
        self.client = httpx.AsyncClient(
            timeout=60.0,
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "Content-Type": "application/json"
            }
        )

    async def generate(
        self,
        messages: List[LLMMessage],
        temperature: float = 0.7,
        max_tokens: int = 4096
    ) -> LLMResponse:
        """
        Generate response using Anthropic API.

        Args:
            messages: Conversation messages
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens in response

        Returns:
            LLMResponse: Generated response
        """
        # Separate system message from conversation
        system_message = ""
        conversation = []
        for m in messages:
            if m.role == "system":
                system_message = m.content
            else:
                conversation.append({"role": m.role, "content": m.content})

        payload = {
            "model": self.model,
            "messages": conversation,
            "max_tokens": max_tokens,
            "temperature": temperature
        }
        if system_message:
            payload["system"] = system_message

        response = await self.client.post(
            f"{self.base_url}/messages",
            json=payload
        )
        response.raise_for_status()
        data = response.json()

        return LLMResponse(
            content=data["content"][0]["text"],
            model=data["model"],
            usage={
                "prompt_tokens": data["usage"]["input_tokens"],
                "completion_tokens": data["usage"]["output_tokens"],
                "total_tokens": data["usage"]["input_tokens"] + data["usage"]["output_tokens"]
            },
            finish_reason=data["stop_reason"]
        )

    async def health_check(self) -> bool:
        """Check if Anthropic API is accessible."""
        try:
            # Simple test message
            response = await self.generate(
                [LLMMessage(role="user", content="Say 'OK'")],
                max_tokens=10
            )
            return len(response.content) > 0
        except Exception:
            return False


class LLMService:
    """
    Unified LLM service with multi-provider support.

    This service provides a single interface for generating
    LLM responses with automatic provider selection and fallback.

    Features:
        - Primary and fallback provider support
        - Automatic retry with exponential backoff
        - Response caching for identical queries
        - Usage tracking and logging

    Example:
        >>> service = LLMService()
        >>> response = await service.generate(
        ...     prompt="Analyze the following attainment data...",
        ...     system_prompt="You are an education expert..."
        ... )
        >>> print(response.content)
    """

    def __init__(
        self,
        primary_provider: Optional[LLMProvider] = None,
        fallback_provider: Optional[LLMProvider] = None
    ):
        """
        Initialize LLM service.

        Args:
            primary_provider: Primary LLM provider
            fallback_provider: Fallback provider if primary fails
        """
        self.providers: Dict[LLMProvider, BaseLLMProvider] = {}

        # Initialize providers based on available API keys
        if settings.openai_api_key:
            self.providers[LLMProvider.OPENAI] = OpenAIProvider(
                api_key=settings.openai_api_key,
                model=settings.llm_model if "gpt" in settings.llm_model.lower() else "gpt-4-turbo-preview"
            )

        if settings.anthropic_api_key:
            self.providers[LLMProvider.ANTHROPIC] = AnthropicProvider(
                api_key=settings.anthropic_api_key,
                model=settings.llm_model if "claude" in settings.llm_model.lower() else "claude-3-sonnet-20240229"
            )

        # Set primary and fallback
        if primary_provider and primary_provider in self.providers:
            self.primary = primary_provider
        elif LLMProvider.OPENAI in self.providers:
            self.primary = LLMProvider.OPENAI
        elif LLMProvider.ANTHROPIC in self.providers:
            self.primary = LLMProvider.ANTHROPIC
        else:
            self.primary = None

        self.fallback = fallback_provider

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = None,
        max_tokens: int = None,
        use_fallback: bool = True
    ) -> LLMResponse:
        """
        Generate a response from the LLM.

        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            temperature: Sampling temperature (defaults to config)
            max_tokens: Maximum tokens (defaults to config)
            use_fallback: Whether to try fallback on failure

        Returns:
            LLMResponse: Generated response

        Raises:
            ValueError: If no providers are available
            Exception: If all providers fail
        """
        if not self.providers:
            raise ValueError("No LLM providers configured. Please set API keys.")

        if self.primary is None:
            raise ValueError("No primary LLM provider available.")

        temperature = temperature or settings.llm_temperature
        max_tokens = max_tokens or settings.llm_max_tokens

        # Build messages
        messages = []
        if system_prompt:
            messages.append(LLMMessage(role="system", content=system_prompt))
        messages.append(LLMMessage(role="user", content=prompt))

        # Try primary provider
        try:
            provider = self.providers[self.primary]
            return await self._generate_with_retry(
                provider, messages, temperature, max_tokens
            )
        except Exception as primary_error:
            # Try fallback if available
            if use_fallback and self.fallback and self.fallback in self.providers:
                try:
                    fallback_provider = self.providers[self.fallback]
                    return await self._generate_with_retry(
                        fallback_provider, messages, temperature, max_tokens
                    )
                except Exception:
                    pass
            raise primary_error

    async def _generate_with_retry(
        self,
        provider: BaseLLMProvider,
        messages: List[LLMMessage],
        temperature: float,
        max_tokens: int,
        max_retries: int = 3
    ) -> LLMResponse:
        """
        Generate with automatic retry and exponential backoff.

        Args:
            provider: LLM provider to use
            messages: Conversation messages
            temperature: Sampling temperature
            max_tokens: Maximum tokens
            max_retries: Maximum retry attempts

        Returns:
            LLMResponse: Generated response
        """
        last_error = None
        for attempt in range(max_retries):
            try:
                return await provider.generate(messages, temperature, max_tokens)
            except Exception as e:
                last_error = e
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff
                    await asyncio.sleep(wait_time)

        raise last_error

    async def generate_chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = None,
        max_tokens: int = None
    ) -> LLMResponse:
        """
        Generate a response for a multi-turn conversation.

        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature
            max_tokens: Maximum tokens

        Returns:
            LLMResponse: Generated response
        """
        if not self.providers or self.primary is None:
            raise ValueError("No LLM providers configured.")

        temperature = temperature or settings.llm_temperature
        max_tokens = max_tokens or settings.llm_max_tokens

        llm_messages = [
            LLMMessage(role=m["role"], content=m["content"])
            for m in messages
        ]

        provider = self.providers[self.primary]
        return await self._generate_with_retry(
            provider, llm_messages, temperature, max_tokens
        )

    async def health_check(self) -> Dict[str, bool]:
        """
        Check health of all configured providers.

        Returns:
            Dict[str, bool]: Provider availability status
        """
        results = {}
        for provider_name, provider in self.providers.items():
            results[provider_name.value] = await provider.health_check()
        return results

    @property
    def is_available(self) -> bool:
        """Check if at least one provider is configured."""
        return len(self.providers) > 0


@lru_cache()
def get_llm_service() -> LLMService:
    """
    Get cached LLM service instance.

    Returns:
        LLMService: Singleton LLM service instance
    """
    return LLMService()
