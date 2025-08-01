# apps/_accounts_profile/api/views.py

from django.contrib.auth import get_user_model
from rest_framework import generics, status, views
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from . import serializers
from . import permissions

User = get_user_model()


class ProfileDetailView(generics.RetrieveAPIView):
    serializer_class = serializers.ProfileSerializer
    permission_classes = [IsAuthenticated, permissions.IsSelf]

    def get_object(self):
        return self.request.user


class ProfileUpdateView(generics.UpdateAPIView):
    serializer_class = serializers.ProfileUpdateSerializer
    permission_classes = [IsAuthenticated, permissions.IsSelf]

    def get_object(self):
        return self.request.user

    def update(self, request, *args, **kwargs):
        if 'photo' in request.data:
            return Response(
                {'photo': 'Utilisez le endpoint profile-change-photo pour modifier la photo'},
                status=status.HTTP_400_BAD_REQUEST
            )
        if 'password' in request.data:
            return Response(
                {'password': 'Utilisez le endpoint profile-change-password pour modifier le mot de passe'},
                status=status.HTTP_400_BAD_REQUEST
            )
        # La méthode `update` de la classe parente est appelée pour effectuer
        # la mise à jour et la sérialisation de l'objet.
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        # C'est ici que vous personnalisez la réponse.
        # Vous pouvez retourner un message personnalisé ou inclure des données supplémentaires.
        return Response({
            "message": "Votre profil a été mis à jour avec succès.",
            "data": serializer.data  # Optionnel : inclure les données mises à jour
        }, status=status.HTTP_200_OK)

    def perform_update(self, serializer):
        serializer.save()


class ProfileAvatarView(views.APIView):
    permission_classes = [IsAuthenticated, permissions.IsSelf]
    parser_classes = [MultiPartParser, FormParser]
    serializer_class = serializers.ProfileAvatarSerializer  # Ajout pour DRF Spectacular

    def post(self, request):
        serializer = serializers.ProfileAvatarSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        user.photo = serializer.validated_data['photo']
        user.save()

        return Response({
            'detail': 'Photo de profil mise à jour',
            'photo_url': user.photo.url if user.photo else None
        }, status=status.HTTP_200_OK)


class ProfileChangePasswordView(views.APIView):
    permission_classes = [IsAuthenticated, permissions.IsSelf]
    serializer_class = serializers.ProfileChangePasswordSerializer  # Ajout pour DRF Spectacular

    def post(self, request):
        user = request.user
        serializer = serializers.ProfileChangePasswordSerializer(data=request.data)

        if serializer.is_valid():
            if not user.check_password(serializer.validated_data['old_password']):
                return Response(
                    {"old_password": ["Mot de passe incorrect"]},
                    status=status.HTTP_400_BAD_REQUEST
                )

            user.set_password(serializer.validated_data['new_password'])
            user.save()
            return Response({
                'detail': "Mot de passe changé avec succès"
            }, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


