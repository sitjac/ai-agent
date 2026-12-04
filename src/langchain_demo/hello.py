import os
import sys

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


def build_model() -> ChatOpenAI:
    load_dotenv()
    return ChatOpenAI(
        model=os.environ["LLM_MODEL_ID"],
        base_url=os.environ["LLM_BASE_URL"],
        api_key=os.environ["LLM_API_KEY"],
    )


def main() -> int:
    model = build_model()

    messages = [
        SystemMessage(content="Translate the following from English into Italian"),
        HumanMessage(content="hi!"),
    ]
    print(model.invoke(messages).content)

    for token in model.stream(messages):
        print(token.content, end="|")

    prompt_template = ChatPromptTemplate.from_messages(
        [
            ("system", "Translate the following from English into {language}"),
            ("user", "{text}"),
        ]
    )
    prompt = prompt_template.invoke({"language": "Chinese", "text": "hi!"})
    print("\n")
    print(model.invoke(prompt.to_messages()).content)

    return 0


if __name__ == "__main__":
    sys.exit(main())
