# apps/_accounts_auth/api/permissions.py

from rest_framework.permissions import BasePermission, SAFE_METHODS
from django.contrib.auth import get_user_model

User = get_user_model()



