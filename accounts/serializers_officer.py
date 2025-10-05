from rest_framework import serializers
from .models import StudentProfile
from jobs.models import JobApplication

class JobApplicationNestedSerializer(serializers.ModelSerializer):
    job_title = serializers.CharField(source='job.title', read_only=True)
    company = serializers.CharField(source='job.company', read_only=True)
    cv_url = serializers.SerializerMethodField()
    portfolio_url = serializers.SerializerMethodField()
    certificate_url = serializers.SerializerMethodField()

    class Meta:
        model = JobApplication
        fields = ['id', 'job_title', 'company', 'cv_url', 'portfolio_url', 'certificate_url']
    def get_cv_url(self, obj):
        request = self.context.get('request')
        return request.build_absolute_uri(obj.cv_url.url) if obj.cv_url and request else None

    def get_portfolio_url(self, obj):
        request = self.context.get('request')
        return request.build_absolute_uri(obj.portfolio_url.url) if obj.portfolio_url and request else None

    def get_certificate_url(self, obj):
        request = self.context.get('request')
        return request.build_absolute_uri(obj.certificate_url.url) if obj.certificate_url and request else None

class StudentProfileWithApplicationsSerializer(serializers.ModelSerializer):
    applications = serializers.SerializerMethodField()
    class Meta:
        model = StudentProfile
        fields = [
            'id', 'full_name', 'email', 'contact', 'linkedin', 'github',
            'bio', 'education', 'experience', 'skills', 'student_score',
            'profile_image', 'applications'
        ]


    def get_applications(self, obj):
        # Get JobApplications by User linked to this StudentProfile
        user = obj.user  # assuming StudentProfile has a OneToOne to User
        applications = JobApplication.objects.filter(student=user)
        request = self.context.get('request')
        return JobApplicationNestedSerializer(applications, many=True, context={'request': request}).data
    
    def get_profile_image(self, obj):
        request = self.context.get('request')
        if obj.profile_image and request is not None:
            return request.build_absolute_uri(obj.profile_image.url)
        return None