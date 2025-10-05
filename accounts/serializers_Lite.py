from rest_framework import serializers
from .models import StudentProfile
class StudentProfileLiteSerializer(serializers.ModelSerializer):
    profile_picture_url = serializers.SerializerMethodField()

    def get_profile_picture_url(self, obj):
        request = self.context.get('request')
        return request.build_absolute_uri(obj.profile_image.url) if obj.profile_image and request else None

    class Meta:
        model = StudentProfile
        fields = [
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
            'profile_picture_url'  # ✅ Add this
        ]
