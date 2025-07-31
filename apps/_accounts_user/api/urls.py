# apps/_accounts_user/api/urls.py

from django.urls import path
from . import views

app_name = 'accounts_user'

urlpatterns = [
    # User management endpoints
    path('', views.UserListView.as_view(), name='user-list'),
    path('create/', views.UserCreateView.as_view(), name='user-create'),
    path('<int:pk>/', views.UserDetailView.as_view(), name='user-detail'),
    path('<int:pk>/update/', views.UserUpdateView.as_view(), name='user-update'),
    path('<int:pk>/delete/', views.UserDeleteView.as_view(), name='user-destroy'),
    path('<int:pk>/change-password/', views.UserChangePasswordView.as_view(), name='user-change-password'),
    path('<int:pk>/change-photo/', views.UserChangePhotoView.as_view(), name='user-change-photo'),
]
