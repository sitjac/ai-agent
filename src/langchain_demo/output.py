import os

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field


class Classification(BaseModel):
    sentiment: str = Field(
        ...,
        description="The sentiment of the text",
        json_schema_extra={"enum": ["happy", "neutral", "sad"]},
    )
    aggressiveness: int = Field(
        ...,
        description="How aggressive the text is on a scale from 1 to 10",
        json_schema_extra={"enum": [1, 2, 3, 4, 5]},
    )
    language: str = Field(
        ...,
        description="The language the text is written in",
        json_schema_extra={
            "enum": ["spanish", "english", "french", "german", "italian"]
        },
    )


tagging_prompt = ChatPromptTemplate.from_template(
    """
    Extract the desired information from the following passage.
    Only extract the properties mentioned in the 'Classification' function.
    Passage:
    {input}
    """
)

load_dotenv()

model = ChatOpenAI(
    model=os.environ["LLM_MODEL_ID"],
    base_url=os.environ["LLM_BASE_URL"],
    api_key=os.environ["LLM_API_KEY"],
)

structured_llm = model.with_structured_output(Classification, method="function_calling")

for text in [
    "Estoy increiblemente contento de haberte conocido! Creo que seremos muy buenos amigos!",
    "Estoy muy enojado con vos! Te voy a dar tu merecido!",
]:
    response = structured_llm.invoke(tagging_prompt.invoke({"input": text}))
    print(response.model_dump())
