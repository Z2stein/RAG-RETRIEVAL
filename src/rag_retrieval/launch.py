import asyncio
import logging
from logging import DEBUG, INFO

from openai import OpenAI
from openai.types import completion

from rag_retrieval.llm import LlmModel
from rag_retrieval.vector_db import VectioDb

logging.basicConfig(level=INFO)
logging.getLogger("rag_retrieval").setLevel(logging.DEBUG)
log= logging.getLogger(__name__)
def main() -> None:
    log.info("Tool started")
    model:LlmModel = LlmModel()
    v_db:VectioDb = VectioDb()

    question:str = input("whats the question?")
#    vdb_context = v_db.ask(question)
 #   print(model.ask(vdb_context,question))
    print( asyncio.run( model.ask_with_tools(question)))
