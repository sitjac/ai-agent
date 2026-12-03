from typing import Optional
from abc import ABC, abstractmethod

from llm import LLM
from config import Config
from message import Message

class Agent(ABC):
    
    def __init__(
        self,
        name: str,
        llm: LLM,
        system_prompt: Optional[str] = None,
        config: Optional[Config] = None
    ):
        self.name = name
        self.llm = llm
        self.system_prompt = system_prompt
        self.config = config or Config()
        
    @abstractmethod
    def run(self, input_text: str, **kwargs) -> str:
        pass
    
    def add_message(self, message: Message) ->str:
        pass
    
    def clear_history(self) -> None:
        pass
    
    def get_history(self) -> list[Message]:
        pass
    
    def __str__(self) -> str:
        return f"Agent(name={self.name}, provider={self.llm.provider}, model={self.llm.model})"
