import os

from dotenv import load_dotenv
from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider

load_dotenv()

# OpenAI
model = OpenAIChatModel(
    model_name=os.environ["LLM_MODEL_ID"],
    provider=OpenAIProvider(
        base_url=os.environ["LLM_BASE_URL"],
        api_key=os.environ["LLM_API_KEY"],
    ),
)

agent = Agent(model=model)

if __name__ == "__main__":
    result = agent.run_sync('Where does "hello world" come from?')
    print(result.output)
