from rest_framework import serializers
from .models import Job, JobApplication
from accounts.models import StudentProfile
from accounts.serializers_Lite import StudentProfileLiteSerializer


class JobSerializer(serializers.ModelSerializer):
    posted_by = serializers.CharField(source='posted_by.username', read_only=True)

    class Meta:
        model = Job
        fields = [
            'id', 'title', 'company', 'location', 'description',
            'required_skills', 'min_salary', 'max_salary', 'due_date',
            'eligibility', 'posted_by', 'created_at', 'updated_at'
        ]
        read_only_fields = ['posted_by', 'created_at', 'updated_at']


class JobApplicationSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.username', read_only=True)
    job_title = serializers.CharField(source='job.title', read_only=True)
    company = serializers.CharField(source='job.company', read_only=True)
    student_user_id = serializers.IntegerField(source='student.user.id', read_only=True) 
    student_profile = serializers.SerializerMethodField()
    cv_url = serializers.SerializerMethodField(required=False)
    portfolio_url = serializers.SerializerMethodField(required=False)
    certificate_url = serializers.SerializerMethodField(required=False)
    class Meta:
        model = JobApplication
        fields = [
            'id', 'job', 'student', 'student_name','student_user_id', 'job_title', 'company',
             'student_profile', 'status', 'applied_at',
            'cv_url', 'portfolio_url', 'certificate_url'
        ]
        read_only_fields = [
            'applied_at', 'student', 'student_name', 'job_title',
            'company', 'student_profile'
        ]

    def get_student_profile(self, obj):
        profile = getattr(obj.student, 'profile', None)
        if profile:
            return StudentProfileLiteSerializer(profile, context=self.context).data
        return None

    def get_cv_url(self, obj):
        request = self.context.get('request')
        return request.build_absolute_uri(obj.cv_url.url) if obj.cv_url and request else None

    def get_portfolio_url(self, obj):
        request = self.context.get('request')
        return request.build_absolute_uri(obj.portfolio_url.url) if obj.portfolio_url and request else None

    def get_certificate_url(self, obj):
        request = self.context.get('request')
        return request.build_absolute_uri(obj.certificate_url.url) if obj.certificate_url and request else None
class NestedApplicationSerializerLite(serializers.ModelSerializer):
    job_title = serializers.CharField(source='job.title', read_only=True)
    company = serializers.CharField(source='job.company', read_only=True)

    class Meta:
        model = JobApplication
        fields = ['id', 'job_title', 'company', 'status', 'applied_at']
        read_only_fields = ['id', 'job_title', 'company', 'status', 'applied_at']

class NestedApplicationSerializer(serializers.ModelSerializer):
    job_title = serializers.CharField(source='job.title', read_only=True)
    company = serializers.CharField(source='job.company', read_only=True)
    student_profile = serializers.SerializerMethodField()

    class Meta:
        model = JobApplication
        fields = ['id', 'job_title', 'company', 'status', 'applied_at', 'student_profile']
        read_only_fields = ['id', 'job_title', 'company', 'status', 'applied_at', 'student_profile']

    def get_student_profile(self, obj):
        from accounts.serializers import StudentProfileSerializer

        try:
            return StudentProfileSerializer(obj.student.profile, context=self.context).data
        except StudentProfile.DoesNotExist:
            return None


class ApplicantDetailSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()  # full name from profile
    student_user_id = serializers.SerializerMethodField() 
    student_profile = serializers.SerializerMethodField()
    job_title = serializers.CharField(source='job.title', read_only=True)
    company = serializers.CharField(source='job.company', read_only=True)

    cv_url = serializers.SerializerMethodField()
    portfolio_url = serializers.SerializerMethodField()
    certificate_url = serializers.SerializerMethodField()
    def get_student_user_id(self, obj):
        return obj.student.id if obj.student else None

    class Meta:
        model = JobApplication
        fields = [
            'id','student_name', 'job_title', 'company', 'status',
            'student_profile', 'cv_url', 'portfolio_url', 'certificate_url',
            'student_user_id'
        ]
    def to_representation(self, instance):
        data = super().to_representation(instance)
        print("Resolved student_user_id:", instance.student.id if instance.student else "❌ Missing")
        return data
    def get_student_name(self, obj):
        # Safely get full_name from StudentProfile
        if hasattr(obj.student, 'profile') and obj.student.profile:
            return obj.student.profile.full_name
        return obj.student.username

    def get_student_profile(self, obj):
        profile = getattr(obj.student, 'profile', None)
        if profile:
            return StudentProfileLiteSerializer(profile, context=self.context).data
        return None
    
    def get_cv_url(self, obj):
        request = self.context.get('request')
        return request.build_absolute_uri(obj.cv_url.url) if obj.cv_url and request else None

    def get_portfolio_url(self, obj):
        request = self.context.get('request')
        return request.build_absolute_uri(obj.portfolio_url.url) if obj.portfolio_url and request else None

    def get_certificate_url(self, obj):
        request = self.context.get('request')
        return request.build_absolute_uri(obj.certificate_url.url) if obj.certificate_url and request else None
