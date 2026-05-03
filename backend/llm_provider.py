import os
from abc import ABC, abstractmethod
from typing import Optional

class LLMProvider(ABC):
    @abstractmethod
    def generate_answer(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        pass

class GroqProvider(LLMProvider):
    def __init__(self, model_name: str = "llama-3.1-8b-instant"):
        from groq import Groq
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables.")
        self.client = Groq(api_key=api_key)
        self.model_name = model_name

    def generate_answer(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        completion = self.client.chat.completions.create(
            model=self.model_name,
            messages=messages,
            temperature=0.3,
            max_tokens=1024,
        )
        return completion.choices[0].message.content

class GeminiProvider(LLMProvider):
    def __init__(self, model_name: str = "gemini-1.5-flash"):
        from google import genai
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables.")
        self.client = genai.Client(api_key=api_key)
        self.model_name = model_name

    def generate_answer(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        # For simple usage, we prepend the system prompt if present
        # Or use config to set system instructions
        full_prompt = prompt
        if system_prompt:
            full_prompt = f"{system_prompt}\n\nUser Question:\n{prompt}"
            
        response = self.client.models.generate_content(
            model=self.model_name,
            contents=full_prompt,
        )
        return response.text

def get_llm_provider() -> LLMProvider:
    provider_name = os.getenv("LLM_PROVIDER", "groq").lower()
    
    if provider_name == "groq":
        model = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
        return GroqProvider(model_name=model)
    elif provider_name == "gemini":
        model = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        return GeminiProvider(model_name=model)
    else:
        raise ValueError(f"Unsupported LLM provider: {provider_name}")
