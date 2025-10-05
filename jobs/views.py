# jobs/views.py
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .models import Job, JobApplication
from .serializers import JobSerializer, JobApplicationSerializer, ApplicantDetailSerializer
from rest_framework.views import APIView
from rest_framework import permissions

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def post_job(request):
    if not request.user.is_staff:
        return Response({"error": "Only placement officers can post jobs."},
                        status=status.HTTP_403_FORBIDDEN)

    serializer = JobSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(posted_by=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# ✅ Corrected get_jobs without duplicated decorators
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_jobs(request):
    if request.user.is_staff:
        # Placement officer sees only their posted jobs
        jobs = Job.objects.filter(posted_by=request.user).order_by('-created_at')
    else:
        # Students see all jobs
        jobs = Job.objects.all().order_by('-created_at')

    serializer = JobSerializer(jobs, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def apply_job(request, job_id):
    try:
        job = Job.objects.get(id=job_id)
    except Job.DoesNotExist:
        return Response({"error": "Job not found"}, status=404)

    existing_app = JobApplication.objects.filter(job=job, student=request.user).first()
    if existing_app:
        serializer = JobApplicationSerializer(existing_app)
        return Response(serializer.data, status=200)

    # Create application without profile_snapshot
    application = JobApplication.objects.create(
        job=job,
        student=request.user
    )

    # Handle uploaded files if any
    for file_field in ['cv_url', 'portfolio_url', 'certificate_url']:
        if file_field in request.FILES:
            setattr(application, file_field, request.FILES[file_field])

    application.save()
    serializer = JobApplicationSerializer(application)
    return Response(serializer.data, status=201)

  



@api_view(["PATCH"])
@permission_classes([IsAuthenticated])
def update_application_status(request, application_id):
    if not request.user.is_staff:
        return Response(
            {"error": "Only placement officers can update application status."},
            status=status.HTTP_403_FORBIDDEN
        )

    try:
        application = JobApplication.objects.get(id=application_id)
    except JobApplication.DoesNotExist:
        return Response({"error": "Application not found"}, status=status.HTTP_404_NOT_FOUND)

    new_status = request.data.get("status")
    if new_status not in ["Accepted", "Rejected", "Pending"]:
        return Response({"error": "Invalid status"}, status=status.HTTP_400_BAD_REQUEST)

    application.status = new_status
    application.save()

    serializer = JobApplicationSerializer(application)
    return Response(serializer.data, status=status.HTTP_200_OK)

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def list_applications(request):
    applications = JobApplication.objects.all().order_by("-applied_at")
    serializer = JobApplicationSerializer(applications, many=True)
    return Response(serializer.data)


class UploadDocumentsAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, application_id):
        try:
            application = JobApplication.objects.get(id=application_id, student=request.user)
        except JobApplication.DoesNotExist:
            return Response({"error": "Application not found"}, status=status.HTTP_404_NOT_FOUND)

        # Save files directly to model fields
        if 'cv_url' in request.FILES:
            application.cv_url = request.FILES['cv_url']
        if 'portfolio_url' in request.FILES:
            application.portfolio_url = request.FILES['portfolio_url']
        if 'certificate_url' in request.FILES:
            application.certificate_url = request.FILES['certificate_url']

        application.save()

        serializer = JobApplicationSerializer(application, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)

@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def delete_job(request, job_id):
    # Only staff (placement officer) can delete
    if not request.user.is_staff:
        return Response(
            {"error": "Only placement officers can delete jobs."},
            status=status.HTTP_403_FORBIDDEN
        )

    try:
        job = Job.objects.get(id=job_id, posted_by=request.user)
    except Job.DoesNotExist:
        return Response({"error": "Job not found"}, status=status.HTTP_404_NOT_FOUND)

    job.delete()
    return Response({"message": "Job deleted successfully"}, status=status.HTTP_200_OK)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_applications(request):
    applications = request.user.applications.all()  # your queryset
    serializer = JobApplicationSerializer(applications, many=True, context={'request': request})
    return Response(serializer.data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_applicants(request, job_id):
    if not request.user.is_staff:
        return Response(
            {"error": "Only placement officers can view applicants."},
            status=status.HTTP_403_FORBIDDEN
        )

    try:
        job = Job.objects.get(id=job_id, posted_by=request.user)
    except Job.DoesNotExist:
        return Response({"error": "Job not found"}, status=status.HTTP_404_NOT_FOUND)

    # Fetch applications along with student profile efficiently
    applications = JobApplication.objects.select_related('student', 'student__profile').filter(job=job).order_by("-applied_at")

    # Use the detailed serializer here
    serializer = ApplicantDetailSerializer(applications, many=True, context={'request': request})
    return Response(serializer.data, status=status.HTTP_200_OK)

# jobs/views.py

# ... (other imports)

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def my_posted_jobs(request):
    """
    Returns a list of all jobs posted by the currently authenticated officer.
    This view addresses the Flutter app's call to /api/jobs/my-posted/.
    """
    if not request.user.is_staff:
        return Response(
            {"error": "Permission denied. Only placement officers can view posted jobs."},
            status=status.HTTP_403_FORBIDDEN
        )

    # Filter jobs posted by the current officer
    jobs = Job.objects.filter(posted_by=request.user).order_by('-created_at')

    serializer = JobSerializer(jobs, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)