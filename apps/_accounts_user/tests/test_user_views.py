# apps/_accounts_user/tests/test_user_views.py

import pytest
from rest_framework import status
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group

pytestmark = pytest.mark.django_db
User = get_user_model()


class TestUserEndpoints:
    """Tests couvrant les règles métier de gestion des rôles."""

    # -------------------------------------------------
    # LIST
    # -------------------------------------------------
    def test_list_users_as_super_admin(self, superuser_client):
        User.objects.all().delete()
        from apps._accounts_user.tests.factories import UserFactory
        UserFactory.create_batch(2)
        url = reverse("accounts_user:user-list")
        response = superuser_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data["results"]) == 2

    def test_list_users_as_staff(self, admin_client):
        User.objects.all().delete()
        from apps._accounts_user.tests.factories import MarchandUserFactory
        MarchandUserFactory.create_batch(3)
        url = reverse("accounts_user:user-list")
        response = admin_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data["results"]) == 3

    def test_list_users_as_marchand(self, marchand_client):
        User.objects.all().delete()
        from apps._accounts_user.tests.factories import VendeurUserFactory, MarchandUserFactory

        marchand_instance = MarchandUserFactory()
        VendeurUserFactory.create_batch(2, created_by=marchand_instance)
        url = reverse("accounts_user:user-list")
        response = marchand_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data["results"]) == 3  # marchand + 2 vendeurs

    def test_list_users_unauthenticated(self, api_client):
        url = reverse("accounts_user:user-list")
        response = api_client.get(url)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    # -------------------------------------------------
    # CREATE
    # -------------------------------------------------
    def test_create_marchand_as_staff(self, admin_client):
        url = reverse("accounts_user:user-create")
        data = {
            "compte": "new_marchand",
            "email": "m@example.com",
            "phone": "+1111111111",
            "password": "Pass123!",
            "password_confirm": "Pass123!",
            "first_name": "Marchand",
            "last_name": "Dupont",
            "role": "marchand",
        }
        response = admin_client.post(url, data, format="json")
        assert response.status_code == status.HTTP_201_CREATED
        user = User.objects.get(compte="new_marchand")
        assert user.groups.filter(name="marchand").exists()

    def test_create_vendeur_as_marchand(self, marchand_client):
        from apps._accounts_user.tests.factories import MarchandUserFactory
        marchand_user_instance = MarchandUserFactory()
        marchand_client.force_authenticate(user=marchand_user_instance)

        url = reverse("accounts_user:user-create")
        data = {
            "compte": "new_vendeur",
            "email": "s@example.com",
            "phone": "+2222222222",
            "password": "Pass123!",
            "password_confirm": "Pass123!",
            "first_name": "Seller",
            "last_name": "Martin",
            "role": "vendeur",
        }
        response = marchand_client.post(url, data, format="json")
        assert response.status_code == status.HTTP_201_CREATED
        user = User.objects.get(compte="new_vendeur")
        assert user.groups.filter(name="vendeur").exists()
        assert user.created_by == marchand_user_instance

    def test_create_marchand_as_marchand_forbidden(self, marchand_client):
        url = reverse("accounts_user:user-create")
        data = {"compte": "forbidden", "email": "f@example.com", "role": "marchand"}
        response = marchand_client.post(url, data, format="json")
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_create_vendeur_as_staff_allowed(self, admin_client):
        from apps._accounts_user.tests.factories import AdminUserFactory
        admin_user_instance = AdminUserFactory()
        admin_user_instance.assign_role('admin')
        admin_client.force_authenticate(admin_user_instance)

        url = reverse("accounts_user:user-create")
        data = {"compte": "staff_vendeur", "email": "s2@example.com", "role": "vendeur"}
        response = admin_client.post(url, data, format="json")
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_create_vendeur_as_marchand_allowed(self, marchand_client):
        from apps._accounts_user.tests.factories import MarchandUserFactory
        marchand_user_instance = MarchandUserFactory()
        marchand_client.force_authenticate(marchand_user_instance)

        url = reverse("accounts_user:user-create")
        data = {
            "compte": "new_vendeur_by_marchand",
            "email": "s@example.com",
            "phone": "+2222222222",
            "password": "Pass123!",
            "password_confirm": "Pass123!",
            "role": "vendeur",
        }
        response = marchand_client.post(url, data, format="json")
        assert response.status_code == status.HTTP_201_CREATED
        user = User.objects.get(compte="new_vendeur_by_marchand")
        assert user.groups.filter(name="vendeur").exists()
        # Assurez-vous que le vendeur est bien créé par le marchand authentifié
        assert user.created_by == marchand_user_instance

    # -------------------------------------------------
    # UPDATE
    # -------------------------------------------------
    def test_update_own_profile(self, authenticated_client, user_instance):
        url = reverse("accounts_user:user-update", kwargs={"pk": user_instance.pk})
        data = {"first_name": "MeUpdated", "last_name": "Roy"}
        response = authenticated_client.patch(url, data, format="json")
        assert response.status_code == status.HTTP_200_OK
        user_instance.refresh_from_db()
        assert user_instance.get_full_name() == "MeUpdated Roy"

    def test_update_marchand_as_staff(self, admin_client, admin_user_instance):  # Gardez seulement admin_client
        User.objects.all().delete()
        from apps._accounts_user.tests.factories import MarchandUserFactory
        marchand = MarchandUserFactory()  # Crée l'utilisateur marchand à modifier

        url = reverse("accounts_user:user-update", kwargs={"pk": marchand.pk})
        data = {"first_name": "UpdatedByStaff", "last_name": "Roy"}

        response = admin_client.patch(url, data, format="json")
        assert response.status_code == status.HTTP_200_OK
        marchand.refresh_from_db()
        assert marchand.get_full_name() == "UpdatedByStaff Roy"

    def test_update_vendeur_as_own_marchand(self, marchand_client, marchand_user_instance):
        from apps._accounts_user.tests.factories import VendeurUserFactory
        vendeur = VendeurUserFactory(created_by=marchand_user_instance)
        url = reverse("accounts_user:user-update", kwargs={"pk": vendeur.pk})
        data = {"first_name": "UpdatedByOwner"}
        response = marchand_client.patch(url, data, format="json")
        assert response.status_code == status.HTTP_200_OK
        vendeur.refresh_from_db()
        assert vendeur.first_name == "UpdatedByOwner"

    def test_update_vendeur_as_other_marchand_forbidden(self, marchand_client):
        User.objects.all().delete()
        from apps._accounts_user.tests.factories import VendeurUserFactory

        other = VendeurUserFactory()
        url = reverse("accounts_user:user-update", kwargs={"pk": other.pk})
        data = {"first_name": "ShouldFail"}
        response = marchand_client.patch(url, data, format="json")
        assert response.status_code == status.HTTP_403_FORBIDDEN

    # -------------------------------------------------
    # DELETE
    # -------------------------------------------------
    def test_delete_vendeur_as_own_marchand(self, marchand_client, marchand_user_instance):
        from apps._accounts_user.tests.factories import VendeurUserFactory
        vendeur = VendeurUserFactory(created_by=marchand_user_instance)
        url = reverse("accounts_user:user-destroy", kwargs={"pk": vendeur.pk})
        response = marchand_client.delete(url)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not User.objects.filter(pk=vendeur.pk).exists()

    def test_delete_vendeur_as_other_marchand_forbidden(self, marchand_client):
        from apps._accounts_user.tests.factories import VendeurUserFactory
        other = VendeurUserFactory()
        url = reverse("accounts_user:user-destroy", kwargs={"pk": other.pk})
        response = marchand_client.delete(url)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    # -------------------------------------------------
    # CHANGE PASSWORD
    # -------------------------------------------------
    def test_change_password_self(self, marchand_client, marchand_user_instance):
        marchand_user_instance.set_password("old")
        marchand_user_instance.save()
        url = reverse("accounts_user:user-change-password", kwargs={"pk": marchand_user_instance.pk})
        data = {"new_password": "new123_nmmLLK", "new_password2": "new123_nmmLLK"}
        response = marchand_client.post(url, data, format="json")
        assert response.status_code == status.HTTP_200_OK
        marchand_user_instance.refresh_from_db()
        assert marchand_user_instance.check_password("new123_nmmLLK")

    def test_change_password_other_as_super_admin(self, superuser_client, user_instance):
        user_instance.set_password("old")
        user_instance.save()
        url = reverse("accounts_user:user-change-password", kwargs={"pk": user_instance.pk})
        data = {"new_password": "admin123", "new_password2": "admin123"}
        response = superuser_client.post(url, data, format="json")
        assert response.status_code == status.HTTP_200_OK
        user_instance.refresh_from_db()
        assert user_instance.check_password("admin123")

    def test_change_password_other_as_regular_user_forbidden(self, authenticated_client, user_instance):
        other = user_instance.__class__.objects.create_user(
            compte="other", email="o@example.com", phone="+3333333333", password="pwd"
        )
        url = reverse("accounts_user:user-change-password", kwargs={"pk": other.pk})
        data = {"new_password": "forbidden", "new_password2": "forbidden"}
        response = authenticated_client.post(url, data, format="json")
        assert response.status_code == status.HTTP_403_FORBIDDEN

