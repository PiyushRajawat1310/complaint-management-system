import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from users.models import User

print("="*80)
print("ALL USERS IN COMPLAINT MANAGEMENT SYSTEM")
print("="*80)

# Group users by role
super_admins = User.objects.filter(role='super_admin')
dept_admins = User.objects.filter(role='dept_admin').order_by('department__name')
staff = User.objects.filter(role='staff').order_by('department__name')
students = User.objects.filter(role='student')

print("\n👑 SUPER ADMIN (1)")
print("-" * 80)
print(f"{'Username':<35} {'Password':<15} {'Access'}")
print("-" * 80)
for user in super_admins:
    print(f"{user.username:<35} {'admin123':<15} ALL departments")

print("\n\n🏢 DEPARTMENT ADMINS (7)")
print("-" * 80)
print(f"{'Username':<35} {'Password':<15} {'Department'}")
print("-" * 80)
for user in dept_admins:
    dept = user.department.name if user.department else "No department"
    print(f"{user.username:<35} {'admin123':<15} {dept}")

print("\n\n👨‍💼 STAFF MEMBERS")
print("-" * 80)
print(f"{'Username':<35} {'Password':<15} {'Department'}")
print("-" * 80)
staff_count = staff.count()
if staff_count > 0:
    for user in staff:
        dept = user.department.name if user.department else "No department"
        print(f"{user.username:<35} {'staff123':<15} {dept}")
else:
    print("No staff members created yet")
print(f"\nTotal Staff: {staff_count}")

print("\n\n👨‍🎓 STUDENTS")
print("-" * 80)
print(f"{'Username':<35} {'Password':<15} {'Role'}")
print("-" * 80)
student_count = students.count()
if student_count > 0:
    for user in students:
        print(f"{user.username:<35} {'student123':<15} Student")
else:
    print("No students created yet")
print(f"\nTotal Students: {student_count}")

print("\n" + "="*80)
print(f"TOTAL USERS: {User.objects.count()}")
print("="*80)

print("\n📌 QUICK REFERENCE:")
print("   Super Admin password:  admin123")
print("   Dept Admin password:   admin123")
print("   Staff password:        staff123")
print("   Student password:      student123")
print("="*80)
