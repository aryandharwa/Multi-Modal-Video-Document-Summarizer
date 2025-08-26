from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r"ws/summarize/(?P<job_id>\d+)/$", consumers.SummaryConsumer.as_asgi()),
]

