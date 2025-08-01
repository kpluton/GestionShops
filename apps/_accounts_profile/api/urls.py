# apps/_accounts_profile/api/urls.py

from django.urls import path
from . import views

app_name = '_accounts_profile'

urlpatterns = [
    # _accounts_profile management endpoints
    path('', views.ProfileDetailView.as_view(), name='profile-detail'),
    path('update/', views.ProfileUpdateView.as_view(), name='profile-update-detail'),
    path('update/avatar/', views.ProfileAvatarView.as_view(), name='profile-update-avatar'),
    path('update/password/', views.ProfileChangePasswordView.as_view(), name='profile-update-password'),
]
