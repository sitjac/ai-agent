import os
from collections.abc import Sequence
from typing import Annotated

from dotenv import load_dotenv
from langchain_core.messages import (
    BaseMessage,
    HumanMessage,
)
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import START, StateGraph
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict

load_dotenv()

model = ChatOpenAI(
    model=os.environ["LLM_MODEL_ID"],
    base_url=os.environ["LLM_BASE_URL"],
    api_key=os.environ["LLM_API_KEY"],
)

prompt_template = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            (
                "You are a helpful assistant. Answer all questions to the best of "
                "your ability in {language}."
            ),
        ),
        MessagesPlaceholder(variable_name="messages"),
    ]
)


class State(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]
    language: str


def call_model(state: State):
    prompt = prompt_template.invoke(
        {"messages": state["messages"], "language": state["language"]}
    )
    response = model.invoke(prompt)
    return {"messages": [response]}


workflow = StateGraph(state_schema=State)
workflow.add_node("model", call_model)
workflow.add_edge(START, "model")
app = workflow.compile(checkpointer=MemorySaver())

if __name__ == "__main__":
    config = {"configurable": {"thread_id": "abc456"}}
    output = app.invoke(
        {"messages": [HumanMessage("Hi! I'm Bob.")], "language": "Chinese"}, config
    )
    print("invoke:", output["messages"][-1].content)

    output = app.invoke(
        {"messages": [HumanMessage("What language do you speak and what is my name?")]},
        config,
    )
    print("invoke:", output["messages"][-1].content)
