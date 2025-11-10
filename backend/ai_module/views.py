from django.shortcuts import render

# Create your views here

from rest_framework.views import APIView
from rest_framework.response import Response

class PredictCategory(APIView):
    def post(self, request):
        # Grab the text from the request body
        text = request.data.get("text", "")

        # TODO: Replace this with real AI logic later
        dummy_prediction = "General Complaint" if text else "Unknown"

        return Response({
            "input_text": text,
            "predicted_category": dummy_prediction
        })

