import os

from chromadb import Client, HttpClient, QueryResult



class VectioDb:
    def __init__(self) -> None:
        self._client = HttpClient(
            host=os.getenv("CHROMA_HOST", "localhost"),
            port=int(os.getenv("CHROMA_PORT", "8000")),
        )
    def ask(self, question: str,n_results: int = 10,collection_name="meine_chunks") -> str:
        self._collection=self._client.get_collection(collection_name)
        result:QueryResult = self._collection.query(query_texts=question, n_results=n_results)
        return str(result)

    def get_collections(self) -> list[str]:
        return [collection.name for collection in self._client.list_collections()]





