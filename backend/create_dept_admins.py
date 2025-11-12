import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from users.models import User
from complaints.models import Department

print("="*60)
print("Creating Department Admins for All Departments")
print("="*60)

departments = Department.objects.all()
created_admins = []

for dept in departments:
    # Create username from department name
    username = dept.name.lower().replace(' ', '_') + '_admin'
    
    # Get or create the user
    user, created_new = User.objects.get_or_create(
        username=username,
        defaults={
            'role': 'dept_admin',
            'department': dept,
            'email': f'{username}@college.com',
            'first_name': dept.name,
            'last_name': 'Admin'
        }
    )
    
    # Set password and ensure correct role/department
    user.set_password('admin123')
    user.role = 'dept_admin'
    user.department = dept
    user.save()
    
    status = "✓ Created" if created_new else "✓ Updated"
    print(f"{status}: {username:30} → {dept.name}")
    created_admins.append(username)

print(f"\n{'='*60}")
print(f"Total Department Admins: {len(created_admins)}")
print(f"{'='*60}")
print("\n📝 LOGIN CREDENTIALS:")
print("   Username: <department_name>_admin")
print("   Password: admin123")
print("\nExample:")
print("   Username: hostel_management_admin")
print("   Password: admin123")
print("\n✨ These admins can:")
print("   - Manage their department's complaints")
print("   - Assign staff in their department")
print("   - Also use Staff Panel to resolve complaints themselves")
print("="*60)
