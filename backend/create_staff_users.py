import os
import sys
import django

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from users.models import User
from complaints.models import Department

def create_staff_users():
    """Create staff users for each department"""
    
    departments = Department.objects.all()
    
    staff_created = []
    
    for dept in departments:
        # Create staff username based on department name
        # e.g., "Academic Department" -> "academic_staff"
        dept_slug = dept.name.lower().replace(" ", "_").replace("/", "_")
        staff_username = f"{dept_slug}_staff"
        
        # Check if staff already exists
        if User.objects.filter(username=staff_username).exists():
            print(f"✓ Staff user '{staff_username}' already exists")
            continue
        
        # Create staff user
        staff = User.objects.create_user(
            username=staff_username,
            password="staff123",
            email=f"{staff_username}@college.edu",
            role="staff",
            department=dept
        )
        
        staff_created.append(staff_username)
        print(f"✓ Created staff user: {staff_username} (password: staff123) - Department: {dept.name}")
    
    if staff_created:
        print(f"\n✅ Created {len(staff_created)} new staff users!")
    else:
        print("\n✅ All staff users already exist!")
    
    # Print summary
    print("\n" + "="*60)
    print("STAFF USER CREDENTIALS SUMMARY")
    print("="*60)
    all_staff = User.objects.filter(role='staff').select_related('department')
    for staff in all_staff:
        dept_name = staff.department.name if staff.department else "No Department"
        print(f"Username: {staff.username:30} | Password: staff123 | Dept: {dept_name}")
    print("="*60)

if __name__ == "__main__":
    create_staff_users()
