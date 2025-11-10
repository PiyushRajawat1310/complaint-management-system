from rest_framework import viewsets, permissions, status
from rest_framework.response import Response

from .models import Complaint, Category
from .serializers import ComplaintSerializer
from users.models import User  # ✅ Correct import for User model


# ----- Custom Permissions -----
class IsStudent(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "student"


class IsAdminOrStaff(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in ("admin", "staff")


# ----- Main ViewSet -----
class ComplaintViewSet(viewsets.ModelViewSet):
    queryset = Complaint.objects.all().order_by("-created_at")
    serializer_class = ComplaintSerializer

    def get_permissions(self):
        # who can do what
        if self.action == "create":
            return [permissions.IsAuthenticated(), IsStudent()]
        elif self.action in ["list", "retrieve"]:
            return [permissions.IsAuthenticated()]
        else:  # update/partial_update/delete
            return [permissions.IsAuthenticated(), IsAdminOrStaff()]

    def perform_create(self, serializer):
        # automatically assign logged-in student as complaint owner
        serializer.save(student=self.request.user)

    def partial_update(self, request, *args, **kwargs):
        """
        Allow admin/staff to update fields like status or staff assignment.
        """
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data, status=status.HTTP_200_OK)

