# apps/_accounts_profile/urls.py
from django.urls import path, include

urlpatterns = [
    path('profile/', include('apps._accounts_profile.api.urls')),
]
