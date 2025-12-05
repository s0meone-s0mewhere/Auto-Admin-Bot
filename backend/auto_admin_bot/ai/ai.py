from abc import ABC, abstractmethod
from aiohttp.client import ClientSession
import json
import asyncio
import sys



class AIConnector(ABC):
    @abstractmethod
    def send_message():
        pass


class Ollama(AIConnector):
    _context = None
    _stream = False
    _chat_history = []
    _is_first_message = True

    # https://www.perplexity.ai/search/rasskazhi-pro-vse-parametry-ko-wPey1wnTTf2nkuhELPV6nQ
    _options = {
        "mirostat": int,
        "mirostat_eta": float,
        "mirostat_tau": float,
        "num_ctx": int,
        "repeat_last_n": int,
        "repeat_penalty": float,
        "temperature": float,
        "seed": int,
        "stop": str,
        "tfs_z": float,
        "num_predict": int,
        "top_k": int,
        "top_p": float,
        "min_p": float, 
    }

    def __init__(self, model_name: str = "gemma2:2b", ollama_host: str = "http://localhost:11434/api/") -> None:
        self.model_name = model_name
        self.ollama_host = ollama_host

    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc, tb):
        self._chat_history.clear()


    @property
    def prompt(self):
        return self._chat_history[0]

    @prompt.setter
    def prompt(self, message):
        if self._chat_history:
            self._chat_history[0] = {"role": "system", "content": message}
        else:
            self._chat_history.append({"role": "system", "content": message})

    async def send_message(self, message, *args, **kwargs):
        if not self._chat_history:
            self.prompt = ""
        self._chat_history.append({"role": "user", "content": message})
        data = json.dumps(
            {
                "model": self.model_name,
                "messages": [
                    i for i in self._chat_history
                ],
                "stream": False,
                "options": dict((i, j) for i, j in kwargs.items() if i in self._options and isinstance(j, self._options[i])),
            }, ensure_ascii=False
        )
        print(data)
        with open("request.txt", "w", encoding="utf-8") as f:
            f.write(data)

        async with ClientSession() as session:
            async with session.post(self.ollama_host + "chat", data=data) as response:
                result = await response.json()
                return result["message"]["content"]

class DeepSeek(AIConnector):
    pass