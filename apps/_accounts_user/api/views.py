# apps/_accounts_user/api/views.py

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import PermissionDenied
from rest_framework import generics, status, views
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from . import permissions
from . import serializers

User = get_user_model()


class UserListView(generics.ListAPIView):
    queryset = User.objects.all()
    serializer_class = serializers.UserSerializer
    permission_classes = [IsAuthenticated]
    ordering = ['-date_joined']


class UserCreateView(generics.CreateAPIView):
    """
    POST /api/users/create/
    - staff     → peut créer des marchands
    - marchand  → peut créer des vendeurs
    """
    queryset = User.objects.all()
    serializer_class = serializers.UserCreateSerializer

    def get_permissions(self):
        role = self.request.data.get("role")
        if role == "marchand":
            permission_classes = [IsAuthenticated, permissions.CanCreateMerchant]
        elif role == "vendeur":
            permission_classes = [IsAuthenticated, permissions.CanCreateSeller]
        else:
            permission_classes = [IsAuthenticated, permissions.IsSuperAdmin]
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        user = serializer.save()
        role = self.request.data.get("role")
        if role in ("marchand", "vendeur"):
            group, _ = Group.objects.get_or_create(name=role)
            user.groups.add(group)
        if role == "vendeur":
            user.created_by = self.request.user
            user.save()


class UserDetailView(generics.RetrieveAPIView):
    queryset = User.objects.all()
    serializer_class = serializers.UserSerializer
    permission_classes = [IsAuthenticated]


class UserUpdateView(generics.UpdateAPIView):
    """
    PUT / PATCH /api/users/<id>/
    - super-admin / superuser → tout
    - staff                   → marchands
    - marchand                → ses vendeurs
    - tout user connecté      → lui-même
    """
    queryset = User.objects.all()
    serializer_class = serializers.UserUpdateSerializer
    permission_classes = [IsAuthenticated, permissions.CanUpdateProfile]

    def update(self, request, *args, **kwargs):
        # Empêcher la mise à jour du mot de passe via cette route
        if 'photo' in request.data:
            return Response(
                {'photo': 'Utilisez le endpoint user-change-photo pour modifier la photo'},
                status=status.HTTP_400_BAD_REQUEST
            )
        if 'password' in request.data:
            return Response(
                {'password': 'Utilisez le endpoint user-change-password pour modifier le mot de passe'},
                status=status.HTTP_400_BAD_REQUEST
            )
        return super().update(request, *args, **kwargs)


class UserDeleteView(generics.DestroyAPIView):
    """
    DELETE /api/users/<id>/
    - super-admin / superuser → tout
    - marchand                → ses vendeurs
    """
    queryset = User.objects.all()
    serializer_class = serializers.UserSerializer
    permission_classes = [IsAuthenticated, permissions.CanDeleteUser]

    def destroy(self, request, *args, **kwargs):
        target = self.get_object()
        user = request.user

        # Vérification supplémentaire pour les vendeurs
        if target.groups.filter(name="vendeur").exists():
            if not (user.groups.filter(name='marchand').exists() and target.created_by == user):
                raise PermissionDenied("Ce vendeur ne vous appartient pas.")
        elif target.groups.filter(name="marchand").exists():
            if not user.is_staff:
                raise PermissionDenied("Vous n'avez pas la permission de supprimer ce marchand.")
        else:
            # Pour les autres utilisateurs, seul super-admin peut
            if not (user.is_superuser or user.groups.filter(name='super-admin').exists()):
                raise PermissionDenied("Vous n'avez pas la permission de supprimer cet utilisateur.")

        return super().destroy(request, *args, **kwargs)


class UserChangePhotoView(views.APIView):
    """
    POST /api/users/<id>/change/photo/
    - super-admin / superuser
    - l'utilisateur lui-même
    """
    permission_classes = [IsAuthenticated, permissions.IsOwner]
    serializer_class = serializers.UserChangePhotoSerializer

    def post(self, request, pk):
        try:
            target = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response(
                {"detail": "Utilisateur non trouvé"}, status=status.HTTP_404_NOT_FOUND
            )

        # Utilisation de la permission CanChangePassword
        permission = permissions.CanChangePassword()
        if not permission.has_object_permission(request, None, target):
            return Response(
                {"detail": "Permission refusée"}, status=status.HTTP_403_FORBIDDEN
            )
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        user.photo = serializer.validated_data['photo']
        user.save()

        return Response({
            'detail': 'Photo de profil mise à jour',
            'photo_url': user.photo.url if user.photo else None
        }, status=status.HTTP_200_OK)


class UserChangePasswordView(views.APIView):
    """
    POST /api/users/<id>/change/password/
    - super-admin / superuser
    - l'utilisateur lui-même
    """
    permission_classes = [IsAuthenticated, permissions.CanChangePassword]
    serializer_class = serializers.UserChangePasswordSerializer

    def post(self, request, pk):
        try:
            target = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response(
                {"detail": "Utilisateur non trouvé"}, status=status.HTTP_404_NOT_FOUND
            )

        # Utilisation de la permission CanChangePassword
        permission = permissions.CanChangePassword()
        if not permission.has_object_permission(request, None, target):
            return Response(
                {"detail": "Permission refusée"}, status=status.HTTP_403_FORBIDDEN
            )

        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        if serializer.validated_data["new_password"] != serializer.validated_data["new_password2"]:
            return Response(
                {"new_password2": "Les mots de passe ne correspondent pas"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        target.set_password(serializer.validated_data["new_password"])
        target.save()
        return Response(
            {"detail": "Mot de passe changé avec succès"}, status=status.HTTP_200_OK
        )
