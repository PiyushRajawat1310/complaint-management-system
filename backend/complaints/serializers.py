from rest_framework import serializers
from .models import Complaint, Category, Department, ProgressUpdate
from users.models import User  # import User from users app

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = "__all__"

class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = "__all__"

class ComplaintSerializer(serializers.ModelSerializer):
    student = serializers.ReadOnlyField(source="student.username")
    staff = serializers.SlugRelatedField(
        slug_field="username",
        queryset=User.objects.all(),
        allow_null=True,
        required=False,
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

    def validate(self, attrs):
        staff_user = attrs.get("staff")
        if staff_user and staff_user.role not in ("staff", "dept_admin", "super_admin"):
            raise serializers.ValidationError({"staff": "Assigned user must have staff or admin role."})
        return attrs

class ProgressUpdateSerializer(serializers.ModelSerializer):
    author = serializers.ReadOnlyField(source="author.username")
    class Meta:
        model = ProgressUpdate
        fields = "__all__"
        read_only_fields = ("author", "created_at")
