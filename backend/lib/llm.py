"""LLM enrichment via the Emergent universal key (emergentintegrations).

Used by the pipeline to write each trend's plain-language summary and
"Why it's trending" explanation from the real clustered source items.
Credentials are read server-side only and never exposed to the client.
"""
import asyncio
import os

from emergentintegrations.llm.chat import LlmChat, UserMessage, TextDelta, StreamDone

MODEL_PROVIDER = "openai"
MODEL_NAME = "gpt-5.4"


def llm_available() -> bool:
    return bool(os.environ.get("EMERGENT_LLM_KEY"))


async def complete(system_message: str, prompt: str, session_id: str, timeout: float = 90.0) -> str:
    api_key = os.environ["EMERGENT_LLM_KEY"]
    chunks: list[str] = []
    last_error: Exception | None = None

    for attempt in range(2):
        chat = LlmChat(
            api_key=api_key,
            session_id=f"{session_id}-a{attempt}",
            system_message=system_message,
        ).with_model(MODEL_PROVIDER, MODEL_NAME)
        chunks = []

        async def consume() -> None:
            async for event in chat.stream_message(UserMessage(text=prompt)):
                if isinstance(event, TextDelta):
                    chunks.append(event.content)
                elif isinstance(event, StreamDone):
                    break

        try:
            await asyncio.wait_for(consume(), timeout=timeout)
            if chunks:
                return "".join(chunks)
            last_error = RuntimeError("empty LLM response")
        except Exception as exc:  # noqa: BLE001 — retried once below
            last_error = exc
            await asyncio.sleep(2)

    raise last_error if last_error else RuntimeError("LLM call failed")
