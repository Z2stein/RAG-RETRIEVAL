from openai import OpenAI
from openai.types import completion

from rag_retrieval.llm import LlmModel
from rag_retrieval.vector_db import VectioDb


def main() -> None:
    model:LlmModel = LlmModel()
    v_db:VectioDb = VectioDb()

    question:str = input("whats the question?")
#    vdb_context = v_db.ask(question)
 #   print(model.ask(vdb_context,question))
    print(model.ask_with_tools(question))
