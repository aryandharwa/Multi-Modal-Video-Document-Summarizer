from django.db import models

class SummaryJob(models.Model):
    STATUS_CHOICES = [("pending","pending"),("running","running"),("done","done"),("failed","failed")]
    created_at = models.DateTimeField(auto_now_add=True)
    source_type = models.CharField(max_length=32)  # "video","pdf","text"
    source_meta = models.JSONField(default=dict)   # {url, title, ...}
    status = models.CharField(max_length=16, default="pending", choices=STATUS_CHOICES)
    result = models.TextField(blank=True, default="")
    score = models.FloatField(null=True, blank=True)  # optional quality metric
