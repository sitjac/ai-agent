"""Multi-agent collaboration in LangGraph

Execution flow: researcher -> writer -> reviewer -> END

"""

import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, StateGraph


class PipelineState(TypedDict):
    messages: Annotated[list, operator.add]
    next_agent: str


def researcher(state: PipelineState):
    return {
        "messages": [("researcher", "Researching the relevant materials...")],
        "next_agent": "writer",
    }


def writer(state: PipelineState):
    return {
        "messages": [("writer", "Drafting the report from the research findings...")],
        "next_agent": "reviewer",
    }


def reviewer(state: PipelineState):
    return {
        "messages": [("reviewer", "Reviewing the quality of the report...")],
        "next_agent": "end",
    }


def route_agent(state: PipelineState) -> str:
    return state.get("next_agent", "researcher")


pipeline_app = (
    StateGraph(PipelineState)
    .add_node("researcher", researcher)
    .add_node("writer", writer)
    .add_node("reviewer", reviewer)
    .add_conditional_edges("researcher", route_agent, {"writer": "writer", "end": END})
    .add_conditional_edges("writer", route_agent, {"reviewer": "reviewer", "end": END})
    .add_conditional_edges("reviewer", route_agent, {"end": END})
    .set_entry_point("researcher")
    .compile()
)

if __name__ == "__main__":
    result = pipeline_app.invoke({"messages": [], "next_agent": ""})
    for role, message in result["messages"]:
        print(f"{role}: {message}")
