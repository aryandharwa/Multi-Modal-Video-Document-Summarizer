from rest_framework import serializers
from .models import SummaryJob

class SummaryJobSerializer(serializers.ModelSerializer):
    class Meta:
        model = SummaryJob
        fields = "__all__"
