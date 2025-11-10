from django.urls import path
from .views import PredictCategory

urlpatterns = [path("predict/", PredictCategory.as_view(), name="ai-predict")]

