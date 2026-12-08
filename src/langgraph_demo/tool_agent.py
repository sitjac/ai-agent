"""Tool-calling agent in LangGraph

START -> agent --(has tool_calls)--> tools --> agent  (loop)
           └------------------------(no tool_calls)----> END

"""

import datetime
import operator
import os
from typing import Annotated, Literal

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode
from typing_extensions import TypedDict

load_dotenv()

model = ChatOpenAI(
    model=os.environ["LLM_MODEL_ID"],
    base_url=os.environ["LLM_BASE_URL"],
    api_key=os.environ["LLM_API_KEY"],
)


@tool
def get_weather(city: str) -> str:
    """Get the weather for the given city."""
    return f"The weather in {city} is sunny, 25°C."


@tool
def get_time() -> str:
    """Get the current time."""
    return f"Current time: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"


tools = [get_weather, get_time]
model_with_tools = model.bind_tools(tools)


class AgentState(TypedDict):
    messages: Annotated[list, operator.add]


def agent(state: AgentState):
    return {"messages": [model_with_tools.invoke(state["messages"])]}


def has_tool_calls(state: AgentState) -> Literal["tools", "end"]:
    return "tools" if getattr(state["messages"][-1], "tool_calls", None) else "end"


agent_app = (
    StateGraph(AgentState)
    .add_node("agent", agent)
    .add_node("tools", ToolNode(tools))
    .add_edge(START, "agent")
    .add_conditional_edges("agent", has_tool_calls, {"tools": "tools", "end": END})
    .add_edge("tools", "agent")
    .compile()
)

if __name__ == "__main__":
    result = agent_app.invoke(
        {
            "messages": [
                ("user", "What's the weather in Shanghai right now? What time is it?")
            ]
        }
    )
    for message in result["messages"]:
        if isinstance(message, AIMessage) and message.tool_calls:
            print("Model called:", [(c["name"], c["args"]) for c in message.tool_calls])
        elif isinstance(message, ToolMessage):
            print("Tool returned:", message.content)
        elif isinstance(message, AIMessage):
            print("Final answer:", message.content)
