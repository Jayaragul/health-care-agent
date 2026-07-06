"""LLM Provider - Abstraction layer for different LLM backends"""

import requests
import json
import random
from typing import Optional, List, Dict
import config

class LLMProvider:
    """Base class for LLM providers"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or config.OPENROUTER_API_KEY
        
    def chat(self, messages: List[Dict], model: Optional[str] = None, **kwargs) -> str:
        raise NotImplementedError


class OpenRouterProvider(LLMProvider):
    """OpenRouter LLM Provider - supports multiple models"""
    
    BASE_URL = "https://openrouter.ai/api/v1/chat/completions"
    
    def __init__(self, api_key: Optional[str] = None):
        super().__init__(api_key)
    
    def chat(self, messages: List[Dict], model: Optional[str] = None, **kwargs) -> str:
        """Call OpenRouter API"""
        
        if not model:
            model = config.MODEL_ROUTING["default"]
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "HTTP-Referer": "https://healthcare-ai.local",
            "X-OpenRouter-Title": "Healthcare AI Assistant",
            "Content-Type": "application/json",
        }
        
        max_tokens = kwargs.get("max_tokens", config.MAX_TOKENS)
        temperature = kwargs.get("temperature", config.TEMPERATURE)
        
        payload = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "top_p": config.TOP_P,
        }
        
        try:
            response = requests.post(
                self.BASE_URL,
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                if "choices" in data and len(data["choices"]) > 0:
                    return data["choices"][0]["message"]["content"]
                else:
                    return "Error: No response from model"
            elif response.status_code == 402:
                # Out of credits, try fallback
                return self._try_fallback(messages, model, **kwargs)
            else:
                error_data = response.json()
                return f"Error {response.status_code}: {error_data.get('error', {}).get('message', 'Unknown error')}"
        
        except requests.exceptions.RequestException as e:
            return f"Error connecting to LLM: {str(e)}"
    
    def _try_fallback(self, messages: List[Dict], attempted_model: str, **kwargs) -> str:
        """Try fallback models if primary fails"""
        for fallback_model in config.FALLBACK_MODELS:
            if fallback_model != attempted_model:
                print(f"[LLM] Trying fallback model: {fallback_model}")
                response = self.chat(messages, model=fallback_model, **kwargs)
                if not response.startswith("Error"):
                    return response
        return "Error: All models unavailable"


class OllamaProvider(LLMProvider):
    """Local Ollama LLM Provider"""
    
    BASE_URL = "http://localhost:11434/api/chat"
    
    def __init__(self, model: str = "qwen2"):
        super().__init__()
        self.model = model
    
    def chat(self, messages: List[Dict], model: Optional[str] = None, **kwargs) -> str:
        """Call local Ollama API"""
        
        model = model or self.model
        
        payload = {
            "model": model,
            "messages": messages,
            "stream": False,
            "temperature": kwargs.get("temperature", config.TEMPERATURE),
        }
        
        try:
            response = requests.post(
                self.BASE_URL,
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("message", {}).get("content", "Error: No response")
            else:
                return f"Error {response.status_code}"
        
        except requests.exceptions.ConnectionError:
            return "Error: Ollama not running. Start with: ollama serve"
        except requests.exceptions.RequestException as e:
            return f"Error: {str(e)}"


def get_llm_provider() -> LLMProvider:
    """Factory function to get appropriate LLM provider"""
    
    if config.LLM_PROVIDER == "openrouter":
        return OpenRouterProvider(config.OPENROUTER_API_KEY)
    elif config.LLM_PROVIDER == "ollama":
        return OllamaProvider()
    else:
        raise ValueError(f"Unknown LLM provider: {config.LLM_PROVIDER}")
