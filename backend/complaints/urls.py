from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ComplaintViewSet, DepartmentViewSet, ProgressUpdateListCreate, StaffListView

# Create a router and register our viewsets
router = DefaultRouter()
router.register(r"complaints", ComplaintViewSet, basename="complaints")
router.register(r"departments", DepartmentViewSet, basename="departments")

urlpatterns = [
    path("", include(router.urls)),
    path("complaints/<int:complaint_id>/updates/", ProgressUpdateListCreate.as_view(), name="complaint-updates"),
    path("staff/", StaffListView.as_view(), name="staff-list"),
]
