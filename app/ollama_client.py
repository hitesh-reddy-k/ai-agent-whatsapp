
import httpx
import json
from typing import Optional, AsyncGenerator
from app.config import OLLAMA_BASE_URL, OLLAMA_MODEL, SYSTEM_PROMPT


class OllamaClient:
    
    
    def __init__(
        self,
        base_url: str = OLLAMA_BASE_URL,
        model: str = OLLAMA_MODEL,
        system_prompt: str = SYSTEM_PROMPT
    ):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.system_prompt = system_prompt
        self.timeout = httpx.Timeout(120.0, connect=10.0)
    
    async def generate(self, prompt: str, context: Optional[list] = None) -> str:
       
        url = f"{self.base_url}/api/generate"
        
        payload = {
            "model": self.model,
            "prompt": prompt,
            "system": self.system_prompt,
            "stream": False,
        }
        
        if context:
            payload["context"] = context
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(url, json=payload)
                response.raise_for_status()
                result = response.json()
                return result.get("response", "I couldn't generate a response. Please try again.")
            except httpx.TimeoutException:
                return "Sorry, the request timed out. Please try again."
            except httpx.HTTPStatusError as e:
                return f"Error communicating with AI: {e.response.status_code}"
            except Exception as e:
                return f"An unexpected error occurred: {str(e)}"
    
    async def chat(self, messages: list) -> str:
    
        url = f"{self.base_url}/api/chat"
        
        # Prepend system message if not present
        if not messages or messages[0].get("role") != "system":
            messages = [{"role": "system", "content": self.system_prompt}] + messages
        
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
        }
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(url, json=payload)
                response.raise_for_status()
                result = response.json()
                return result.get("message", {}).get("content", "I couldn't generate a response.")
            except httpx.TimeoutException:
                return "Sorry, the request timed out. Please try again."
            except httpx.HTTPStatusError as e:
                return f"Error communicating with AI: {e.response.status_code}"
            except Exception as e:
                return f"An unexpected error occurred: {str(e)}"
    
    async def check_health(self) -> bool:
        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(5.0)) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                if response.status_code == 200:
                    models = response.json().get("models", [])
                    model_names = [m.get("name", "") for m in models]
                    return any(self.model in name for name in model_names)
        except Exception:
            pass
        return False


# Global client instance
ollama_client = OllamaClient()
