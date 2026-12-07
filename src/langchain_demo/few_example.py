import os

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.utils.function_calling import tool_example_to_messages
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


examples = [
    ("The ocean is vast and blue. It's more than 20,000 feet deep.", Data(people=[])),
    (
        "Fiona traveled far from France to Spain.",
        Data(people=[Person(name="Fiona", hair_color=None, height_in_meters=None)]),
    ),
]

few_shot_messages = []
for text, tool_call in examples:
    ai_response = "Detected people." if tool_call.people else "Detected no people."
    few_shot_messages.extend(
        tool_example_to_messages(text, [tool_call], ai_response=ai_response)
    )
print(f"Few shot extend to {len(few_shot_messages)} messages")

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
    "The solar system's largest planet is a gas giant.",
    "Fiona traveled far from France to Spain.",
]:
    result = structured_llm.invoke(
        tagging_prompt.invoke({"text": text, "examples": few_shot_messages})
    )
    print(text)
    print(" ->", result)
