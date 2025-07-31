# apps/_accounts_user/management/commands/create_roles.py

from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from apps._accounts_user.models import User
from apps._accounts_user.services import ROLE_PERMISSIONS


class Command(BaseCommand):
    help = 'Crée les rôles par défaut et leurs permissions'

    def handle(self, *args, **options):
        self.stdout.write('🔧 Création des rôles par défaut...')

        # Utiliser la même variable pour cohérence
        roles_permissions = ROLE_PERMISSIONS

        for role_key, role_data in roles_permissions.items():
            # Créer ou obtenir le groupe
            group, created = Group.objects.get_or_create(
                name=role_key,
                defaults={'name': role_data['name']}
            )

            if created:
                self.stdout.write(
                    self.style.SUCCESS(f"✅ Groupe '{role_data['name']}' créé")
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f"ℹ️  Groupe '{role_data['name']}' existe déjà")
                )

            # Assigner les permissions
            if role_data['permissions'] == '__all__':
                permissions = Permission.objects.all()
            else:
                permissions = Permission.objects.filter(
                    codename__in=role_data['permissions']
                )

            group.permissions.set(permissions)
            self.stdout.write(
                f"   🔐 {permissions.count()} permissions assignées"
            )

        self.stdout.write(
            self.style.SUCCESS('✅ Tous les rôles ont été créés avec succès!')
        )

