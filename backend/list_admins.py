import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from users.models import User

print("="*50)
print("ADMINS IN SYSTEM")
print("="*50)

super_admins = User.objects.filter(role='super_admin')
dept_admins = User.objects.filter(role='dept_admin')

print(f"\n1. SUPER ADMINS: {super_admins.count()}")
for u in super_admins:
    print(f"   - {u.username}")

print(f"\n2. DEPARTMENT ADMINS: {dept_admins.count()}")
for u in dept_admins:
    dept_name = u.department.name if u.department else "No department"
    print(f"   - {u.username} ({dept_name})")

print(f"\nTOTAL ADMINS: {super_admins.count() + dept_admins.count()}")
print("="*50)
