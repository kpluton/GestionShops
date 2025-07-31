# apps/_accounts_user/tests/test_user_models.py

import pytest

from apps._accounts_user.tests.factories import UserFactory, AdminUserFactory, MarchandUserFactory, VendeurUserFactory,     SuperUserFactory


# from .factories import UserFactory # Si tu veux l'utiliser directement ici aussi

# Avec pytest-django, TestCase n'est pas obligatoire, mais peut être utilisé
# from django.test import TestCase

# Exemple avec pytest et fixtures
@pytest.mark.django_db  # Indique que le test nécessite la base de données
class TestUserModel:
    """Teste le modèle utilisateur personnalisé."""

    # def test_kp(self):
    #     super_user = SuperUserFactory()
    #     assert super_user.is_super_admin is True
    #     assert super_user.is_admin is False
    #     assert super_user.is_marchand is False
    #     assert super_user.is_vendeur is False

    def test_user_without_roles_has_all_flags_false(self):
        """Un utilisateur sans rôle → toutes les propriétés de rôle sont False."""
        user = UserFactory()
        assert user.is_super_admin is False
        assert user.is_admin is False
        assert user.is_marchand is False
        assert user.is_vendeur is False

    def test_user_creation_with_factory(self):
        """Teste la création d'un utilisateur via la factory."""
        super_user = SuperUserFactory()
        assert super_user.is_super_admin is True
        assert super_user.is_admin is False
        assert super_user.is_marchand is False
        assert super_user.is_vendeur is False

    def test_user_str_representation(self, user_instance):
        """Teste la représentation en chaîne de l'utilisateur."""
        # Utilise la fixture 'user' de UserFactory
        assert str(user_instance) == user_instance.compte

    def test_user_get_full_name(self):
        """Teste la méthode get_full_name."""
        # Test sans prénom/nom
        user1 = UserFactory(first_name='', last_name='')
        assert user1.get_full_name() == ''

        # Test avec prénom/nom
        user2 = UserFactory(first_name='Jean', last_name='Dupont')
        assert user2.get_full_name() == 'Jean Dupont'

    def test_user_get_short_name(self):
        """Teste la méthode get_short_name."""
        # Test sans prénom
        user1 = UserFactory(first_name='')
        assert user1.get_short_name() == ''

        # Test avec prénom
        user2 = UserFactory(first_name='Jean')
        assert user2.get_short_name() == 'Jean'

    def test_user_has_profile_complete(self):
        """Teste la propriété has_profile_complete."""
        # Complet
        user1 = UserFactory(first_name='Jean', last_name='Dupont', email='jean@test.com', phone='+237612345678')
        assert user1.has_profile_complete is True

        # Incomplet
        user2 = UserFactory(first_name='Jean', last_name='', email='jean2@test.com', phone='+237612345679')
        assert user2.has_profile_complete is False

    def test_user_is_fully_verified(self):
        """Teste la propriété is_fully_verified."""
        user = UserFactory()
        assert user.is_fully_verified is False

        user.is_email_verified = True
        user.is_phone_verified = True
        user.save()
        assert user.is_fully_verified is True

    def test_user_roles_properties(self):
        """Teste les propriétés liées aux rôles."""
        admin_user = AdminUserFactory()
        marchand_user = MarchandUserFactory()
        vendeur_user = VendeurUserFactory()

        assert admin_user.is_admin is True
        assert admin_user.is_marchand is False
        assert admin_user.is_vendeur is False

        assert marchand_user.is_admin is False
        assert marchand_user.is_marchand is True
        assert marchand_user.is_vendeur is False

        assert vendeur_user.is_admin is False
        assert vendeur_user.is_marchand is False
        assert vendeur_user.is_vendeur is True
