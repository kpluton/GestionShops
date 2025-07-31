# apps/_accounts_user/tests/test_user_permissions.py

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status

# Assurez-vous que get_user_model pointe vers le bon modèle
User = get_user_model()


# Si RoleService est nécessaire pour initialiser les groupes, décommentez la ligne suivante
# from apps._accounts_user.services import RoleService

@pytest.mark.django_db
class TestMarchandPermissions:
    """
    Teste les permissions spécifiques des marchands sur les vendeurs,
    conformément au tableau de permissions.
    """

    # --- Fixtures spécifiques au test (si non dans conftest.py) ---
    # Si les fixtures ne sont pas encore disponibles globalement, vous pouvez les redéfinir ici
    # ou vous assurer qu'elles sont chargées via conftest.py.
    # Pour cet exemple, nous supposons qu'elles sont disponibles.

    def test_marchand_can_update_own_vendeur(self, marchand_client, marchand_user_instance):
        """
        Vérifie qu'un marchand peut modifier un vendeur qu'il a créé.
        """
        # Crée un vendeur appartenant au marchand
        from apps._accounts_user.tests.factories import VendeurUserFactory
        vendeur = VendeurUserFactory(created_by=marchand_user_instance)

        url = reverse("accounts_user:user-update", kwargs={"pk": vendeur.pk})

        # Données de mise à jour
        updated_data = {
            'first_name': 'Vendeur MisAJour',
            'last_name': 'Test'
        }

        # Effectue la requête PUT
        response = marchand_client.put(url, updated_data)

        # Vérifie le succès
        assert response.status_code == status.HTTP_200_OK

        # Recharge l'instance depuis la base de données
        vendeur.refresh_from_db()
        assert vendeur.first_name == 'Vendeur MisAJour'

    def test_marchand_cannot_update_other_marchand_vendeur(self, marchand_client, marchand_user_instance):
        """
        Vérifie qu'un marchand ne peut pas modifier un vendeur créé par un autre marchand.
        """
        # Crée un autre marchand
        from apps._accounts_user.tests.factories import MarchandUserFactory, VendeurUserFactory
        autre_marchand = MarchandUserFactory()

        # Crée un vendeur appartenant à cet autre marchand
        vendeur_autre = VendeurUserFactory(created_by=autre_marchand)
        # vendeur_autre = VendeurUserFactory(created_by=marchand_user_instance)

        url = reverse("accounts_user:user-update", kwargs={"pk": vendeur_autre.pk})

        # Données de mise à jour
        updated_data = {
            'first_name': 'Vendeur Piraté',
        }

        # Effectue la requête PUT
        response = marchand_client.put(url, updated_data)

        # Vérifie que l'accès est refusé
        # Selon votre permission CanUpdateProfile, cela devrait retourner 403 Forbidden
        assert response.status_code == status.HTTP_403_FORBIDDEN  # ou 404 selon votre logique d'objet

    def test_marchand_cannot_update_another_marchand(self, marchand_client):
        """
        Vérifie qu'un marchand ne peut pas modifier un autre marchand.
        """
        # Crée un autre marchand
        from apps._accounts_user.tests.factories import MarchandUserFactory
        autre_marchand = MarchandUserFactory()

        # Données de mise à jour
        updated_data = {
            'first_name': 'Marchand Concurrent',
        }

        url = reverse("accounts_user:user-update", kwargs={"pk": autre_marchand.pk})

        # Effectue la requête PUT
        response = marchand_client.put(url, updated_data)

        # Vérifie que l'accès est refusé (403 Forbidden attendu par CanUpdateProfile)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_marchand_cannot_update_standard_user(self, marchand_client):
        """
        Vérifie qu'un marchand ne peut pas modifier un utilisateur standard (ni vendeur, ni marchand).
        """
        # Crée un utilisateur standard
        from apps._accounts_user.tests.factories import UserFactory
        utilisateur_standard = UserFactory()

        # Données de mise à jour
        updated_data = {
            'first_name': 'Utilisateur Hacké',
        }

        url = reverse("accounts_user:user-update", kwargs={"pk": utilisateur_standard.pk})

        # Effectue la requête PUT
        response = marchand_client.put(url, updated_data)

        # Vérifie que l'accès est refusé (403 Forbidden attendu par CanUpdateProfile)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    # --- Tests supplémentaires pour couvrir d'autres cas ---

    def test_marchand_can_update_own_profile(self, marchand_client, marchand_user_instance):
        """
        Vérifie qu'un marchand peut modifier son propre profil.
        """
        updated_data = {
            'first_name': 'Marchand Modifié',
        }

        url = reverse("accounts_user:user-update", kwargs={"pk": marchand_user_instance.pk})
        response = marchand_client.put(url, updated_data)
        assert response.status_code == status.HTTP_200_OK
        marchand_user_instance.refresh_from_db()
        assert marchand_user_instance.first_name == 'Marchand Modifié'

    def test_staff_can_update_marchand(self, admin_client):  # admin_client a is_staff=True
        """
        Vérifie qu'un staff peut modifier un marchand (selon le tableau).
        """
        from apps._accounts_user.tests.factories import MarchandUserFactory
        marchand = MarchandUserFactory()
        updated_data = {
            'first_name': 'Marchand Supervisé',
        }

        url = reverse("accounts_user:user-update", kwargs={"pk": marchand.pk})
        response = admin_client.put(url, updated_data)
        assert response.status_code == status.HTTP_200_OK
        marchand.refresh_from_db()
        assert marchand.first_name == 'Marchand Supervisé'

    def test_super_admin_can_update_any_user(self, superuser_client, marchand_user_instance, vendeur_user_instance):
        """
        Vérifie qu'un super-admin peut modifier n'importe quel utilisateur.
        """
        # Test sur un marchand
        updated_data_marchand = {'first_name': 'Marchand par SuperAdmin'}
        url1 = reverse("accounts_user:user-update", kwargs={"pk": marchand_user_instance.pk})
        response_marchand = superuser_client.put(url1, updated_data_marchand)
        assert response_marchand.status_code == status.HTTP_200_OK
        marchand_user_instance.refresh_from_db()
        assert marchand_user_instance.first_name == 'Marchand par SuperAdmin'

        # Test sur un vendeur
        updated_data_vendeur = {'first_name': 'Vendeur par SuperAdmin'}
        url2 = reverse("accounts_user:user-update", kwargs={"pk": vendeur_user_instance.pk})
        response_vendeur = superuser_client.put(url2, updated_data_vendeur)
        assert response_vendeur.status_code == status.HTTP_200_OK
        vendeur_user_instance.refresh_from_db()
        assert vendeur_user_instance.first_name == 'Vendeur par SuperAdmin'

