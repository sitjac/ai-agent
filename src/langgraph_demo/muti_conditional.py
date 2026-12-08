import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph

branches = ["weather", "time", "music", "news", "math", "code", "chat"]


class State(TypedDict):
    kind: str
    log: Annotated[list, operator.add]


def router(state: State) -> str:
    kind = state.get("kind", "")
    return kind if kind in branches else "end"


def make_handler(label):
    def h(state: State):
        return {"log": [f"{label} handled"]}

    return h


def build_graph():
    builder = StateGraph(state_schema=State)

    builder.add_node("router", lambda state: {})
    builder.add_edge(START, "router")

    for branch in branches:
        builder.add_node(branch, make_handler(branch))
        builder.add_edge(branch, END)

    path_map = {label: label for label in branches}
    path_map["end"] = END
    builder.add_conditional_edges("router", router, path_map)

    return builder.compile()


def main() -> None:
    app = build_graph()

    for kind in (*branches, "unknown"):
        result = app.invoke({"kind": kind, "log": []})
        print(f"{kind:8} -> {result['log']}")


if __name__ == "__main__":
    main()
