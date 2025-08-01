# apps/_accounts_profile/api/permissions.py

from rest_framework.permissions import BasePermission, SAFE_METHODS
from django.contrib.auth import get_user_model

User = get_user_model()


class IsSelf(BasePermission):
    """L’utilisateur peut agir sur lui-même."""
    def has_object_permission(self, request, view, obj):
        return request.user == obj
