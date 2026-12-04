import hashlib
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.embeddings import Embeddings
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_openai import ChatOpenAI
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

TXT_PATH = Path(__file__).parents[2] / "assets" / "nike-10k-2023.txt"

text = TXT_PATH.read_text(encoding="utf-8")
print(f"[load] {len(text)} chars")

chunks = RecursiveCharacterTextSplitter(
    chunk_size=1000, chunk_overlap=200, add_start_index=True
).split_text(text)
print(f"[split] {len(chunks)} chunks")


class HashEmbeddings(Embeddings):
    def __init__(self, dim: int = 4096):
        self.dim = dim

    def _embed(self, text: str) -> list[float]:
        vec = [0.0] * self.dim
        for i in range(max(len(text) - 2, 1)):
            idx = int.from_bytes(
                hashlib.md5(text[i : i + 3].encode()).digest()[:4], "little"
            )
            vec[idx % self.dim] += 1.0
        norm = sum(v * v for v in vec) ** 0.5 or 1.0
        return [v / norm for v in vec]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._embed(t) for t in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._embed(text)


vector_store = InMemoryVectorStore(HashEmbeddings())
vector_store.add_texts(chunks)
retriever = vector_store.as_retriever(search_kwargs={"k": 4})

prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            (
                "You can only answer based on the context; "
                "if you can't find the answer, say 'I cannot answer based on the provided materials'."
            ),
        ),
        ("human", "Context：\n{context}\n\nQuestion：{question}"),
    ]
)

model = ChatOpenAI(
    model=os.environ["LLM_MODEL_ID"],
    base_url=os.environ["LLM_BASE_URL"],
    api_key=os.environ["LLM_API_KEY"],
)

chain = (
    {
        "context": retriever | (lambda docs: "\n\n".join(d.page_content for d in docs)),
        "question": lambda x: x,
    }
    | prompt
    | model
    | StrOutputParser()
)

if __name__ == "__main__":
    question = (
        sys.argv[1] if len(sys.argv) > 1 else "What was Nike's revenue in fiscal 2023?"
    )
    print(f"[question] {question}\n")

    for doc in retriever.invoke(question):
        print(f"[hit] {doc.page_content[:100]!r}...")
    print("\n[answer]")
    for token in chain.stream(question):
        print(token, end="", flush=True)
    print()
