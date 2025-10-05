from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from .models import StudentProfile
from .serializers import StudentProfileSerializer
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.decorators import parser_classes
from jobs.models import JobApplication

@api_view(["POST"])
@permission_classes([AllowAny])
def login_view(request):
    username = request.data.get("username")
    password = request.data.get("password")
    if not username or not password:
        return Response({"error": "Provide username and password"}, status=status.HTTP_400_BAD_REQUEST)
    user = authenticate(username=username, password=password)
    if not user:
        return Response({"error": "Invalid credentials"}, status=status.HTTP_400_BAD_REQUEST)
    if not user.is_active:
        return Response({"error": "User disabled"}, status=status.HTTP_403_FORBIDDEN)
    token, _ = Token.objects.get_or_create(user=user)
    return Response({"token": token.key, "is_staff": user.is_staff, "username": user.username})

@api_view(["POST"])
@permission_classes([AllowAny])
def register_view(request):
    username = request.data.get("username")
    password = request.data.get("password")
    is_staff = request.data.get("is_staff", False)
    if User.objects.filter(username=username).exists():
        return Response({"error": "Username exists"}, status=status.HTTP_400_BAD_REQUEST)
    user = User.objects.create_user(username=username, password=password, is_staff=is_staff)
    if not is_staff:
        StudentProfile.objects.create(user=user)
    token = Token.objects.create(user=user)
    return Response({"token": token.key, "is_staff": user.is_staff, "username": user.username})

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def profile_view(request):
    user = request.user
    if not user.is_staff:
        profile, created = StudentProfile.objects.get_or_create(user=user)
        from accounts.serializers_Lite import StudentProfileLiteSerializer
        serializer = StudentProfileLiteSerializer(profile, context={"request": request})
        return Response(serializer.data)

    return Response({"username": user.username, "is_staff": True})





@api_view(["POST", "PUT"])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def update_profile(request):
    profile, created = StudentProfile.objects.get_or_create(user=request.user)

    serializer = StudentProfileSerializer(profile, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()  # Save the profile
        # Optionally update existing job applications with the new snapshot
        for app in JobApplication.objects.filter(student=request.user):
            app.profile_snapshot = StudentProfileSerializer(profile, context={'request': request}).data
            app.save()

        return Response(serializer.data)
    
    return Response(serializer.errors, status=400)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_student_profile(request, user_id):
    if not request.user.is_staff:
        return Response({"error": "Permission denied."}, status=403)

    try:
        student_user = User.objects.get(id=user_id, is_staff=False)
        profile = getattr(student_user, "profile", None)
        if not profile:
            return Response({"error": "Profile not found."}, status=404)

        applications = JobApplication.objects.select_related('job').filter(student=student_user)

        profile_data = StudentProfileSerializer(profile, context={'request': request}).data

        applications_data = []
        for app in applications:
            applications_data.append({
                "id": app.id,
                "job_title": app.job.title if app.job else "Not Provided",
                "company": app.job.company if app.job else "Not Provided",
                "status": app.status or "Pending",
                "cv": request.build_absolute_uri(app.cv.url) if app.cv else "",
                "portfolio": request.build_absolute_uri(app.portfolio.url) if app.portfolio else "",
                "certificate": request.build_absolute_uri(app.certificate.url) if app.certificate else "",
            })

        profile_data['applications'] = applications_data
        return Response(profile_data)

    except User.DoesNotExist:
        return Response({"error": "Student not found."}, status=404)
    except Exception as e:
        return Response({"error": str(e)}, status=500)

