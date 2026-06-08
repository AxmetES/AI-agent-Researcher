# db.py
import chromadb
import uuid
from chromadb.utils import embedding_functions

chroma_client = chromadb.PersistentClient(path="./chroma_db")
embedding_fn = embedding_functions.DefaultEmbeddingFunction()

collection = chroma_client.get_or_create_collection(
    name="agent_memory",
    embedding_function=embedding_fn
)


def save_note(content: str) -> str:
    collection.add(
        documents=[content],
        ids=[str(uuid.uuid4())]
    )
    return "Сохранено в память"


def read_memory(query: str = "", **kwargs) -> str:
    if not query:
        results = collection.get(limit=3)
        if not results["documents"]:
            return "Память пуста"
        return "\n".join(results["documents"])

    results = collection.query(
        query_texts=[query],
        n_results=3
    )

    if not results["documents"][0]:
        return "Память пуста"

    return "\n".join(results["documents"][0])