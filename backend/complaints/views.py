from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404

from .models import Complaint, Category, Department, ProgressUpdate
from .serializers import ComplaintSerializer, DepartmentSerializer, ProgressUpdateSerializer
from users.models import User  # ✅ Correct import for User model

from ai_module.ai import load_model, simple_priority

# ----- Custom Permissions -----
class IsStudent(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "student"


class IsAdminOrStaff(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in ("dept_admin", "super_admin", "staff")


# ----- Main ViewSet -----
class ComplaintViewSet(viewsets.ModelViewSet):
    serializer_class = ComplaintSerializer

    def get_queryset(self):
        qs = Complaint.objects.all().order_by("-created_at")
        user = self.request.user
        
        if not user.is_authenticated:
            return qs.none()
        
        # Students see only their own complaints
        if user.role == "student":
            return qs.filter(student=user)
        
        # Department admins see only their department's complaints
        if user.role == "dept_admin" and user.department:
            return qs.filter(department=user.department)
        
        # Super admins see everything
        if user.role == "super_admin":
            return qs
        
        # Staff see complaints assigned to them
        if user.role == "staff":
            return qs.filter(staff=user)
        
        return qs

    def get_permissions(self):
        # who can do what
        if self.action == "create":
            return [permissions.IsAuthenticated(), IsStudent()]
        elif self.action in ["list", "retrieve"]:
            return [permissions.IsAuthenticated()]
        elif self.action == "destroy":  # delete - allow students to delete their own
            return [permissions.IsAuthenticated()]
        else:  # update/partial_update - only admin/staff
            return [permissions.IsAuthenticated(), IsAdminOrStaff()]

    def perform_create(self, serializer):
        # auto-assign student and AI-derived fields
        description = serializer.validated_data.get("description", "")
        vec, model, load_err = load_model()
        label = None
        if not load_err and vec is not None and model is not None and description:
            x = vec.transform([description])
            try:
                label = model.predict(x)[0]
            except Exception:
                label = None
        priority = simple_priority(description)
        serializer.save(student=self.request.user, ai_category=label, priority=priority)

    def perform_destroy(self, instance):
        """
        Override destroy to check if student can delete their own complaint.
        """
        user = self.request.user
        # Students can only delete their own complaints
        if user.role == "student" and instance.student_id != user.id:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You can only delete your own complaints.")
        # Admin/staff can delete any complaint
        instance.delete()

    def partial_update(self, request, *args, **kwargs):
        """
        Allow admin/staff to update fields like status or staff assignment.
        """
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data, status=status.HTTP_200_OK)


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all().order_by("name")
    serializer_class = DepartmentSerializer

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated(), IsAdminOrStaff()]


class StaffListView(APIView):
    """Get list of staff members, optionally filtered by department"""
    permission_classes = [permissions.IsAuthenticated, IsAdminOrStaff]
    
    def get(self, request):
        from users.models import User
        user = request.user
        
        # Get department filter from query params or user's department
        dept_id = request.query_params.get('department')
        
        if dept_id:
            # Filter by specific department
            staff = User.objects.filter(role='staff', department_id=dept_id)
        elif user.role == 'dept_admin' and user.department:
            # Dept admin sees only their department's staff
            staff = User.objects.filter(role='staff', department=user.department)
        else:
            # Super admin sees all staff
            staff = User.objects.filter(role='staff')
        
        staff_data = [
            {
                'id': s.id,
                'username': s.username,
                'full_name': s.get_full_name() or s.username,
                'department': s.department.name if s.department else None,
                'department_id': s.department.id if s.department else None
            }
            for s in staff.select_related('department')
        ]
        
        return Response(staff_data)


class ProgressUpdateListCreate(APIView):
    def get(self, request, complaint_id: int):
        complaint = get_object_or_404(Complaint, pk=complaint_id)
        # allow student owner or staff/admin
        user = request.user
        if not user.is_authenticated:
            return Response({"detail": "Authentication required"}, status=status.HTTP_401_UNAUTHORIZED)
        if not (user.role in ("admin", "staff") or complaint.student_id == user.id):
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
        ser = ProgressUpdateSerializer(complaint.updates.all(), many=True)
        return Response(ser.data)

    def post(self, request, complaint_id: int):
        complaint = get_object_or_404(Complaint, pk=complaint_id)
        user = request.user
        if not user.is_authenticated:
            return Response({"detail": "Authentication required"}, status=status.HTTP_401_UNAUTHORIZED)
        if not (user.role in ("admin", "staff") or complaint.student_id == user.id):
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
        data = request.data.copy()
        data["complaint"] = complaint.id
        ser = ProgressUpdateSerializer(data=data)
        ser.is_valid(raise_exception=True)
        ser.save(author=user)
        return Response(ser.data, status=status.HTTP_201_CREATED)
