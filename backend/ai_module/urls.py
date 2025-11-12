from django.urls import path
from .ai import PredictCategory, ClassifyView, SentimentView, ChatbotView

urlpatterns = [
    path("predict/", PredictCategory.as_view(), name="ai-predict"),    # legacy
    path("classify/", ClassifyView.as_view(), name="ai-classify"),
    path("sentiment/", SentimentView.as_view(), name="ai-sentiment"),
    path("chatbot/", ChatbotView.as_view(), name="ai-chatbot"),
]
