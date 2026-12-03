from typing import Optional, Iterator
from agent import Agent
from llm import LLM
from config import Config
from message import Message

class SimpleAgent(Agent):
    """一个简单的Agent实现，使用LLM进行对话"""
    
    def __init__(
        self,
        name: str,
        llm: LLM,
        system_prompt: Optional[str] = None,
        config: Optional[Config] = None
    ):
        super().__init__(name, llm, system_prompt, config)
        self.history: list[Message] = []
        
    def run(self, input_text: str, **kwargs) -> str:
        """运行Agent，处理输入文本并返回响应"""
        # 添加用户消息到历史
        user_message = Message(content=input_text, role="user")
        self.add_message(user_message)
        
        # 调用LLM生成响应
        response_text = self.generate_response(input_text, **kwargs)
        
        # 添加助手消息到历史
        assistant_message = Message(content=response_text, role="assistant")
        self.add_message(assistant_message)
        
        return response_text
    
    def generate_response(self, input_text: str, **kwargs) -> str:
        """使用LLM生成响应"""
        # 构建消息列表，包括系统提示和历史消息
        messages = []
        if self.system_prompt:
            messages.append(Message(content=self.system_prompt, role="system"))
        messages.extend(self.history)
        messages.append(Message(content=input_text, role="user"))
        
        # 调用LLM生成响应
        response = self.llm.think(messages=messages, **kwargs)
        
        return response
    
    def add_message(self, message: Message) -> None:
        """添加消息到历史"""
        if len(self.history) >= self.config.max_history_length:
            self.history.pop(0)  # 移除最旧的消息
        self.history.append(message)
    
    def clear_history(self) -> None:
        """清空历史消息"""
        self.history.clear()
    
    def get_history(self) -> list[Message]:
        """获取历史消息"""
        return self.history.copy()

# --- 使用示例 ---
if __name__ == "__main__":
    config = Config.from_env()
    llm = LLM(model=config.default_model, provider=config.default_provider)
    agent = SimpleAgent(name="TestAgent", llm=llm, config=config)
    
    user_input = "Hello, how are you?"
    response = agent.run(user_input)
    # print(f"Agent Response: {response}")
    
    for msg in agent.get_history():
        print(msg)