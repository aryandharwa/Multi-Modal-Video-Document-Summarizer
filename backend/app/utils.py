import os
import math
import asyncio
import httpx
from django.conf import settings
from .models import SummaryJob
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# Basic chunker
def chunk_text(text, max_tokens=2000, approx_chars_per_token=4):
    max_chars = max_tokens * approx_chars_per_token
    for i in range(0, len(text), max_chars):
        yield text[i:i+max_chars]

async def call_openai_chat(prompt, temperature=0.1, model="gpt-4"):
    headers = {"Authorization": f"Bearer {OPENAI_API_KEY}"}
    payload = {
        "model": model,
        "messages": [{"role":"user","content":prompt}],
        "temperature": temperature,
    }
    async with httpx.AsyncClient(timeout=120) as client:
        resp = await client.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
        text = data["choices"][0]["message"]["content"]
        return text

async def summarize_text_streaming(source_text, job_id, group_name, channel_layer):
    """
    Streaming summarizer:
     - chunk source_text
     - summarise each chunk with GPT-4 (or gpt-4o)
     - progressively send partial summaries to clients via channel_layer.group_send
     - finally merge partial summaries and call GPT-4 for a final abstract summary
    """
    job = await asyncio.get_event_loop().run_in_executor(None, lambda: SummaryJob.objects.get(pk=job_id))
    job.status = "running"
    job.save()

    partials = []
    idx = 0
    try:
        for chunk in chunk_text(source_text, max_tokens=1500):
            idx += 1
            # prompt: summarize chunk with key-sentences and timestamp notes if available
            prompt = f"Summarize the following transcript chunk into concise bullets (max 6 bullets). Keep important entities. Text:\n\n{chunk}"
            summary = await call_openai_chat(prompt)
            partials.append(summary)
            # stream partial result to clients
            await channel_layer.group_send(group_name, {"type":"summary.message", "message":{"type":"partial","index":idx,"text":summary}})
            await asyncio.sleep(0.2)  # small backoff
        # combine partials and ask for an abstract final summary + key sentences
        combined = "\n\n".join(partials)
        final_prompt = f"Combine these partial summaries into a coherent final executive summary (max 8 sentences) and return 5 key sentences and 5 action items:\n\n{combined}"
        final_summary = await call_openai_chat(final_prompt)
        # store job
        job.result = final_summary
        job.status = "done"
        job.save()
        await channel_layer.group_send(group_name, {"type":"summary.message", "message":{"type":"final","text": final_summary}})
        return [{"type":"final","text":final_summary}]
    except Exception as e:
        job.status = "failed"
        job.result = str(e)
        job.save()
        await channel_layer.group_send(group_name, {"type":"summary.message", "message":{"type":"error","error": str(e)}})
        return []
