from __future__ import annotations

import asyncio
import os

from agents import (
    Agent,
    OpenAIChatCompletionsModel,
    Runner,
    set_tracing_disabled,
)
from agents.mcp import MCPServerStreamableHttp
from openai import AsyncOpenAI


OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
MODEL_NAME = "~deepseek/deepseek-v4-flash-latest"
MCP_SERVER_URL = "http://127.0.0.1:8005/mcp"


class LlmModel:
    def __init__(self) -> None:
        api_key = os.environ["OPENROUTER_API_KEY"]

        openrouter_client = AsyncOpenAI(
            base_url=OPENROUTER_BASE_URL,
            api_key=api_key,
        )

        self._model = OpenAIChatCompletionsModel(
            model=MODEL_NAME,
            openai_client=openrouter_client,
        )

    async def ask_with_tools(self, question: str) -> str:
        async with MCPServerStreamableHttp(
                name="ChromaDB MCP",
                params={
                    "url": MCP_SERVER_URL,
                    "timeout": 30,
                },
                cache_tools_list=True,
        ) as mcp_server:
            agent = Agent[None](
                name="Knowledgebase Assistant",
                model=self._model,
                instructions=(
                    "Beantworte Fragen ausschließlich auf Basis der "
                    "verfügbaren Wissensdatenbanken. "
                    "Verwende zuerst get_knowledgebase_names, wenn nicht "
                    "bekannt ist, welche Wissensdatenbank relevant ist. "
                    "Verwende anschließend search_knowledgebase. "
                    "Nenne bei jeder Aussage die vom Tool gelieferten Quellen. "
                    "Erfinde keine Quellen."
                ),
                mcp_servers=[mcp_server],
            )

            result = await Runner.run(
                starting_agent=agent,
                input=question,
            )

        final_output = result.final_output

        if not isinstance(final_output, str):
            raise TypeError(
                "Der Agent hat keine Textantwort zurückgegeben."
            )

        return final_output

    def ask_with_tools_sync(self, question: str) -> str:
        return asyncio.run(self.ask_with_tools(question))

