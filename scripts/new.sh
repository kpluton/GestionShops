#!/bin/bash
set -e  # Arrêter le script en cas d'erreur

# Définir une valeur par défaut pour PROJECT_DIR
#DEFAULT_PROJECT_DIR="django_drf_app"
PROJECT_DIR="."
DEFAULT_APP_NAME="essai"
APPS_DIR="apps"
PYTHON_VERSION="3.13.3"
VENV_PATH="$HOME/PROJECTS/VENVs/venv"

# === Configuration ===

# Demander à l'utilisateur d'entrer le nom du répertoire du projet
#read -p "Entrez le nom du répertoire du projet [$DEFAULT_PROJECT_DIR] : " USER_INPUT_PROJECT_DIR
#if [ -n "$USER_INPUT_PROJECT_DIR" ]; then
#    PROJECT_DIR="$USER_INPUT_PROJECT_DIR"
#else
#    PROJECT_DIR="$DEFAULT_PROJECT_DIR"
#fi

read -p "Entrez le nom de l'application [$DEFAULT_APP_NAME] : " USER_INPUT_APP_NAME
if [ -n "$USER_INPUT_APP_NAME" ]; then
    APP_NAME="$USER_INPUT_APP_NAME"
else
    APP_NAME="$DEFAULT_APP_NAME"
fi

DEFAULT_TEST_MODEL_BASENAME=$APP_NAME
read -p "Définir le models de base sans vide [$DEFAULT_TEST_MODEL_BASENAME] : " USER_INPUT_TEST_MODEL_BASENAME
if [ -n "$USER_INPUT_TEST_MODEL_BASENAME" ]; then
    TEST_MODEL_BASENAME="$USER_INPUT_TEST_MODEL_BASENAME"
else
    TEST_MODEL_BASENAME="$DEFAULT_TEST_MODEL_BASENAME"
fi

# Convertir le contenu de PROJECT_DIR en minuscules
APP_NAME_MINISCULE="${APP_NAME,,}"
TEST_MODEL_BASENAME_MINISCULE="${TEST_MODEL_BASENAME,,}"

echo "🚀 Création de l'APP '$APP_NAME' dans le projet"
echo "✅ Assurez-vous que Python $PYTHON_VERSION et pip sont bien installés."

# --- 1. Création du répertoire du projet ---
# mkdir -p "$PROJECT_DIR"
# cd "$PROJECT_DIR"

# --- 2. Activation de l'environnement virtuel ---
echo " "
echo " "
echo "*****************************************************************************************************************"
echo " "
echo "🔄 Activation de l'environnement virtuel depuis $VENV_PATH..."
source "$VENV_PATH/bin/activate"

# --- 3. Installation des dépendances dans l'environnement virtuel ---
echo " "
echo "*****************************************************************************************************************"
echo " "
echo " "

# --- 4. Création du projet Django ---
echo " "
echo " "
echo "📦 Création de l'application '$APP_NAME'..."
django-admin startapp $APP_NAME
mv $APP_NAME apps/
rm apps/$APP_NAME/tests.py
mkdir -p apps/$APP_NAME/api apps/$APP_NAME/tests apps/$APP_NAME/management/commands
touch apps/$APP_NAME/urls.py apps/$APP_NAME/api/__init__.py apps/$APP_NAME/tests/factories.py

touch apps/$APP_NAME/tests/test_"$TEST_MODEL_BASENAME_MINISCULE"_models.py
touch apps/$APP_NAME/tests/test_"$TEST_MODEL_BASENAME_MINISCULE"_serializers.py
touch apps/$APP_NAME/tests/test_"$TEST_MODEL_BASENAME_MINISCULE"_permissions.py
touch apps/$APP_NAME/tests/test_"$TEST_MODEL_BASENAME_MINISCULE"_views.py

# --- 5. Création des fichiers du projet ---
echo " "
echo " "
echo "📄 Création des fichiers..."

# -- apps/$APP_NAME/models.py --
cat <<EOF > apps/$APP_NAME/models.py
# apps/$APP_NAME/models.py

from django.db import models
from django.contrib.auth.models import PermissionsMixin
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.core.validators import RegexValidator


EOF
[[ $? -ne 0 ]] && error_exit "Échec de la création de apps/$APP_NAME/models.py."

# -- apps/$APP_NAME/admin.py --
cat <<EOF > apps/$APP_NAME/admin.py
# apps/$APP_NAME/admin.py

from django import forms
from django.contrib import admin
from django.contrib.admin.widgets import FilteredSelectMultiple
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _

User = get_user_model()



EOF
[[ $? -ne 0 ]] && error_exit "Échec de la création de apps/$APP_NAME/admin.py."

# -- apps/$APP_NAME/apps.py --
cat <<EOF > apps/$APP_NAME/apps.py
# apps/$APP_NAME/apps.py

from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class AccountsUserConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.$APP_NAME'
    verbose_name = _('Gestion des $APP_NAME')
EOF
[[ $? -ne 0 ]] && error_exit "Échec de la création de apps/$APP_NAME/apps.py."

# -- apps/$APP_NAME/management/commands/create_roles.py --
cat <<EOF > apps/$APP_NAME/management/commands/create_$APP_NAME_MINISCULE.py
# apps/$APP_NAME/management/commands/create_$APP_NAME_MINISCULE.py


EOF
[[ $? -ne 0 ]] && error_exit "Échec de la création de apps/$APP_NAME/management/commands/create_$APP_NAME_MINISCULE.py."

# -- apps/$APP_NAME/api/urls.py --
cat <<EOF > apps/$APP_NAME/api/urls.py
# apps/$APP_NAME/api/urls.py

from django.urls import path
from . import views

app_name = '$APP_NAME_MINISCULE'

urlpatterns = [
    # $APP_NAME management endpoints
    # path('', views.UserListView.as_view(), name='$APP_NAME_MINISCULE-list'),
    # path('create/', views.UserCreateView.as_view(), name='$APP_NAME_MINISCULE-create'),
    # path('<int:pk>/', views.UserDetailView.as_view(), name='$APP_NAME_MINISCULE-detail'),
    # path('<int:pk>/update/', views.UserUpdateView.as_view(), name='$APP_NAME_MINISCULE-update'),
    # path('<int:pk>/delete/', views.UserDeleteView.as_view(), name='$APP_NAME_MINISCULE-destroy'),
]
EOF
[[ $? -ne 0 ]] && error_exit "Échec de la création de apps/$APP_NAME/api/urls.py."

# -- apps/$APP_NAME/api/serializers.py --
cat <<EOF > apps/$APP_NAME/api/serializers.py
# apps/$APP_NAME/api/serializers.py

from rest_framework import serializers
from apps.$APP_NAME.models import User


EOF
[[ $? -ne 0 ]] && error_exit "Échec de la création de apps/$APP_NAME/api/serializers.py."

# -- apps/$APP_NAME/api/permissions.py --
cat <<EOF > apps/$APP_NAME/api/permissions.py
# apps/$APP_NAME/api/permissions.py

from rest_framework.permissions import BasePermission, SAFE_METHODS
from django.contrib.auth import get_user_model

User = get_user_model()



EOF
[[ $? -ne 0 ]] && error_exit "Échec de la création de apps/$APP_NAME/api/permissions.py."

# -- apps/$APP_NAME/api/views.py --
cat <<EOF > apps/$APP_NAME/api/views.py
# apps/$APP_NAME/api/views.py

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import PermissionDenied
from rest_framework import generics, status, views
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

User = get_user_model()


#class UserListView(generics.ListAPIView):
#    queryset = User.objects.all()
#    serializer_class = UserSerializer
#    permission_classes = [IsAuthenticated]
#    ordering = ['-date_joined']
#
#
#class UserCreateView(generics.CreateAPIView):
#    """
#    POST /api/users/create/
#    - staff     → peut créer des marchands
#    - marchand  → peut créer des vendeurs
#    """
#    queryset = User.objects.all()
#    serializer_class = UserCreateSerializer
#
#    def get_permissions(self):
#        role = self.request.data.get("role")
#        if role == "marchand":
#            permission_classes = [IsAuthenticated, CanCreateMerchant]
#        elif role == "vendeur":
#            permission_classes = [IsAuthenticated, CanCreateSeller]
#        else:
#            permission_classes = [IsAuthenticated, IsSuperAdmin]
#        return [permission() for permission in permission_classes]
#
#    def perform_create(self, serializer):
#        user = serializer.save()
#        role = self.request.data.get("role")
#        if role in ("marchand", "vendeur"):
#            group, _ = Group.objects.get_or_create(name=role)
#            user.groups.add(group)
#        if role == "vendeur":
#            user.created_by = self.request.user
#            user.save()
#
#
#class UserDetailView(generics.RetrieveAPIView):
#    queryset = User.objects.all()
#    serializer_class = UserSerializer
#    permission_classes = [IsAuthenticated]
#
#
#class UserUpdateView(generics.UpdateAPIView):
#    """
#    PUT / PATCH /api/users/<id>/
#    - super-admin / superuser → tout
#    - staff                   → marchands
#    - marchand                → ses vendeurs
#    - tout user connecté      → lui-même
#    """
#    queryset = User.objects.all()
#    serializer_class = UserUpdateSerializer
#    permission_classes = [IsAuthenticated, CanUpdateProfile]
#
#    def update(self, request, *args, **kwargs):
#        # Empêcher la mise à jour du mot de passe via cette route
#        if 'password' in request.data:
#            return Response(
#                {'password': 'Utilisez le endpoint change-password pour modifier le mot de passe'},
#                status=status.HTTP_400_BAD_REQUEST
#            )
#        return super().update(request, *args, **kwargs)
#
#
#class UserDeleteView(generics.DestroyAPIView):
#    """
#    DELETE /api/users/<id>/
#    - super-admin / superuser → tout
#    - marchand                → ses vendeurs
#    """
#    queryset = User.objects.all()
#    serializer_class = UserSerializer
#    permission_classes = [IsAuthenticated, CanDeleteUser]
#
#    def destroy(self, request, *args, **kwargs):
#        target = self.get_object()
#        user = request.user
#
#        # Vérification supplémentaire pour les vendeurs
#        if target.groups.filter(name="vendeur").exists():
#            if not (user.groups.filter(name='marchand').exists() and target.created_by == user):
#                raise PermissionDenied("Ce vendeur ne vous appartient pas.")
#        elif target.groups.filter(name="marchand").exists():
#            if not user.is_staff:
#                raise PermissionDenied("Vous n'avez pas la permission de supprimer ce marchand.")
#        else:
#            # Pour les autres utilisateurs, seul super-admin peut
#            if not (user.is_superuser or user.groups.filter(name='super-admin').exists()):
#                raise PermissionDenied("Vous n'avez pas la permission de supprimer cet utilisateur.")
#
#        return super().destroy(request, *args, **kwargs)
#
#
#class UserChangePasswordView(views.APIView):
#    """
#    POST /api/users/<id>/change-password/
#    - super-admin / superuser
#    - l'utilisateur lui-même
#    """
#    permission_classes = [IsAuthenticated, CanChangePassword]
#    serializer_class = UserChangePasswordSerializer
#
#    def post(self, request, pk):
#        try:
#            target = User.objects.get(pk=pk)
#        except User.DoesNotExist:
#            return Response(
#                {"detail": "Utilisateur non trouvé"}, status=status.HTTP_404_NOT_FOUND
#            )
#
#        # Utilisation de la permission CanChangePassword
#        permission = CanChangePassword()
#        if not permission.has_object_permission(request, None, target):
#            return Response(
#                {"detail": "Permission refusée"}, status=status.HTTP_403_FORBIDDEN
#            )
#
#        serializer = self.serializer_class(data=request.data)
#        serializer.is_valid(raise_exception=True)
#        if serializer.validated_data["new_password"] != serializer.validated_data["new_password2"]:
#            return Response(
#                {"new_password2": "Les mots de passe ne correspondent pas"},
#                status=status.HTTP_400_BAD_REQUEST,
#            )
#
#        target.set_password(serializer.validated_data["new_password"])
#        target.save()
#        return Response(
#            {"detail": "Mot de passe changé avec succès"}, status=status.HTTP_200_OK
#        )
EOF
[[ $? -ne 0 ]] && error_exit "Échec de la création de apps/$APP_NAME/api/views.py."

# --- 6. Mettre à jour les settings ---
echo ""
echo "🛠 Mise à jour des settings Django - LOCAL_APPS..."
# Vérifier si l'application est déjà dans LOCAL_APPS (au cas où le script est relancé)
if grep -q "['\"]$APP_NAME['\"]" config/settings/base.py; then
    echo "⚠️ $APP_NAME est déjà présent dans LOCAL_APPS. Passage à l'étape suivante."
else
    # Ajouter l'application au bon endroit dans LOCAL_APPS, avant la parenthèse fermante
    # On change le délimiteur de / à | pour éviter les erreurs avec les chemins de fichiers
    sed -i "/LOCAL_APPS = \[/,/\]/{
      /\]/i \ \ \ \ '$APPS_DIR.$APP_NAME',
    }" config/settings/base.py
    echo "✅ $APP_NAME ajouté à LOCAL_APPS."
fi

# Ajouter a config/urls.py
echo ""
echo "🛠 Mise à jour des urls Django - API_URLS..."
# Vérifier si l'application est déjà dans la liste des URLs
if grep -q "$APP_NAME" config/urls.py; then
    echo "⚠️ $APP_NAME est déjà présent dans la configuration des URLs. Passage à l'étape suivante."
else
    # Ajouter l'URL de l'API au bon endroit, avant la parenthèse fermante
    # Cette méthode est plus robuste et ne dépend pas d'un délimiteur
    sed -i "/API_URLS = \[/,/\]/{
      /\]/i \ \ \ \ path('api/v1/$APP_NAME_MINISCULE/', include('apps.$APP_NAME.api.urls')),
    }" config/urls.py
    echo "✅ URL de l'API pour $APP_NAME ajoutée à la liste."
fi

echo "🧹 Nettoyage des fichiers de cache Python..."
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find . -type f -name "*.pyc" -delete 2>/dev/null || true
find . -type f -name "*.pyo" -delete 2>/dev/null || true

rm -rf test_media

echo "Génération de l'arborescence du projet dans __KP__/000-arborescence-du-projet.txt..."
tree | sed 's/\xC2\xA0/ /g' > "__KP__/000-arborescence-du-projet.txt" || error_exit "Échec de la génération de l'arborescence."


echo ""
echo ""
echo ""
echo "✅✅✅✅✅ Projet '$PROJECT_DIR' prêt !"
echo ""
echo ""
echo ""
echo "⚠️ ⚠️ ⚠️ ⚠️️ ⚠️️️  N'oubliez pas de :"
echo "   1. Compléter le modèle dans 'apps/$APP_NAME/models.py'."
echo "   2. Compléter les fichiers de l'api dans 'apps/$APP_NAME/api/'."
echo "   3. Vérifier les permissions et la logique métier dans le modèle."
echo "   4. Faire les migrations après"
echo ""
echo ""
echo ""
echo "💡💡💡💡💡💡 Aide 💡💡💡💡💡💡"
echo ""
echo "   1. créer un superuser pour le système"
echo "python manage.py createsuperuser"
echo ""
echo "   2. Aller au dossier du projet"
echo "cd '$PROJECT_DIR'"
echo ""
echo "   3. Activé l'env virtuel"
echo "source $VENV_PATH/bin/activate"
echo ""
echo "   4. Lancer les makemigrations et migrate"
echo "python manage.py makemigrations && python manage.py migrate"
echo ""
echo "   5. Lancer le serveur"
echo "python manage.py runserver 0.0.0.0:8000"
echo ""
echo "   6. Ajouter nouvelle APP au projet"
echo "./scripts/new.sh"
echo ""
echo "   7. Lancer les tests unitaires"
echo "./scripts/test.sh"
echo ""
echo "   8. Vider la cache python"
echo "./scripts/clean.sh"
echo ""
echo "   9. Quitter l'env virtuel"
echo "deactivate"
echo ""
echo "💡💡💡💡💡💡 Aide 💡💡💡💡💡💡"
echo ""
echo ""
