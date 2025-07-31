# conftest.py
# conftest.py

import os
import shutil
from contextlib import contextmanager

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile

# from rest_framework.test import APIClient
# from rest_framework_simplejwt.tokens import RefreshToken

# Configuration initiale de Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.test')
import django

django.setup()


# 1. Context Manager pour la gestion des médias
@contextmanager
def managed_media_directory(media_root):
    """
    Context manager pour gérer un répertoire média temporaire.
    Nettoie automatiquement le répertoire après utilisation.
    """
    try:
        yield media_root
    finally:
        # Nettoyage en profondeur du répertoire média
        if media_root.exists():
            for item in media_root.glob('*'):
                try:
                    if item.is_file():
                        item.unlink()
                    elif item.is_dir():
                        shutil.rmtree(item)
                except Exception as e:
                    pytest.fail(f"Failed to clean media file {item}: {str(e)}")


# 2. Fixtures pour les utilisateurs
@pytest.fixture
def user_instance():
    """Utilisateur standard."""
    from apps._accounts_user.tests.factories import UserFactory
    return UserFactory()


@pytest.fixture
def superuser_instance():
    """Utilisateur admin."""
    from apps._accounts_user.tests.factories import SuperUserFactory
    return SuperUserFactory()


@pytest.fixture
def admin_user_instance():
    """Utilisateur admin."""
    from apps._accounts_user.tests.factories import AdminUserFactory
    return AdminUserFactory()


@pytest.fixture
def user_staff_instance():
    """Utilisateur admin."""
    from apps._accounts_user.tests.factories import StaffUserFactory
    return StaffUserFactory()


@pytest.fixture
def marchand_user_instance():
    """Utilisateur commerçant."""
    from apps._accounts_user.tests.factories import MarchandUserFactory
    return MarchandUserFactory()


@pytest.fixture
def vendeur_user_instance():
    """Utilisateur commerçant."""
    from apps._accounts_user.tests.factories import VendeurUserFactory
    return VendeurUserFactory()


# 3. Fixtures pour les clients API
def _authenticated_client_factory(user_instance):
    """Factory pour clients authentifiés."""
    from rest_framework.test import APIClient
    client = APIClient()
    client.force_authenticate(user=user_instance)
    return client


@pytest.fixture
def api_client():
    """Client API non authentifié."""
    from rest_framework.test import APIClient
    return APIClient()


@pytest.fixture
def authenticated_client(user_instance):
    """Client authentifié standard."""
    return _authenticated_client_factory(user_instance)


@pytest.fixture
def superuser_client(superuser_instance):
    """Client superuser authentifié."""
    return _authenticated_client_factory(superuser_instance)


@pytest.fixture
def admin_client(admin_user_instance):
    """Client admin authentifié."""
    return _authenticated_client_factory(admin_user_instance)


@pytest.fixture
def user_staff_client(user_staff_instance):
    """Client user_staff authentifié."""
    return _authenticated_client_factory(user_staff_instance)


@pytest.fixture
def marchand_client(marchand_user_instance):
    """Client marchand authentifié."""
    return _authenticated_client_factory(marchand_user_instance)


@pytest.fixture
def vendeur_client(vendeur_user_instance):
    """Client vendeur authentifié."""
    return _authenticated_client_factory(vendeur_user_instance)


@pytest.fixture
def refresh_token(user_instance):
    """Refresh token JWT."""
    from rest_framework_simplejwt.tokens import RefreshToken
    return RefreshToken.for_user(user_instance)


# 4. Configuration de la base de données
@pytest.fixture(autouse=True)
def enable_db_access_for_all_tests(db):
    """Active l'accès à la DB pour tous les tests."""
    pass


@pytest.fixture(scope='session', autouse=True)
def django_db_setup(django_db_setup, django_db_blocker):
    """Initialise les groupes en session."""
    from apps._accounts_user.services import RoleService
    with django_db_blocker.unblock():
        RoleService.get_or_create_groups()


# 5. Gestion des fichiers média
@pytest.fixture
def temporary_media_dir(tmp_path):
    """Répertoire média temporaire."""
    media_root = tmp_path / "media"
    media_root.mkdir()
    return media_root


@pytest.fixture(autouse=True)
def auto_clean_media(temporary_media_dir):
    """Nettoie automatiquement les médias après chaque test."""
    with managed_media_directory(temporary_media_dir):
        yield


# 6. Fixtures pour les fichiers de test
@pytest.fixture
def mock_file():
    """Fichier texte mocké."""
    return SimpleUploadedFile(
        name='test_file.txt',
        content=b'contenu test',
        content_type='text/plain'
    )


@pytest.fixture
def mock_image_file():
    """Image JPEG mockée."""
    fake_jpeg = (
        b'\xff\xd8\xff\xdb\x00C\x00\x08\x06\x06\x07\x06\x05\x08\x07\x07\x07\t\t\x08\n\x0c\x14\r\x0c\x0b\x0b\x0c\x19\x12\x13\x0f'
        b'\x14\x1d\x1a\x1f\x1e\x1d\x1a\x1c\x1c $.\' ",#\x1c\x1c(7),01444\x1f\'9=82<.342\xff\xd8\xff\xc0\x00\x11\x08\x00\x01'
        b'\x00\x01\x01\x01\x11\x00\x02\x11\x01\x03\x11\x01\xff\xc4\x00\x15\x00\x01\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
        b'\x00\x00\x00\x00\x07\xff\xc4\x00\x14\x10\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\xff\xda'
        b'\x00\x08\x01\x01\x00\x00?\x00\xd2\xcf \xff\xd9'
    )
    return SimpleUploadedFile(
        name='test.jpg',
        content=fake_jpeg,
        content_type='image/jpeg'
    )


# 7. Configuration globale
def pytest_sessionfinish(session, exitstatus):
    """Hook exécuté à la fin de la session de tests."""
    if exitstatus == 0:
        print("\n✓ Tous les tests ont réussi !")
    else:
        print(f"\n✗ Certains tests ont échoué (status: {exitstatus})")
