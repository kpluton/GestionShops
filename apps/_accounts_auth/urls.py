# apps/_accounts_auth/urls.py
from django.urls import path, include

urlpatterns = [
    path('auth/', include('apps._accounts_auth.api.urls')),
]
