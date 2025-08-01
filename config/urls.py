# config/urls.py

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

# API Documentation
SWAGGER_URLS = [
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
]

# Admin
WEB_URLS = [
    path('admin/', admin.site.urls),
    path('', SpectacularSwaggerView.as_view(url_name='schema')),
]

# API URLs
API_URLS = [
    path('api/v1/users/', include('apps._accounts_user.api.urls')),
    path('api/v1/', include('apps._accounts_auth.urls')),
    path('api/v1/', include('apps._accounts_profile.urls')),
]

urlpatterns = SWAGGER_URLS + WEB_URLS + API_URLS

# Media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
