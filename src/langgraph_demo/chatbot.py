import os

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import START, MessagesState, StateGraph

load_dotenv()

model = ChatOpenAI(
    model=os.environ["LLM_MODEL_ID"],
    base_url=os.environ["LLM_BASE_URL"],
    api_key=os.environ["LLM_API_KEY"],
)

workflow = StateGraph(state_schema=MessagesState)


def call_model(state: MessagesState):
    response = model.invoke(state["messages"])
    return {"messages": [response]}


workflow.add_node("model", call_model)
workflow.add_edge(START, "model")
app = workflow.compile(checkpointer=MemorySaver())


def chat(thread_id: str, text: str) -> str:
    config = {"configurable": {"thread_id": thread_id}}
    output = app.invoke({"messages": [HumanMessage(text)]}, config)
    return output["messages"][-1].content


if __name__ == "__main__":
    print("Session A：", chat("abc123", "Hi! I'm Bob."))
    print("Session A：", chat("abc123", "What's my name?"))
    print("Session B：", chat("abc234", "What's my name?"))
    print("Session A：", chat("abc123", "Check again, what's my name?"))
