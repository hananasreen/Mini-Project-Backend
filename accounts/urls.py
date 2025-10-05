# accounts/urls.py
from django.urls import path
from .views import login_view, register_view, profile_view,update_profile
from .views import get_student_profile
from .officer_views import OfficerViewStudentProfile
urlpatterns = [
    path("login/", login_view, name="api-login"),
    path("register/", register_view, name="api-register"),
    path("profile/", profile_view, name="api-profile"),
    path("profile/update/", update_profile, name="api-profile-update"),
    path("student/<int:student_id>/", get_student_profile, name="get_student-profile"),
    path(
        'officer/student/<int:student_id>/',
        OfficerViewStudentProfile.as_view(),
        name='officer-view-student'
    ),
]

