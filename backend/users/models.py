# Create your models here.
from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = (
        ("student", "Student"),
        ("staff", "Staff"),
        ("dept_admin", "Department Admin"),
        ("super_admin", "Super Admin"),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="student")
    department = models.ForeignKey(
        'complaints.Department',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users',
        help_text="Department this user belongs to (for staff and dept_admin)"
    )

    def __str__(self):
        dept_name = f" - {self.department.name}" if self.department else ""
        return f"{self.username} ({self.role}){dept_name}"
    
    def is_admin(self):
        """Check if user is any type of admin"""
        return self.role in ('dept_admin', 'super_admin')
    
    def can_manage_complaint(self, complaint):
        """Check if user can manage a specific complaint"""
        if self.role == 'super_admin':
            return True
        if self.role == 'dept_admin':
            return complaint.department == self.department
        if self.role == 'staff':
            return complaint.staff == self
        return False

