# check_db.py
import chromadb
from chromadb.utils import embedding_functions

chroma_client = chromadb.PersistentClient(path="./chroma_db")
embedding_fn = embedding_functions.DefaultEmbeddingFunction()
collection = chroma_client.get_or_create_collection(
    name="agent_memory",
    embedding_function=embedding_fn
)

# Получаем все записи
results = collection.get()

print(f"Всего записей: {len(results['documents'])}\n")

for i, doc in enumerate(results['documents']):
    print(f"--- Запись {i+1} ---")
    print(doc[:300])
    print()