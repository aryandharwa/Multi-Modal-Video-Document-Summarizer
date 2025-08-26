from django.urls import path
from . import views

urlpatterns = [
    path("submit/", views.submit_job, name="submit_job"),
    path("jobs/<int:pk>/", views.job_detail, name="job_detail"),
]
