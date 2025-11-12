import os, sys, django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from users.models import User
from complaints.models import Department

dept = Department.objects.get(name='Disciplinary Committee')
staff = User.objects.filter(role='staff', department=dept)

print(f"Disciplinary Committee Dept ID: {dept.id}")
print(f"Staff count: {staff.count()}")
for s in staff:
    print(f"  - {s.username} (ID: {s.id})")
