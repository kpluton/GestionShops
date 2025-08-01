# apps/_accounts_user/api/permissions.py
"""
Permissions métier pour la gestion des rôles :

- super-admin / superuser : tous les droits
- staff                   : créer / modifier les marchands
- marchand                : créer / modifier / supprimer ses vendeurs
- tout utilisateur        : peut modifier ses propres informations
"""

from rest_framework.permissions import BasePermission, SAFE_METHODS
from django.contrib.auth import get_user_model

User = get_user_model()


class IsAuthenticatedUser(BasePermission):
    """
    Vérifie si l'utilisateur est authentifié.
    Peut être utilisé seul pour les vues nécessitant juste une connexion.
    """

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated


class IsSuperAdmin(BasePermission):
    """Super-admin (groupe) ou superuser Django."""

    def has_permission(self, request, view):
        user = request.user
        return user.is_authenticated and (
                user.is_superuser or user.groups.filter(name='super-admin').exists()
        )

    def has_object_permission(self, request, view, obj):
        return self.has_permission(request, view)


class IsStaff(BasePermission):
    """Membre du staff Django (is_staff=True)."""

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_staff


class IsMarchand(BasePermission):
    """Utilisateur portant le groupe « marchand »."""

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.groups.filter(name='marchand').exists()

    def has_object_permission(self, request, view, obj):
        # Marchand propriétaire d’un vendeur
        return obj.groups.filter(name='vendeur').exists() and obj.created_by == request.user


class IsOwner(BasePermission):
    """L’utilisateur peut agir sur lui-même."""

    def has_object_permission(self, request, view, obj):
        if request.user.is_authenticated:
            if request.user.is_superuser or request.user.is_super_admin:
                return True
            return (
                    obj.groups.filter(name='marchand').exists()
                    and obj.user.created_by == request.user
            )
        return False


class CanCreateMerchant(BasePermission):
    """
    Seuls staff peuvent créer/modifier un marchand.
    """

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        role = request.data.get("role")
        return (
                role == "marchand"
                and request.user.is_authenticated
                and request.user.is_staff
        )

    def has_object_permission(self, request, view, obj):
        return (
                obj.groups.filter(name='marchand').exists()
                and request.user.is_authenticated
                and request.user.is_staff
        )


class CanCreateSeller(BasePermission):
    """
    Seuls les marchands peuvent créer un vendeur.
    """

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        role = request.data.get("role")
        return (
                role == "vendeur"
                and request.user.is_authenticated
                and request.user.groups.filter(name='marchand').exists()
        )

    def has_object_permission(self, request, view, obj):
        return (
                obj.groups.filter(name='vendeur').exists()
                and request.user.is_authenticated
                and request.user.groups.filter(name='marchand').exists()
                and obj.created_by == request.user
        )


class CanUpdateProfile(BasePermission):
    """
    Un utilisateur peut modifier ses propres informations.
    Un super-admin peut modifier tout le monde.
    Un staff peut modifier les marchands.
    Un marchand peut modifier ses vendeurs (created_by = lui-même et groupe 'vendeur').
    """

    def has_object_permission(self, request, view, obj):
        user = request.user
        if not user.is_authenticated:
            return False

        # Super-admin peut tout modifier
        if user.is_superuser or user.groups.filter(name='super-admin').exists():
            return True

        # Soi-même
        if user == obj:
            return True

        # Staff peut modifier les marchands
        if obj.groups.filter(name='marchand').exists():
            return user.is_staff

        # Marchand peut modifier ses vendeurs (vérification stricte)
        if obj.groups.filter(name='vendeur').exists():
            return (
                    user.groups.filter(name='marchand').exists()
                    and hasattr(obj, 'created_by')
                    and obj.created_by == user
            )

        return False


class CanDeleteUser(BasePermission):
    """
    Suppression : super-admin uniquement, ou marchand pour ses vendeurs.
    """

    def has_object_permission(self, request, view, obj):
        user = request.user
        if not user.is_authenticated:
            return False

        # Super-admin peut supprimer n'importe qui
        if user.is_superuser or user.groups.filter(name='super-admin').exists():
            return True

        # Marchand peut supprimer ses vendeurs
        if obj.groups.filter(name='vendeur').exists():
            return user.groups.filter(name='marchand').exists() and obj.created_by == user

        return False


class CanChangePassword(BasePermission):
    """
    Changer le mot de passe : soi-même ou super-admin.
    """

    def has_object_permission(self, request, view, obj):
        user = request.user
        return user.is_authenticated and (
                user == obj or user.is_superuser or user.groups.filter(name='super-admin').exists()
        )
