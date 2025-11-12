from datetime import timedelta, date
from django.db.models import Count
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions

from complaints.models import Complaint, Category, Department

class SummaryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        total = Complaint.objects.count()
        by_status = Complaint.objects.values("status").annotate(count=Count("id"))
        by_category = Complaint.objects.values("ai_category").annotate(count=Count("id")).order_by("-count")[:10]
        by_department = Complaint.objects.values("department__name").annotate(count=Count("id")).order_by("-count")[:10]
        resolved = Complaint.objects.filter(status="resolved").count()
        resolution_rate = (resolved / total) * 100 if total else 0
        return Response({
            "total": total,
            "resolved": resolved,
            "resolution_rate": round(resolution_rate, 2),
            "by_status": list(by_status),
            "by_category": list(by_category),
            "by_department": list(by_department),
        })

class TrendsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        days = int(request.query_params.get("days", 30))
        start = timezone.now().date() - timedelta(days=days-1)
        qs = (Complaint.objects.filter(created_at__date__gte=start)
              .extra(select={"day": "date(created_at)"})
              .values("day")
              .annotate(count=Count("id"))
              .order_by("day"))
        return Response({"trend": list(qs)})

class TopCategoriesView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def get(self, request):
        qs = Complaint.objects.values("ai_category").annotate(count=Count("id")).order_by("-count")[:5]
        return Response({"top_categories": list(qs)})
