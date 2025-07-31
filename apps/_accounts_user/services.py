# apps/_accounts_user/services.py

# Implémentation basique de la logique métier pour les rôles utilisant les groupes Django.
from django.contrib.auth.models import Group
from django.utils.translation import gettext_lazy as _

# Définition des rôles disponibles
ROLES = [
    ('super-admin', _('Super admin')),
    ('admin', _('Admin')),
    ('admin-staff', _('Admin staff')),
    ('marchand', _('Commerçant')),
    ('vendeur', _('Vendeur')),
]

# Définition des permissions disponibles pour chaque rôle
ROLE_PERMISSIONS = {
    'SUPER_ADMIN': {
        'name': 'super-admin',
        'permissions': '__all__'  # Toutes les permissions
    },
    'ADMIN': {
        'name': 'admin',
        'permissions': [
            'add_user', 'change_user', 'view_user'
            # Ajouter d'autres permissions selon vos besoins
        ]
    },
    'ADMIN_STAFF': {
        'name': 'admin-staff',
        'permissions': [
            'add_user', 'view_user', 'change_user',
            # Permissions limitées pour le staff
        ]
    },
    'MARCHAND': {
        'name': 'marchand',
        'permissions': [
            'add_user', 'view_user', 'change_user',
            # 'add_product', 'change_product', 'view_product', 'delete_product',
            # 'view_order',
            # Permissions pour gérer ses produits (à adapter selon vos modèles)
        ]
    },
    'VENDEUR': {
        'name': 'vendeur',
        'permissions': [
            # 'view_product',
            # 'view_order',
            # Permissions de base
        ]
    }
}


class RoleService:

    @staticmethod
    def get_or_create_groups():
        """Crée les groupes Django correspondant aux rôles si ils n'existent pas."""
        for role_code, role_name in ROLES:
            Group.objects.get_or_create(name=role_code)

    @staticmethod
    def assign_role(user, role_code):
        """
        Attribue un rôle (groupe) à un utilisateur.
        :param user: Instance du modèle User.
        :param role_code: Code du rôle (ex: 'ADMIN').
        """
        RoleService.get_or_create_groups()
        group, _ = Group.objects.get_or_create(name=role_code)
        user.groups.add(group)

    @staticmethod
    def remove_role(user, role_code):
        """Retire un rôle (groupe) d'un utilisateur."""
        try:
            group = Group.objects.get(name=role_code.upper())
            user.groups.remove(group)
        except Group.DoesNotExist:
            pass

    @staticmethod
    def get_user_role(user):
        """
        Retourne le code du premier rôle (groupe) de l'utilisateur.
        :param user: Instance du modèle User.
        :return: Code du rôle (ex: 'ADMIN') ou None.
        """
        user_groups = user.groups.values_list('name', flat=True)
        for role_code, role_name in ROLES:
            if role_code in user_groups:
                return role_code
        return None

    @staticmethod
    def get_user_role_display(user):
        """
        Retourne le nom affichable du premier rôle de l'utilisateur.
        :param user: Instance du modèle User.
        :return: Nom affichable du rôle ou 'Utilisateur'.
        """
        role_code = RoleService.get_user_role(user)
        if role_code:
            # Trouver le nom affichable correspondant
            for code, name in ROLES:
                if code == role_code:
                    return str(name)  # str() pour s'assurer que c'est une chaîne
        return _('Utilisateur')

    @staticmethod
    def get_user_roles(user):
        """
        Retourne une liste des codes de rôles de l'utilisateur.
        :param user: Instance du modèle User.
        :return: Liste de codes de rôles.
        """
        user_groups = user.groups.values_list('name', flat=True)
        return [role_code for role_code, role_name in ROLES if role_code in user_groups]

    @staticmethod
    def get_user_roles_display(user):
        """
        Retourne une liste des noms affichables des rôles de l'utilisateur.
        :param user: Instance du modèle User.
        :return: Liste de noms affichables.
        """
        roles_display = []
        user_groups = user.groups.values_list('name', flat=True)
        for role_code, role_name in ROLES:
            if role_code in user_groups:
                roles_display.append(str(role_name))
        return roles_display

