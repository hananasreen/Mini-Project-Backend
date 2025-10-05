from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from accounts.models import StudentProfile
from accounts.serializers_officer import StudentProfileWithApplicationsSerializer

class OfficerViewStudentProfile(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, student_id):
        try:
            # Lookup StudentProfile by related User ID
            student = StudentProfile.objects.get(user__id=student_id)
            print("Request by:", request.user.username)
            print("Student assigned to:", student.officer.username if student.officer else "No officer assigned")


            # 🔐 Access control: Only assigned officer can view
            if student.officer != request.user:
                return Response({'error': 'Access denied'}, status=403)

            serializer = StudentProfileWithApplicationsSerializer(
                student, context={'request': request}
            )
            return Response(serializer.data)

        except StudentProfile.DoesNotExist:
            return Response({'error': 'Student not found'}, status=404)

