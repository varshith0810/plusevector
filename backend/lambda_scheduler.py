"""AWS Lambda entry point for scheduled PulseVector jobs.

EventBridge Scheduler payloads:
  {"job": "pipeline"}
  {"job": "digest", "cadence": "daily", "run_id": "..."}
  {"job": "digest", "cadence": "weekly", "run_id": "..."}
"""
import asyncio
import uuid

from dotenv import load_dotenv

load_dotenv()

_LOOP = asyncio.new_event_loop()
asyncio.set_event_loop(_LOOP)


async def _run(event: dict) -> dict:
    from routers import digest, pipeline

    job = event.get("job", "pipeline")
    if job == "pipeline":
        result = await pipeline.run_pipeline()
        return {"ok": True, "job": job, "result": result}

    if job == "digest":
        cadence = event.get("cadence")
        if cadence not in {"daily", "weekly"}:
            raise ValueError("digest job requires cadence=daily|weekly")
        run_id = event.get("run_id") or f"scheduled-{cadence}-{uuid.uuid4().hex}"
        await digest._send_digest(cadence, run_id)
        return {"ok": True, "job": job, "cadence": cadence, "run_id": run_id}

    raise ValueError(f"Unsupported scheduled job: {job}")


def handler(event, context):
    del context
    return _LOOP.run_until_complete(_run(event))
