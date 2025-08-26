from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import SummaryJob
from .serializers import SummaryJobSerializer
from django.shortcuts import get_object_or_404
from .tasks import start_summary_task

@api_view(["POST"])
def submit_job(request):
    """
    Accepts JSON: { source_type: "pdf"|"video"|"text", source_meta: {...}, text: optional raw transcript }
    Creates SummaryJob and triggers async processing (but basic path uses websocket worker too).
    """
    data = request.data.copy()
    job = SummaryJob.objects.create(
        source_type=data.get("source_type","text"),
        source_meta=data.get("source_meta",{}),
        status="pending"
    )
    if data.get("text"):
        job.result = ""  # worker will use provided text
    job.save()
    # start background task
    start_summary_task(job.id, text=data.get("text"))
    return Response({"job_id": job.id})

@api_view(["GET"])
def job_detail(request, pk):
    job = get_object_or_404(SummaryJob, pk=pk)
    return Response(SummaryJobSerializer(job).data)
