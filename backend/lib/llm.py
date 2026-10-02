"""Amazon Bedrock LLM enrichment for PulseVector."""
import asyncio
import os
from typing import Any

import boto3
from botocore.exceptions import BotoCoreError, ClientError

AWS_REGION = os.environ.get("AWS_REGION", "ap-south-1")
BEDROCK_MODEL_ID = os.environ.get("BEDROCK_MODEL_ID", "amazon.nova-micro-v1:0")
_TIMEOUT_DEFAULT = 90.0


def _client():
    return boto3.client("bedrock-runtime", region_name=AWS_REGION)


def llm_available() -> bool:
    """Return whether Bedrock is configured through the normal AWS credential chain."""
    try:
        return bool(_client())
    except Exception:
        return False


async def complete(
    system_message: str,
    prompt: str,
    session_id: str,
    timeout: float = _TIMEOUT_DEFAULT,
) -> str:
    """Run a Bedrock Converse request with one retry.

    The session_id is retained in the signature for compatibility with the old
    integration; Bedrock Converse is stateless unless prior messages are sent.
    """
    del session_id
    messages = [{"role": "user", "content": [{"text": prompt}]}]

    last_error: Exception | None = None
    for attempt in range(2):
        try:
            def invoke() -> dict[str, Any]:
                return _client().converse(
                    modelId=BEDROCK_MODEL_ID,
                    system=[{"text": system_message}],
                    messages=messages,
                    inferenceConfig={
                        "maxTokens": 700,
                        "temperature": 0.2,
                        "topP": 0.9,
                    },
                )

            response = await asyncio.wait_for(asyncio.to_thread(invoke), timeout=timeout)
            content = response.get("output", {}).get("message", {}).get("content", [])
            text = "".join(part.get("text", "") for part in content if isinstance(part, dict))
            if text.strip():
                return text
            last_error = RuntimeError("empty Bedrock response")
        except (BotoCoreError, ClientError, asyncio.TimeoutError, Exception) as exc:
            last_error = exc
            if attempt == 0:
                await asyncio.sleep(2)

    raise last_error if last_error else RuntimeError("Bedrock request failed")
