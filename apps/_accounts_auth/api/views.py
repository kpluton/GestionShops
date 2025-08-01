# apps/_accounts_auth/api/views.py

from django.contrib.auth import get_user_model, authenticate, logout
from django.contrib.auth.models import Group
from django.core.exceptions import PermissionDenied
from rest_framework import generics, status, views
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView as BaseTokenRefreshView

from apps._accounts_auth.api.serializers import RegisterSerializer, LoginSerializer

User = get_user_model()


class TokenRefreshView(BaseTokenRefreshView):
    serializer_class = TokenRefreshSerializer


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


class LoginView(views.APIView):
    permission_classes = [AllowAny]
    serializer_class = LoginSerializer  # Ajout pour DRF Spectacular

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        compte = serializer.validated_data['compte']
        password = serializer.validated_data['password']

        user = authenticate(request, username=compte, password=password)

        if user is not None:
            refresh = RefreshToken.for_user(user)
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': {
                    'id': user.id,
                    'compte': user.compte,
                    'email': user.email,
                    'phone': user.phone
                }
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'detail': 'Identifiants invalides'
            }, status=status.HTTP_401_UNAUTHORIZED)


class SessionLogoutView(views.APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        logout(request)  # 'rest_framework.authentication.SessionAuthentication',
        return Response({'detail': 'Déconnexion réussie'}, status=status.HTTP_200_OK)


class LogoutView(views.APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = None  # Pas de serializer pour cette vue

    def post(self, request, format=None):
        try:
            refresh_token = request.data.get('refresh')
            if hasattr(request.user, 'auth_token'):
                request.user.auth_token.delete()
                return Response(status=status.HTTP_200_OK)
            return Response({
                'detail': 'Déconnexion réussie'
            }, status=status.HTTP_200_OK)
        except Exception as e:
            # En cas d'erreur, on considère quand même la déconnexion comme réussie
            # car le token peut être expiré ou invalide
            logout(request)
            return Response({
                'detail': 'Déconnexion réussie'
            }, status=status.HTTP_200_OK)
