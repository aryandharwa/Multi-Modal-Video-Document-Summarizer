import json
from channels.generic.websocket import AsyncWebsocketConsumer
from .models import SummaryJob
from channels.db import database_sync_to_async
from .utils import summarize_text_streaming

class SummaryConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.job_id = self.scope["url_route"]["kwargs"]["job_id"]
        self.group_name = f"summary_{self.job_id}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()
        # Optionally send initial job state
        job = await database_sync_to_async(SummaryJob.objects.get)(pk=self.job_id)
        await self.send_json({"type":"job_status", "status": job.status})

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        # Clients can send control messages, e.g. {"action":"start"} or provide transcript chunks
        data = json.loads(text_data)
        action = data.get("action")
        if action == "start":
            # caller might want server to begin summarization; utility will stream messages back
            await self.send_json({"type":"ack", "message":"starting"})
            # summarization may be long-running — run in utils.summarize_text_streaming which yields pieces
            source_text = data.get("text") or ""
            async for msg in summarize_text_streaming(source_text, job_id=int(self.job_id), group_name=self.group_name, channel_layer=self.channel_layer):
                # each msg is dict
                await self.channel_layer.group_send(self.group_name, {"type":"summary.message", "message":msg})
        else:
            await self.send_json({"type":"error","message":"unknown action"})

    async def summary_message(self, event):
        # event["message"] is a dict to forward to clients
        await self.send_json(event["message"])
