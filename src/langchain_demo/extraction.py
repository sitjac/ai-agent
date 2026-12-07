import os

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

load_dotenv()

model = ChatOpenAI(
    model=os.environ["LLM_MODEL_ID"],
    base_url=os.environ["LLM_BASE_URL"],
    api_key=os.environ["LLM_API_KEY"],
)


class Person(BaseModel):
    """Information about a person."""

    name: str | None = Field(default=None, description="The name of the person")
    hair_color: str | None = Field(
        default=None, description="The color of the person's hair if known"
    )
    height_in_meters: str | None = Field(
        default=None,
        description="Height measured in meters, converted from feet if needed",
    )


class Data(BaseModel):
    """Extracted data about people."""

    people: list[Person]


tagging_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            (
                "You are an expert extraction algorithm. "
                "Only extract relevant information from the text. "
                "If you do not know the value of an attribute asked to extract, "
                "return null for the attribute's value."
            ),
        ),
        MessagesPlaceholder("examples"),
        ("human", "{text}"),
    ]
)

structured_llm = model.with_structured_output(Data, method="function_calling")

for text in [
    "Alan Smith is 6 feet tall and has blond hair.",
    (
        "My name is Jeff, my hair is black and i am 6 feet tall. "
        "Anna has the same color hair as me."
    ),
]:
    result = structured_llm.invoke(
        tagging_prompt.invoke({"text": text, "examples": []})
    )
    print(result)
