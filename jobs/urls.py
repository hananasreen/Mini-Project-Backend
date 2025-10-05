from django.urls import path
from .views import (
    post_job, get_jobs, apply_job, get_applicants,
    list_applications, update_application_status,
    UploadDocumentsAPIView, delete_job, my_applications, my_posted_jobs
)
from . import views

urlpatterns = [
    # Job endpoints
    path("jobs/", get_jobs, name="get_jobs"),
    path("jobs/post/", post_job, name="post_job"),
# jobs/urls.py
    path("jobs/<int:job_id>/apply/", apply_job, name="apply-job"),
    path("jobs/<int:job_id>/delete/", delete_job, name="delete_job"),
    path("jobs/<int:job_id>/applicants/", get_applicants, name="get_applicants"),
     path("jobs/my-posted/", my_posted_jobs, name="my_posted_jobs"), 

    # Application endpoints
    path("applications/", list_applications, name="list_applications"),
    path("applications/my/", my_applications, name="my_applications"),
    path('applications/<int:application_id>/update/',views.update_application_status,name='update-application-status'),
    path("applications/<int:application_id>/documents/", UploadDocumentsAPIView.as_view(), name="upload_documents"),
]
