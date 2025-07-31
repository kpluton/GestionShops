# apps/_accounts_user/tests/test_user_serializers.py
"""
Tests unitaires pour les sérialiseurs utilisateur.
"""
import pytest

from apps._accounts_user.api.serializers import (
    UserSerializer,
    UserCreateSerializer,
    UserUpdateSerializer,
    UserChangePasswordSerializer,
)
from apps._accounts_user.tests.factories import (
    UserFactory,
    AdminUserFactory,
    StaffUserFactory,
)

pytestmark = pytest.mark.django_db


class TestUserSerializer:
    """Test basique de lecture."""

    def test_contains_expected_fields(self, user_instance):
        serializer = UserSerializer(user_instance)
        expected = {
            'id', 'compte', 'email', 'phone', 'first_name', 'last_name',
            'photo', 'date_joined', 'is_email_verified', 'is_phone_verified',
            'is_active', 'is_staff',
        }
        assert set(serializer.data.keys()) == expected


class TestUserCreateSerializer:
    """Création d’un utilisateur."""

    def test_create_admin_with_factory(self):
        admin = AdminUserFactory()
        serializer = UserSerializer(admin)
        assert serializer.data['compte'] == admin.compte
        assert admin.is_super_admin is False
        assert admin.is_admin is True
        assert admin.is_marchand is False
        assert admin.is_vendeur is False
        assert admin.groups.filter(name='admin').exists()

    def test_create_with_factory(self):
        user = StaffUserFactory()
        serializer = UserSerializer(user)
        assert serializer.data['compte'] == user.compte
        assert user.is_super_admin is False
        assert user.is_admin is False
        assert user.is_marchand is False
        assert user.is_vendeur is False
        assert user.groups.filter(name='staff').exists()

    def test_create_user_success(self):
        data = {
            'compte': 'newbie',
            'email': 'newbie@example.com',
            'phone': '+33612345678',
            'password': 'MyPass123!',
            'password_confirm': 'MyPass123!',
            'first_name': 'Jean',
            'last_name': 'Neige',
        }
        serializer = UserCreateSerializer(data=data)
        assert serializer.is_valid(), serializer.errors
        user = serializer.save()
        assert user.check_password('MyPass123!')
        assert user.email == 'newbie@example.com'

    def test_password_mismatch(self):
        data = {
            'compte': 'bad',
            'email': 'bad@example.com',
            'phone': '+33600000000',
            'password': 'pass0Run_1',
            'password_confirm': 'pass0Run_2',
        }
        serializer = UserCreateSerializer(data=data)
        assert not serializer.is_valid()
        assert 'non_field_errors' in serializer.errors

    def test_compte_unique(self):
        UserFactory(compte='duplicate')
        data = {
            'compte': 'duplicate',
            'email': 'dup@example.com',
            'phone': '+33611111111',
            'password': 'pass0Run_1',
            'password_confirm': 'pass0Run_1',
        }
        serializer = UserCreateSerializer(data=data)
        assert not serializer.is_valid()
        assert 'compte' in serializer.errors


class TestUserUpdateSerializer:
    """Mise à jour d’un utilisateur (hors mot de passe)."""

    def test_update_user_success(self, user_instance):
        data = {'first_name': 'Updated', 'last_name': 'Name'}
        serializer = UserUpdateSerializer(instance=user_instance, data=data, partial=True)
        assert serializer.is_valid(), serializer.errors
        updated = serializer.save()
        assert updated.first_name == 'Updated'
        assert updated.last_name == 'Name'

    def test_cannot_update_password(self, user_instance):
        data = {'password': 'shouldFail_1'}
        serializer = UserUpdateSerializer(instance=user_instance, data=data, partial=True)
        assert serializer.is_valid()
        # Notre serializer ignore le champ, donc pas d’erreur ici
        updated = serializer.save()
        assert not updated.check_password('shouldFail')


class TestUserChangePasswordSerializer:
    """Changement de mot de passe."""

    def test_valid_password_change(self):
        data = {
            'new_password': 'NewPass123',
            'new_password2': 'NewPass123',
        }
        serializer = UserChangePasswordSerializer(data=data)
        assert serializer.is_valid(), serializer.errors

    def test_password_mismatch(self):
        data = {
            'new_password': 'pass1',
            'new_password2': 'pass2',
        }
        serializer = UserChangePasswordSerializer(data=data)
        assert not serializer.is_valid()
        assert 'new_password2' in serializer.errors

