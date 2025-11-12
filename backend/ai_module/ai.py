from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
import os
from joblib import load
from sklearn.feature_extraction.text import TfidfVectorizer
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

from complaints.models import Complaint

MODEL_DIR = os.path.join(os.path.dirname(__file__), "model")
VEC_PATH = os.path.join(MODEL_DIR, "category_vectorizer.joblib")
MODEL_PATH = os.path.join(MODEL_DIR, "category_model.joblib")

_vectorizer = None
_model = None
_load_error = None

_sentiment = SentimentIntensityAnalyzer()

def load_model():
    global _vectorizer, _model, _load_error
    if _vectorizer is None or _model is None:
        try:
            _vectorizer = load(VEC_PATH)
            _model = load(MODEL_PATH)
            _load_error = None
        except Exception as e:
            _vectorizer = None
            _model = None
            _load_error = str(e)
    return _vectorizer, _model, _load_error


def simple_priority(text: str) -> str:
    high_keywords = ["urgent", "not working", "fail", "down", "danger", "immediately", "asap"]
    return "high" if any(k in text.lower() for k in high_keywords) else "medium"


def find_similar(text: str, top_k: int = 3):
    # Use TF-IDF over resolved complaints' descriptions
    qs = Complaint.objects.filter(status="resolved").exclude(description="").values_list("id", "description")
    data = list(qs)
    if not data:
        return []
    ids, docs = zip(*data)
    vec = TfidfVectorizer(max_features=5000)
    X = vec.fit_transform(docs)
    q = vec.transform([text])
    scores = (X @ q.T).toarray().ravel()
    ranked = sorted(zip(ids, scores), key=lambda x: x[1], reverse=True)[:top_k]
    return [int(i) for i, s in ranked if s > 0]


class PredictCategory(APIView):
    # Keep as AllowAny for backwards compatibility
    permission_classes = []

    def post(self, request):
        text = request.data.get("text", "").strip()
        if not text:
            return Response({"error": "text required"}, status=status.HTTP_400_BAD_REQUEST)

        vec, model, load_err = load_model()
        if load_err or vec is None or model is None:
            return Response(
                {"error": "model_unavailable", "detail": load_err or "Model files not found"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        try:
            x = vec.transform([text])
            label = model.predict(x)[0]
        except Exception as e:
            return Response({"error": "inference_failed", "detail": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response({"ai_category": label, "priority": simple_priority(text), "similar": find_similar(text)})


class ClassifyView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        text = request.data.get("text", "").strip()
        if not text:
            return Response({"error": "text required"}, status=status.HTTP_400_BAD_REQUEST)
        vec, model, load_err = load_model()
        if load_err or vec is None or model is None:
            return Response({"error": "model_unavailable", "detail": load_err or "Model files not found"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        x = vec.transform([text])
        label = model.predict(x)[0]
        return Response({"category": label, "priority": simple_priority(text), "similar": find_similar(text)})


class SentimentView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        text = request.data.get("text", "").strip()
        if not text:
            return Response({"error": "text required"}, status=status.HTTP_400_BAD_REQUEST)
        scores = _sentiment.polarity_scores(text)
        label = "positive" if scores["compound"] >= 0.05 else ("negative" if scores["compound"] <= -0.05 else "neutral")
        return Response({"sentiment": label, "scores": scores})


class ChatbotView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        msg = (request.data.get("message") or "").strip().lower()
        if not msg:
            return Response({"reply": "Hi! You can ask me to 'file complaint', 'check status <id>', or 'help'."})

        if msg.startswith("check status"):
            parts = msg.split()
            cid = next((p for p in parts if p.isdigit()), None)
            if not cid:
                return Response({"reply": "Please provide a complaint ID, e.g., 'check status 12'."})
            try:
                c = Complaint.objects.get(pk=int(cid))
                user = request.user
                if user.role in ("admin", "staff") or c.student_id == user.id:
                    return Response({"reply": f"Complaint #{c.id} is {c.status} with priority {c.priority}."})
                return Response({"reply": "You don't have access to this complaint."})
            except Complaint.DoesNotExist:
                return Response({"reply": "I couldn't find that complaint id."})

        if "file" in msg and "complaint" in msg:
            return Response({"reply": "Go to 'Submit Complaint' page. Provide a title, description, and optional attachment. I'll auto-categorize it for you."})

        return Response({"reply": "Sorry, I didn't understand. Try: 'check status 10', or say 'file complaint'."})
