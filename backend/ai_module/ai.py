from rest_framework.views import APIView
from rest_framework.response import Response
import os
from joblib import load
from sklearn.feature_extraction.text import TfidfVectorizer

MODEL_DIR = os.path.join(os.path.dirname(__file__), "model")
VEC_PATH = os.path.join(MODEL_DIR, "category_vectorizer.joblib")
MODEL_PATH = os.path.join(MODEL_DIR, "category_model.joblib")

_vectorizer = None
_model = None

def load_model():
    global _vectorizer, _model
    if _vectorizer is None or _model is None:
        _vectorizer = load(VEC_PATH)
        _model = load(MODEL_PATH)
    return _vectorizer, _model

class PredictCategory(APIView):
    permission_classes = []
    def post(self, request):
        text = request.data.get("text","")
        if not text:
            return Response({"error":"text required"}, status=400)
        vec, m = load_model()
        x = vec.transform([text])
        label = m.predict(x)[0]
        # simple rule-based priority
        low = ["typo","small","request"]
        high_keywords = ["urgent","not working","fail","down","danger"]
        priority = "medium"
        tl = text.lower()
        if any(k in tl for k in high_keywords): priority = "high"
        return Response({"ai_category": label, "priority": priority})

