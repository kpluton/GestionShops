# apps/_accounts_auth/api/urls.py

from django.urls import path
from . import views

app_name = '_accounts_auth'

urlpatterns = [
    # _accounts_auth management endpoints
    path('token/refresh/', views.TokenRefreshView.as_view(), name='token-refresh'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
    path('register/', views.RegisterView.as_view(), name='register'),
]
