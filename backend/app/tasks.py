import threading
from .utils import summarize_text_streaming
from channels.layers import get_channel_layer
import asyncio
from .models import SummaryJob
from asgiref.sync import async_to_sync

def start_summary_task(job_id, text=None):
    """
    Fire-and-forget: start an asyncio task that connects to the channel layer group and runs summarizer.
    For dev, we'll run an asyncio task in a background thread. For production use Celery or a proper worker.
    """
    def target():
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        channel_layer = get_channel_layer()
        # If no text provided, loader should fetch transcript from job.source_meta (not implemented here)
        job = SummaryJob.objects.get(pk=job_id)
        source_text = text or job.source_meta.get("transcript","")
        # run summarization streaming — it will publish to group "summary_{job_id}"
        loop.run_until_complete(summarize_text_streaming(source_text, job_id, f"summary_{job_id}", channel_layer))
        loop.close()
    t = threading.Thread(target=target, daemon=True)
    t.start()

