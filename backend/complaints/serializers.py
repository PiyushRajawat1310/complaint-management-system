from rest_framework import serializers
from .models import Complaint, Category
from users.models import User  # import User from users app

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = "__all__"

class ComplaintSerializer(serializers.ModelSerializer):
    student = serializers.ReadOnlyField(source="student.username")
    staff = serializers.SlugRelatedField(
        slug_field="username",
        queryset=User.objects.all(),
        allow_null=True,
        required=False
    )

    class Meta:
        model = Complaint
        fields = "__all__"
        read_only_fields = (
            "ai_category",
            "priority",
            "student",
            "created_at",
            "updated_at",
        )

