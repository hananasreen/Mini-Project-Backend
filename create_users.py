import os, django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "placementportal.settings")
django.setup()

from django.contrib.auth.models import User
from accounts.models import StudentProfile

users = [
    {"username": "student1", "password": "1234", "is_staff": False},
    {"username": "student2", "password": "1234", "is_staff": False},
    {"username": "officer1", "password": "abcd", "is_staff": True},
]

for u in users:
    if not User.objects.filter(username=u["username"]).exists():
        user = User.objects.create_user(username=u["username"], password=u["password"], is_staff=u["is_staff"])
        if not u["is_staff"]:
            StudentProfile.objects.create(user=user, roll_number=u["roll_number"])
        print(f"Created {u['username']}")
    else:
        print(f"User {u['username']} already exists")
