# apps/_accounts_user/tests/factories.py
"""
Factories pour générer des instances de modèles de test.
Utilise factory_boy.
"""
import factory
from django.contrib.auth import get_user_model
from factory import post_generation


# def get_user_model():
#     from apps._accounts_user.models import User
#     return User


## Factories
"""
Ces factories permettent de créer facilement des instances d'utilisateurs avec différentes configurations pour vos tests.
"""


class UserFactory(factory.django.DjangoModelFactory):
    """Factory pour le modèle User."""

    class Meta:
        model = get_user_model()
        # Important : si vous voulez que les factories de ce fichier soient les seules utilisées
        # et non celles du conftest, assurez-vous de ne pas avoir de nom de classe identique
        # ou que pytest charge d'abord ce fichier. Le mieux est souvent de définir les factories
        # une seule fois, typiquement dans conftest.py, pour qu'elles soient disponibles globalement.
        # Si vous gardez les deux, celle du conftest.py sera probablement chargée en premier.
        # Pour cet exemple, je suppose que c'est la version définitive de votre UserFactory.
        django_get_or_create = ('compte',)  # Utile pour éviter les doublons dans certains scénarios de test
        skip_postgeneration_save = True  # Évite le warning de dépréciation avec post_generation

    # Utilise Sequence pour générer des valeurs uniques automatiquement
    compte = factory.Sequence(lambda n: f"testuser{n}")
    email = factory.LazyAttribute(lambda obj: f"{obj.compte}@example.com")  # .cm changé en .com pour plus de généricité
    phone = factory.Sequence(lambda n: f"+2376{n:0>8}")  # Génère +237600000001, +237600000002, etc.
    first_name = factory.Faker('first_name')  # Utilise faker pour des données réalistes
    last_name = factory.Faker('last_name')
    # Exemple pour champ image, nécessite Pillow
    # photo = factory.django.ImageField(filename='default.jpg', width=100, height=100)
    is_active = True
    is_email_verified = False
    is_phone_verified = False

    # created_by est un cas particulier, s'il fait référence à User lui-même, il faut gérer la récursion.
    # Si UserFactory est déjà définie dans conftest.py et utilisée globalement, on peut faire :
    # created_by = factory.SubFactory('your_app_name.tests.conftest.UserFactory')
    # Ou si elle est définie localement :
    # created_by = factory.SubFactory(UserFactory)
    # Pour cet exemple, je le laisse commenté, car il n'est pas utilisé dans le traceback original.

    @factory.post_generation
    def password(self, create, extracted, **kwargs):
        """Définit le mot de passe de l'utilisateur, haché."""
        if not create:
            # Ne définit pas le mot de passe si l'instance n'est pas réellement créée
            return
        raw_password = extracted or 'defaulT_pass123'
        self.set_password(raw_password)
        self.save()  # Nécessaire pour sauvegarder le mot de passe haché

    @factory.post_generation
    def roles(self, create, extracted, **kwargs):
        """Attribue des rôles (groupes) à l'utilisateur après sa création."""
        from apps._accounts_user.services import RoleService
        if not create:
            return
        # Assurez-vous que RoleService.get_or_create_groups() est appelé une seule fois
        # ou géré au niveau des fixtures de Pytest (comme dans conftest.py)
        RoleService.get_or_create_groups()  # S'assurer que les groupes existent

        if extracted:
            # Une liste de rôles a été passée, par exemple roles=['admin', 'staff']
            for role_code in extracted:
                RoleService.assign_role(self, role_code)
        # else: Pas de rôle spécifié, l'utilisateur n'a aucun rôle particulier par défaut (comportement par défaut)


# Factories spécifiques pour les rôles
# Il est souvent préférable de centraliser ces factories dans conftest.py si elles sont utilisées
# dans plusieurs fichiers de test. Si elles sont spécifiques à ce fichier, c'est bien ici.

class InactiveUserFactory(UserFactory):
    is_active = False


class VerifiedUserFactory(UserFactory):
    is_email_verified = True
    is_phone_verified = True


# Factories spécialisées
class SuperUserFactory(UserFactory):
    compte = factory.Sequence(lambda n: f"superuser{n}")
    is_staff = True
    is_superuser = True

    @factory.post_generation
    def roles(self, create, extracted, **kwargs):
        from apps._accounts_user.services import RoleService
        if not create:
            return
        # par défaut : super-admin
        RoleService.assign_role(self, extracted[0] if extracted else 'super-admin')


class AdminUserFactory(UserFactory):
    compte = factory.Sequence(lambda n: f"admin{n}")
    is_staff = True

    @factory.post_generation
    def roles(self, create, extracted, **kwargs):
        from apps._accounts_user.services import RoleService
        if not create:
            return
        RoleService.assign_role(self, extracted[0] if extracted else 'admin')


class StaffUserFactory(UserFactory):
    compte = factory.Sequence(lambda n: f"staff{n}")
    is_staff = True

    @factory.post_generation
    def roles(self, create, extracted, **kwargs):
        from apps._accounts_user.services import RoleService
        if not create:
            return
        RoleService.assign_role(self, extracted[0] if extracted else 'staff')


class MarchandUserFactory(UserFactory):
    compte = factory.Sequence(lambda n: f"marchand{n}")

    @factory.post_generation
    def roles(self, create, extracted, **kwargs):
        from apps._accounts_user.services import RoleService
        if not create:
            return
        RoleService.assign_role(self, extracted[0] if extracted else 'marchand')


class VendeurUserFactory(UserFactory):
    compte = factory.Sequence(lambda n: f"vendeur{n}")

    @factory.post_generation
    def roles(self, create, extracted, **kwargs):
        from apps._accounts_user.services import RoleService
        if not create:
            return
        RoleService.assign_role(self, extracted[0] if extracted else 'vendeur')
