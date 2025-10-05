from rest_framework import serializers
from django.contrib.auth.models import User
from .models import StudentProfile
from jobs.serializers import NestedApplicationSerializerLite

# Full user info serializer
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'email', 'is_staff']


# Full serializer for student profile API
class StudentProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    profile_image_url = serializers.SerializerMethodField()

    # Only use applications in full API, not for nested usage
    applications = serializers.SerializerMethodField()

    class Meta:
        model = StudentProfile
        fields = [
            'user',
            'roll_number',
            'full_name',
            'email',
            'contact',
            'github',
            'linkedin',
            'bio',
            'education',
            'experience',
            'skills',
            'student_score',
            'profile_image_url',
            'applications',  # Safe here
        ]
        read_only_fields = ['user', 'student_score', 'profile_image_url', 'applications']

    def get_applications(self, obj):
        applications = obj.user.applications.all()  # <-- use related_name here
        serializer = NestedApplicationSerializerLite(applications, many=True, context=self.context)
        return serializer.data

    def get_profile_image_url(self, obj):
        if obj.profile_image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.profile_image.url)
            return obj.profile_image.url
        return None
