from django.urls import path
from .views import SummaryView, TrendsView, TopCategoriesView

urlpatterns = [
    path("summary/", SummaryView.as_view(), name="reports-summary"),
    path("trends/", TrendsView.as_view(), name="reports-trends"),
    path("top-categories/", TopCategoriesView.as_view(), name="reports-top-categories"),
]
