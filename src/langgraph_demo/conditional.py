import operator
from typing import Annotated, Literal, TypedDict

from langgraph.graph import END, StateGraph


class ChatState(TypedDict):
    messages: Annotated[list, operator.add]


def _last_user_message(state: ChatState) -> str:
    user_messages = [m for m in state["messages"] if m[0] == "user"]
    return user_messages[-1][1] if user_messages else ""


def should_continue(state: ChatState) -> Literal["continue", "end"]:
    if "end" in _last_user_message(state).lower():
        return "end"
    return "end" if len(state["messages"]) >= 6 else "continue"


def chatbot(state: ChatState):
    user_message = _last_user_message(state)
    lowered = user_message.lower()
    if "weather" in lowered:
        response = "The weather is lovely today, perfect for going out!"
    elif "time" in lowered:
        response = "The current time is 3 PM."
    else:
        response = "Sorry, I didn't understand that. Could you rephrase?"
    return {"messages": [("assistant", response)]}


branch_app = (
    StateGraph(state_schema=ChatState)
    .add_node("chatbot", chatbot)
    .add_conditional_edges(
        "chatbot", should_continue, {"continue": "chatbot", "end": END}
    )
    .set_entry_point("chatbot")
    .compile()
)

if __name__ == "__main__":
    for message in branch_app.invoke({"messages": [("user", "How is the weather?")]})[
        "messages"
    ]:
        print(message)
    print("---")
    for message in branch_app.invoke(
        {"messages": [("user", "It's time to wrap up. End the task.")]}
    )["messages"]:
        print(message)
