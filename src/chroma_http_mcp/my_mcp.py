import asyncio

from mcp.server import MCPServer

from rag_retrieval import vector_db
from rag_retrieval.vector_db import VectioDb

mcp = MCPServer("Demo")
cur_vector_db = VectioDb()

@mcp.tool()
def hello_world()-> str:
    return "Hello World!"

@mcp.tool()
def search_knowledgebase(knowledgebase:str, question:str) -> str:
    """Durchsucht die Wissensdatenbank nach relevanten Informationen zu einer Frage
und gibt die passendsten Textstellen zurück."""
    return cur_vector_db.ask(question=question,collection_name= knowledgebase)

@mcp.tool()
def get_knowledgebase_names() -> list[str]:
    """Gibt die Namen aller verfügbaren ChromaDB-Wissensdatenbanken zurück."""
    return cur_vector_db.get_collections()

def start_server()->None:
    asyncio.run(mcp.run_streamable_http_async(port=8005, host="0.0.0.0"))