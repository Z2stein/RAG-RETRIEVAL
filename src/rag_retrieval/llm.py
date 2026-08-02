from __future__ import annotations

import asyncio
import logging
import os
from typing import Any

from agents import (
    Agent,
    OpenAIChatCompletionsModel,
    Runner,
    set_tracing_disabled,
)
from agents.mcp import MCPServerStreamableHttp
from agents.stream_events import RunItemStreamEvent
from openai import AsyncOpenAI


OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
MODEL_NAME = "~deepseek/deepseek-v4-flash-latest"
MCP_SERVER_URL = "http://127.0.0.1:8005/mcp"


logger = logging.getLogger(__name__)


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

            result = Runner.run_streamed(
                starting_agent=agent,
                input=question,
            )

            logger.info("Agent gestartet: %s", agent.name)

            async for event in result.stream_events():
                self._log_event(event)

        final_output = result.final_output

        if not isinstance(final_output, str):
            raise TypeError(
                "Der Agent hat keine Textantwort zurückgegeben."
            )

        usage = result.context_wrapper.usage

        logger.info(
            "Agent beendet: requests=%s input_tokens=%s "
            "output_tokens=%s total_tokens=%s",
            usage.requests,
            usage.input_tokens,
            usage.output_tokens,
            usage.total_tokens,
        )

        return final_output

    @staticmethod
    def _log_event(event: object) -> None:
        if not isinstance(event, RunItemStreamEvent):
            return

        if event.name == "tool_called":
            logger.info(
                "Tool-Aufruf angefordert: %s",
                event.item,
            )
            return

        if event.name == "tool_output":
            logger.info(
                "Tool-Ergebnis erhalten: %s",
                event.item,
            )
            return

        if event.name == "message_output_created":
            logger.info(
                "Agent-Nachricht erzeugt: %s",
                event.item,
            )
            return

        logger.debug(
            "Agent-Event: name=%s item=%s",
            event.name,
            event.item,
        )

    def ask_with_tools_sync(self, question: str) -> str:
        return asyncio.run(self.ask_with_tools(question))


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s | %(levelname)s | "
            "%(name)s | %(message)s"
        ),
    )


set_tracing_disabled(True)